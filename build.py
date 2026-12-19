#!/usr/bin/env python3
"""Build the Embodied Olympics public site into ./dist (Python 3.10+, standard library only).

    python3 build.py                 build into ./dist
    python3 build.py --serve 49861   build, then serve http://localhost:49861/ (rebuilds when a source file changes)
    python3 build.py --base /eo/     build for a sub-path (e.g. GitHub Pages project site)
"""
from __future__ import annotations

import argparse
import functools
import hashlib
import http.server
import json
import os
import re
import shutil
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import importlib  # noqa: E402

import layout  # noqa: E402
import medals  # noqa: E402
import howboard  # noqa: E402
import home  # noqa: E402
import pages  # noqa: E402

DIST = ROOT / "dist"
WATCHED = [ROOT / "site.json", ROOT / "data", ROOT / "src", ROOT / "assets"]


def load(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def icon_sprite() -> str:
    """All sport pictograms as one inline <symbol> sprite; strokes follow currentColor."""
    syms = []
    for f in sorted((ROOT / "assets/icons").glob("*.svg")):
        t = f.read_text(encoding="utf-8")
        vb = re.search(r'viewBox="([^"]+)"', t).group(1)
        inner = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", t, flags=re.S)
        inner = re.sub(r"<title>.*?</title>", "", inner)
        inner = inner.replace("#0D0E10", "currentColor")
        syms.append(f'<symbol id="i-{f.stem}" viewBox="{vb}" fill="none" stroke="currentColor" stroke-width="2.3" '
                    f'stroke-linecap="round" stroke-linejoin="round">{inner}</symbol>')
    return f'<svg width="0" height="0" style="position:absolute" aria-hidden="true">{"".join(syms)}</svg>'


def build(base: str | None = None) -> int:
    importlib.reload(layout)  # pick up template edits while serving
    import boards  # noqa: PLC0415
    importlib.reload(boards)
    importlib.reload(medals)
    import openrank  # noqa: PLC0415
    import paperfigs  # noqa: PLC0415
    importlib.reload(paperfigs)
    import findings  # noqa: PLC0415
    importlib.reload(findings)
    importlib.reload(openrank)
    importlib.reload(howboard)
    importlib.reload(home)
    import sport  # noqa: PLC0415
    importlib.reload(sport)
    importlib.reload(pages)
    cfg = load("site.json")
    if base:
        cfg["base"] = base
    cfg["_sprite"] = icon_sprite()
    # build version for cache busting: content of the stylesheets and scripts plus the build time (changes every build)
    h = hashlib.sha1(str(time.time()).encode())
    for f in sorted((ROOT / "assets").glob("css/*.css")) + sorted((ROOT / "assets").glob("js/*.js")):
        h.update(f.read_bytes())
    cfg["_v"] = h.hexdigest()[:10]
    if os.environ.get("EO_KIMI_CHART"):  # preview variants of the dark-theme Kimi chart line (v1 / v2 / v3)
        cfg["kimi_chart"] = os.environ["EO_KIMI_CHART"]
    if os.environ.get("EO_PREVIEW_MAXQ"):  # preview builds: the largest file of every video and still (src/maxq.py)
        cfg["preview_max_quality"] = os.environ["EO_PREVIEW_MAXQ"]
    for k in ("replay_base", "highlight_base"):  # a preview build can point the player at local copies
        if os.environ.get(f"EO_{k.upper()}"):
            cfg[k] = os.environ[f"EO_{k.upper()}"]
    site = layout.Site(cfg, load("data/sports.json")["sports"], load("data/models.json")["models"],
                load("data/media.json"), load("data/results.json"))
    medals.apply_exhibition(site)  # exhibition sports (data/exhibition.json) leave the medal tables and win rates
    import clseries  # noqa: PLC0415
    importlib.reload(clseries)
    clseries.apply_news(site)  # site.json cl_home_news: one dated What's new item for the Continual Wheeled Soccer run
    paper_check(site)
    film_check(site)

    # /match/ and /competitions/ (old pages, no links left, outdated text; SITECL 12-02) redirect via site.json redirects
    out = [home.home(site), pages.sports_index(site), pages.results(site), pages.watch(site), pages.not_found(site)]
    out += [pages.sport_page(site, i) for i in range(len(site.sports))]
    out += [findings.findings_page(site), home.news_page(site)]
    out += findings.short_pages(site)   # /findings/<section>/ -> /findings/#<anchor> (Chi 12-04)
    import paperpage  # noqa: PLC0415
    if paperpage.on(site):   # /paper/: the hosted paper (Chi 12-04)
        out.append(paperpage.paper_page(site))
    import paperfig  # noqa: PLC0415
    hw = paperfig.how_page(site)  # the paper's Figure 3 on its own page (site.json paper_fig3 = t*-p2)
    if hw:
        out.append(hw)
    import platpage  # noqa: PLC0415
    importlib.reload(platpage)
    pp = platpage.platform_page(site)  # the Platform page (site.json platform_page)
    if pp:
        out.append(pp)

    if DIST.exists():
        shutil.rmtree(DIST)
    import homelayout  # noqa: PLC0415
    if homelayout.vocab_on(site):  # the site's words on every page (home layout variants, site.json vocab "site")
        out = [(p, homelayout.vocab(h)) for p, h in out]
    import maxq  # noqa: PLC0415
    if maxq.on(cfg):  # preview only: every page asks for the largest files; /hd-check/ lists them
        mlog: dict = {}
        out = [(p, maxq.rewrite(h, mlog)) for p, h in out]
        out.append(maxq.check_page(site, out, mlog))
    elif maxq.hd_only(cfg):  # production (Chi 12-03): HD for everyone, 720p kept only as decode-error fallback
        mlog = {}
        out = [(p, maxq.rewrite(h, mlog, keep_fallback=True)) for p, h in out]
    from layout import abs_url as _abs  # noqa: PLC0415
    def canon(path: str, html: str) -> str:
        """rel=canonical and og:url at the page's own production address (from CNAME), unless the page sets its own."""
        u = _abs(path)
        if not u or path.endswith(".html") or 'rel="canonical"' in html:
            return html
        return html.replace('<meta property="og:type" content="website">',
                            f'<link rel="canonical" href="{u}">\n<meta property="og:url" content="{u}">\n<meta property="og:type" content="website">', 1)
    import pagefacts  # noqa: PLC0415
    importlib.reload(pagefacts)
    from layout import origin as _origin  # noqa: PLC0415
    out = [(p, pagefacts.head_block(site, p, canon(p, h), _origin())) for p, h in out]
    for path, html in out:
        target = DIST / path if path.endswith(".html") else DIST / path / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
    shutil.copytree(ROOT / "assets", DIST / "assets", ignore=shutil.ignore_patterns("icons"))
    if maxq.hd_only(cfg):  # ship only the media the pages name (old spans, stills, film rungs and test files stay in the repo)
        prune_media(out)
    if (ROOT / "data/timelines").is_dir():  # match timelines for the replay player's scoreboard overlay
        shutil.copytree(ROOT / "data/timelines", DIST / "timelines")
    for old, new in cfg.get("redirects", {}).items():  # old URLs keep working
        if old.startswith("_"):
            continue
        target = site.url(new)
        canonical = layout.abs_url(new) or target  # the production address of the new page
        page = DIST / old / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(f'<!doctype html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{canonical}">'
                        f'<script>location.replace("{target}"+location.hash)</script>'
                        f'<meta http-equiv="refresh" content="0; url={target}"><a href="{target}">Moved here</a>\n', encoding="utf-8")
    for f in ROOT.glob("*.txt"):  # verification files at the site root (32 hex characters + .txt)
        if re.fullmatch(r"[0-9a-f]{32}\.txt", f.name):
            shutil.copy(f, DIST / f.name)
    if (ROOT / "favicon.ico").is_file():  # browsers ask the site root for /favicon.ico (16/32/48 px)
        shutil.copy(ROOT / "favicon.ico", DIST / "favicon.ico")
    from layout import abs_url, origin  # noqa: PLC0415
    o = origin()
    listed = [(p, h) for p, h in out if not p.endswith(".html") and not p.startswith("hd-check")
              and not pagefacts.forwards(h)]  # every page but 404 and the forwarding pages
    if o:
        (DIST / "sitemap.xml").write_text(pagefacts.sitemap_xml([abs_url(p) for p, _ in listed], pagefacts.build_date()),
                                          encoding="utf-8")
        short, full = pagefacts.text_copies(site, listed, o)
        (DIST / "llms.txt").write_text(short, encoding="utf-8")
        (DIST / "llms-full.txt").write_text(full, encoding="utf-8")
    (DIST / "robots.txt").write_text(pagefacts.robots_txt(o), encoding="utf-8")
    if (ROOT / "CNAME").is_file():  # custom domain for GitHub Pages
        shutil.copy(ROOT / "CNAME", DIST / "CNAME")
    if not maxq.on(cfg):
        pagefacts.check(DIST, o)  # page heads and site files complete (stops the build otherwise)
    return len(out)


def paper_check(site) -> None:
    """The paper edition's medal tables must equal the paper's (data/paper_edition.json expect_*): stop the build otherwise."""
    exp = medals.paper(site)
    got_e = {r["model"]: [r["gold"], r["silver"], r["bronze"]] for r in medals.episodic_medals(site)["table"]}
    got_c = {r["model"]: [r["gold"], r["silver"], r["bronze"]] for r in site.results.get("medal_table", [])}
    for name, want, got in (("Episodic", exp.get("expect_episodic_medals"), got_e), ("Continual", exp.get("expect_continual_medals"), got_c)):
        if want and want != {k: v for k, v in got.items() if k in want}:
            raise SystemExit(f"{name} medal table differs from the paper: site {got} v paper {want}")


FILM_MAX_MB = 95        # the film in the site repo (GitHub refuses files over 100 MB; 12-03: 1080p 2-pass at ~91 MB)
POSTER_MAX_KB = 300


def prune_media(out) -> None:
    """Delete from DIST/assets/media every file no page, script or stylesheet names (production with media_hd_only)."""
    import re as _re  # noqa: PLC0415
    texts = [h for _, h in out] + [p.read_text(encoding="utf-8", errors="ignore") for p in (DIST / "assets").rglob("*")
                                   if p.suffix in (".js", ".css") and "/media/" not in str(p)]
    used = set()
    for t in texts:
        used |= set(_re.findall(r'assets/media/([A-Za-z0-9_./@%-]+?\.(?:mp4|jpg|jpeg|png|webp|svg|vtt|json|webm))', t))
    media = DIST / "assets" / "media"
    gone = 0
    for p in sorted(media.rglob("*")):
        if p.is_file() and str(p.relative_to(media)) not in used:
            gone += p.stat().st_size
            p.unlink()
    print(f"media: {len(used)} files named by the pages; {gone / 1e6:.0f} MB of unnamed files left out of the build")


def film_check(site) -> None:
    """site.json film.show = true needs the web copy and its poster in assets/media (film.src / film.poster): present,
    MP4 with the index at the front (faststart, so playback starts before the whole file is loaded), <= 50 MB, poster
    <= 300 KB. Stops the build otherwise; with film.show false nothing is checked and the hero has no Film entry."""
    f = home.film_cfg(site)
    if not f.get("show") or str(f.get("src") or "").startswith("http"):
        return
    if not f.get("src"):
        raise SystemExit("film.show is on but film.src is empty")
    path = ROOT / ("assets/media" + f["src"])
    if not path.is_file():
        raise SystemExit(f"film.show is on but the film is missing: {path.relative_to(ROOT)}")
    mb = path.stat().st_size / 1e6
    if mb > FILM_MAX_MB:
        raise SystemExit(f"film web copy is {mb:.1f} MB (limit {FILM_MAX_MB} MB): re-encode it")
    head = path.open("rb").read(1 << 16)
    moov, mdat = head.find(b"moov"), head.find(b"mdat")
    if moov < 0 or (0 <= mdat < moov):
        raise SystemExit("film web copy is not faststart (moov after mdat): re-encode with -movflags +faststart")
    if f.get("poster"):
        pp = ROOT / ("assets/media" + f["poster"])
        if not pp.is_file() or pp.stat().st_size > POSTER_MAX_KB * 1024:
            raise SystemExit(f"film poster missing or over {POSTER_MAX_KB} KB: {pp.relative_to(ROOT)}")


def mtime() -> float:
    return max((p.stat().st_mtime for w in WATCHED for p in ([w] if w.is_file() else w.rglob("*")) if p.is_file()),
               default=0)


def serve(port: int, host: str, base: str | None):
    def watch():
        last = mtime()
        while True:
            time.sleep(0.7)
            now = mtime()
            if now != last:
                last = now
                try:
                    print(f"  rebuilt ({build(base)} pages)", flush=True)
                except Exception as e:  # keep serving the last good build
                    print(f"  build failed: {e!r}", flush=True)

    threading.Thread(target=watch, daemon=True).start()

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send_head(self):  # serve dist/404.html for missing pages
            path = self.translate_path(self.path)
            if not Path(path).exists() and not Path(path, "index.html").exists():
                self.path = "/404.html"
            return super().send_head()

        def end_headers(self):
            self.send_header("Cache-Control", "no-store")
            super().end_headers()

    httpd = http.server.ThreadingHTTPServer((host, port), functools.partial(Handler, directory=str(DIST)))
    print(f"\n  Embodied Olympics  →  http://localhost:{port}/\n  (edits rebuild automatically; Ctrl-C stops)\n", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--serve", type=int, metavar="PORT", help="serve after building")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--base", help="URL base path (default from site.json)")
    a = ap.parse_args()
    n = build(a.base)
    print(f"built {n} pages into {DIST}")
    if a.serve:
        serve(a.serve, a.host, a.base)
