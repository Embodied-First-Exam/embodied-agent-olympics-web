"""Preview builds play the highest quality (Chi 12-03: a low rung on the preview reads as "nothing changed").

Switch: site.json preview_max_quality (default off; EO_PREVIEW_MAXQ=1 turns it on for a build). The public build never
sets it, so it keeps the speed-gated loading of site.js / hero3.js. When on, after the pages are made:

  * every local media URL is rewritten to its largest file: a 720p clip eo/media/<id>.mp4 -> its 2560x1440 master
    release/full/prev-<id>-1440p.mp4; a hero span eo/media/hero/<span>.mp4 -> hero/hd/<span>.mp4; a small hero still
    img/hero/lq/<f> -> img/hero/<f>; a 1280x720 poster img/poster/<id>.jpg -> img/poster/hd/<id>.jpg (the same frame
    taken from the master); the film's 720p rung (data-src720) is dropped and final_web.mp4 -> final_master.mp4 when
    the master sits next to it on this host;
  * window.EO_MAXQ = 1 in every page head: site.js, hero3.js and home.js skip their speed, data-saver and screen-size
    gates (HD from the first frame, full stills, no slow-link mode);
  * /hd-check/ lists every video the pages request after the rewrite, with its resolution, and every file that has no
    larger version (those stay as they are).
"""
from __future__ import annotations

import html
import json
import re
import subprocess
from pathlib import Path

from layout import ROOT, media_hash

M = ROOT / "assets" / "media"
HOST = "http://mll-4090-1.cs.northwestern.edu:8042/"
SITE_ROOT = Path("/data/guichi/site_root_8042")
URL = re.compile(r'(?P<pre>[^"\s\'(]*?/assets/media/)(?P<rel>[A-Za-z0-9_./@-]+\.(?:mp4|jpg|png|webp))(?:\?v=[0-9a-f]+)?')
_RES: dict = {}


def on(cfg: dict) -> bool:
    return str(cfg.get("preview_max_quality") or "").strip().lower() in ("1", "true", "on", "yes")


def _better(rel: str) -> str | None:
    """The largest file for one media path (relative to assets/media), or None when there is none larger."""
    p = rel.split("/")
    if re.fullmatch(r"eo/media/hero/[^/]+\.mp4", rel):
        c = f"eo/media/hero/hd/{p[-1]}"
    elif re.fullmatch(r"eo/media/measure/[^/]+\.(mp4|jpg)", rel):   # What we measure: the 1080p cut and its poster
        c = f"eo/media/measure/hd/{p[-1]}"
    elif re.fullmatch(r"eo/media/[^/]+\.mp4", rel):
        c = f"release/full/prev-{p[-1][:-4]}-1440p.mp4"
    elif re.fullmatch(r"eo/img/hero/lq/[^/]+", rel):
        c = f"eo/img/hero/{p[-1]}"
    elif re.fullmatch(r"eo/img/poster/[^/]+\.jpg", rel):
        c = f"eo/img/poster/hd/{p[-1]}"
    else:
        return None
    return c if (M / c).is_file() else None


def res(f: Path) -> str:
    if f not in _RES:
        if f.suffix == ".mp4":
            r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                "-of", "csv=p=0:s=x", str(f)], capture_output=True, text=True).stdout.strip()
        else:
            try:
                from PIL import Image  # noqa: PLC0415
                r = "x".join(map(str, Image.open(f).size))
            except Exception:  # noqa: BLE001
                r = ""
        _RES[f] = r or "?"
    return _RES[f]


def hd_only(cfg: dict) -> bool:
    """site.json media_hd_only (Chi 12-03, production): every visitor gets the largest file; no speed-based switching.
    The 720p files stay only as decode-error fallbacks (hero "span"/"web", sport pages' data-web, measure data-mplay)."""
    return str(cfg.get("media_hd_only") or "").strip().lower() in ("1", "true", "on", "yes")


_KEEP = re.compile(r'(?:data-web="|data-mplay="|"span": "|"web": ")$')


def rewrite(page: str, log: dict, keep_fallback: bool = False) -> str:
    def sub(m):
        rel = m.group("rel")
        if keep_fallback and _KEEP.search(page[max(0, m.start() - 12):m.start()]):
            return m.group(0)   # the 720p decode-error fallback stays as it is
        b = _better(rel)
        if b is None:
            if rel.endswith(".mp4") and not rel.startswith(("release/full/", "eo/media/hero/hd/")):
                log.setdefault("nohd", set()).add(rel)
            return m.group(0)
        log.setdefault("swapped", set()).add((rel, b))
        return m.group("pre") + b + "?v=" + media_hash(M / b)
    page = re.sub(r'\sdata-src720="[^"]*"', "", page)   # the film's 720p rung
    page = URL.sub(sub, page)

    def film(m):   # the film's web encode -> its master next to it on this host
        u = m.group(1)
        if u.startswith(HOST) and u.endswith("/final_web.mp4"):
            mas = u[:-len("final_web.mp4")] + "final_master.mp4"
            if (SITE_ROOT / mas[len(HOST):]).is_file():
                return f'data-src="{mas}"'
        return m.group(0)
    page = re.sub(r'data-src="([^"]+)"', film, page)
    return page.replace("</head>", "<script>window.EO_MAXQ=1</script>\n</head>", 1)


def check_page(site, pages: list, log: dict) -> tuple:
    """/hd-check/: the hero reel's files in order, then every other video the pages request, with resolutions."""
    E = html.escape
    allv = set()
    for _, h in pages:
        for m in re.finditer(r'(?:https?://[^"\s\']+|/[^"\s\']*?/assets/media/[^"\s\'?]+)\.mp4', h):
            allv.add(m.group(0))
    home = next((h for p, h in pages if p in ("", "index.html", "/")), pages[0][1])

    def local(u):
        i = u.find("/assets/media/")
        if i >= 0:
            return M / u[i + len("/assets/media/"):].split("?")[0]
        if u.startswith(HOST):
            return SITE_ROOT / u[len(HOST):].split("?")[0]
        return None

    rows = []
    m = re.search(r'data-hero3-clips>(.*?)</script>', home, re.S)
    clips = []
    if m:
        try:
            clips = json.loads(m.group(1))
        except ValueError:
            clips = []
    for c in clips:
        for key in ("span", "hdspan", "poster"):
            u = c.get(key) or ""
            f = local(u)
            rows.append((c.get("id", ""), key, u.split("/assets/media/")[-1], res(f) if f and f.is_file() else "missing"))
    hero = "".join(f"<tr><td>{E(a)}</td><td>{E(b)}</td><td><code>{E(cc)}</code></td><td>{E(d)}</td></tr>" for a, b, cc, d in rows)
    other = []
    for u in sorted(allv):
        f = local(u)
        short = u.split("/assets/media/")[-1] if "/assets/media/" in u else u
        if "/eo/media/hero/" in u:
            continue
        r = res(f) if f and f.is_file() else ("remote, single file" if u.startswith("https://") else "?")
        other.append(f"<tr><td><code>{E(short)}</code></td><td>{E(r)}</td></tr>")
    nohd = "".join(f"<li><code>{E(x)}</code> ({E(res(M / x))})</li>" for x in sorted(log.get("nohd", ())))
    body = (f"<h1>HD check</h1><p>Preview build with preview_max_quality on: every page sets window.EO_MAXQ = 1 and "
            f"requests the files below. {len(log.get('swapped', ()))} media paths were moved to a larger file.</p>"
            f"<h2>Hero reel</h2><table><tr><th>clip</th><th>field</th><th>file</th><th>size</th></tr>{hero}</table>"
            f"<h2>No larger file (kept as is)</h2><ul>{nohd or '<li>none</li>'}</ul>"
            f"<h2>Every other video URL in the pages</h2><table><tr><th>file</th><th>size</th></tr>{''.join(other)}</table>")
    page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,'
            'initial-scale=1"><title>HD check</title><meta name="robots" content="noindex"><style>body{font:14px/1.45 system-ui,'
            'sans-serif;margin:24px 16px;background:#fff;color:#111}table{border-collapse:collapse;margin:8px 0 24px}td,th{border:'
            '1px solid #ccc;padding:3px 8px;text-align:left}code{font-size:12px}</style></head><body>' + body + "</body></html>")
    return "hd-check", page
