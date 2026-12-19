"""Shared page chrome: <head>, top bar, footer, and small helpers used by every page."""
from __future__ import annotations

import html
import os
import re

from pathlib import Path

E = html.escape
ROOT = Path(__file__).resolve().parent.parent


_MEDIA_HASH: dict = {}


def media_hash(f: Path) -> str:
    """First 8 hex of a media file's sha256, for ?v= on local video / poster URLs (Chi 12-03): a replaced file gets a
    new URL, so no browser can show a cached old copy. Cached per build by (path, size, mtime)."""
    st = f.stat()
    k = (str(f), st.st_size, st.st_mtime_ns)
    if k not in _MEDIA_HASH:
        import hashlib  # noqa: PLC0415
        h = hashlib.sha256()
        with f.open("rb") as fh:
            for b in iter(lambda: fh.read(1 << 20), b""):
                h.update(b)
        _MEDIA_HASH[k] = h.hexdigest()[:8]
    return _MEDIA_HASH[k]


class Site:
    """Everything a page needs: config + data, plus URL helpers."""

    def __init__(self, cfg: dict, sports: list, models: list, media: dict, results: dict):
        self.cfg = cfg
        self.sports = sports
        self.sport_by_id = {s["id"]: s for s in sports}
        # model colours as CSS variables (page() writes them per theme): m["colour"] becomes the style value used in
        # every --c:... attribute, so the light / dark variants and the light-theme outline follow the theme
        for m in models:
            k = m["entry"].split("@")[0].split("-")[0]
            m.setdefault("hex", m["colour"])
            m["css_key"] = k
            # Chi 11-25: no per-model colours on leaderboards, tables or charts (with more models they stop being
            # distinguishable); the model colour stays only where the robots wear it: the replay scoreboard overlay
            m["video_colour"] = f"var(--m-{k});--ol:var(--m-{k}-ol)"
            m["line_colour"] = m["video_colour"]  # Chi 11-25 round 5: model colours on multi-model LINE charts only
            m["colour"] = "var(--neutral-mark);--ol:transparent"
        self.models = models
        # the entries on each leaderboard (models.json "boards", default both): every model is on Episodic Learning;
        # an Episodic-only entrant (Claude Fable 5.2, 11-10) stays out of every Continual Learning table and widget
        self.continual_models = [m for m in models if "continual" in m.get("boards", ["episodic", "continual"])]
        self.media = media
        self.results = results
        self.icon_ids = set()

    # ---- URLs
    def url(self, path: str = "") -> str:
        """A site-internal link, respecting the configured base path."""
        base = self.cfg.get("base", "/").rstrip("/") + "/"
        return base + path.lstrip("/")

    def murl(self, path: str | None) -> str | None:
        """A media path from the data files -> the URL the page uses.

        media_base "local": files live in the repo under assets/media/ (tools/fetch_media.py puts them there);
        a 2560x1440 master maps to assets/media/release/full/prev-<clip>-1440p.mp4 when that file exists.
        Returns None when a file is not available, so callers can fall back (e.g. HD -> 720p) or hide a link."""
        if not path:
            return None
        if path.startswith("http"):
            return path
        if self.cfg.get("media_base") != "local":
            return self.cfg["media_base"].rstrip("/") + path
        if path.startswith("/exam-media/masters/"):
            rel = f"assets/media/release/full/prev-{path.split('/')[3]}-1440p.mp4"
        else:
            rel = "assets/media" + path
        f = ROOT / rel
        return self.url(rel) + "?v=" + media_hash(f) if f.is_file() else None

    def asset(self, path: str) -> str:
        """An asset URL; stylesheets and scripts carry the build version (?v=) so browsers fetch each new build."""
        v = self.cfg.get("_v")
        q = f"?v={v}" if v and path.endswith((".css", ".js")) else ""
        return self.url("assets/" + path) + q

    def vasset(self, path: str) -> str:
        """An asset URL with ?v=<first 8 hex of the file's sha256>: changes only when the file changes, so browsers that
        cache icons hard (favicons) fetch a new file at once."""
        import hashlib  # noqa: PLC0415
        f = ROOT / "assets" / path
        v = hashlib.sha256(f.read_bytes()).hexdigest()[:8] if f.is_file() else ""
        return self.url("assets/" + path) + (f"?v={v}" if v else "")

    def sport_url(self, s: dict) -> str:
        return self.url(f"sports/{slug(s)}/")

    # ---- edition label
    def edition_label(self) -> str:
        ed = self.cfg.get("edition")
        return f'{self.cfg["edition_ordinal"]} · {ed}' if ed else self.cfg["edition_ordinal"]

    def ext_link(self, key: str, label: str, cls: str = "") -> str:
        href = self.cfg["links"].get(key)
        if href and key in (self.cfg.get("links_pending") or {}):  # address known, not public yet: named, not linked
            return f'<span class="{cls} is-todo" title="{E(self.cfg["links_pending"][key])}">{E(label)} · {E(self.cfg["links_pending"][key])}</span>'
        if href:
            return f'<a class="{cls}" href="{E(href)}" target="_blank" rel="noopener">{E(label)} <span class="ext">↗</span></a>'
        return ""


def slug(s: dict) -> str:
    return s["page_url"].rstrip("/").split("/")[-1]


def model_name(m: dict | str) -> str:
    """Display name: drop the '(TODO: ...)' notes kept in the data files."""
    name = m["name"] if isinstance(m, dict) else m
    return re.sub(r"\s*\(TODO[^)]*\)", "", name).strip()


def short_name(m: dict) -> str:
    """One-word label for matrices and widgets: models.json "short", else the first word of the name."""
    return m.get("short") or model_name(m).split(" ")[0]


def todo(v) -> str | None:
    """None for a value that is missing or still TODO."""
    if v is None:
        return None
    if isinstance(v, str) and (v.strip() == "" or v.strip().upper().startswith("TODO")):
        return None
    return v


_LOGO_CACHE: dict = {}


def model_logo(site: "Site", m: dict, cls: str = "mlogo") -> str:
    """The model's logo as inline SVG (fill follows currentColor); empty if none is mapped in site.json."""
    key = site.cfg.get("model_icons", {}).get(m["name"])
    if not key:
        return ""
    if key not in _LOGO_CACHE:
        from pathlib import Path
        f = Path(__file__).resolve().parent.parent / "assets" / "models" / f"{key}.svg"
        svg = f.read_text(encoding="utf-8") if f.exists() else ""
        svg = re.sub(r"<title>.*?</title>", "", svg)
        svg = re.sub(r'\s(width|height|style)="[^"]*"', "", svg, count=3)
        _LOGO_CACHE[key] = svg
    svg = _LOGO_CACHE[key]
    return svg.replace("<svg ", f'<svg class="{cls}" aria-hidden="true" ', 1) if svg else ""


def ink_on(hex_colour: str) -> str:
    """Dark or light foreground for a colour background (WCAG relative luminance)."""
    r, g, b = (int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    lin = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4  # noqa: E731
    return "#0B0C0E" if 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b) > 0.3 else "#FFFFFF"


def icon(sport_id: str, cls: str = "pic") -> str:
    return f'<svg class="{cls}" aria-hidden="true"><use href="#i-{E(sport_id)}"/></svg>'


MARK = (
    '<svg class="mark" viewBox="0 0 32 32" aria-hidden="true">'
    '<path d="M24 5H7v22h17M7 16h9" fill="none" stroke="currentColor" stroke-width="4" '
    'stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="22.5" cy="16" r="3.4" fill="var(--accent)"/></svg>'
)

def brand_mark(site: "Site") -> str:
    """Chi's 01 Arena mark: silver on the dark bar (dark theme), the black ink version in the light theme (CSS swaps them)."""
    return (f'<img class="mark mark--light" src="{site.asset("brand/mark-light.png")}" alt="" width="50" height="22">'
            f'<img class="mark mark--ink" src="{site.asset("brand/mark-ink.png")}" alt="" width="50" height="22">')


THEME_ICONS = (
    '<svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
    '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg>'
    '<svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round">'
    '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
)

NAV = [
    ("sports/", "Sports"),
    ("leaderboard/", "Leaderboard"),
    ("findings/", "Findings"),
    # ("documents/", "Documents"),   # hidden until the docs site exists (Chi 11-10)
]


def page(site: Site, *, path: str, title: str | None, body: str, description: str | None = None,
         dark_top: bool = False, body_class: str = "", css: tuple = (), og_image_path: str | None = None,
         og_image_alt: str | None = None) -> str:
    """Wrap a page body in the full document. og_image_path: a page's own share image (a site URL path, e.g. a sport's
    still); default OG_IMAGE."""
    cfg = site.cfg
    full_title = f"{title} · {cfg['name']}" if title else (cfg.get("home_title") or f"{cfg['name']} — {cfg['tagline']}")
    share_title = full_title if title else (cfg.get("og_title") or full_title)
    desc = description or cfg["description"]
    img_url, img_w, img_h = og_image(site, og_image_path)
    img_alt = og_image_alt or OG_IMAGE_ALT
    img_size = (f'<meta property="og:image:width" content="{img_w}">\n<meta property="og:image:height" content="{img_h}">\n'
                if img_w and img_h else "")
    nav = "".join(
        f'<a href="{site.url(p)}"{" aria-current=page" if path.startswith(p) else ""}>{E(label)}</a>'
        for p, label in NAV + ([("how-it-works/", "How it works")] if re.search(r"-pc$", os.environ.get("EO_PAPER_FIG2", cfg.get("paper_fig2") or "")) else [])
        + ([("platform/", "Platform")] if _platform_nav(cfg) else [])
    )
    topbar = f"""
<header class="top{' top--over' if dark_top else ''}" data-top>
  <div class="top-in">
    <a class="brand" href="{site.url()}" aria-label="{E(cfg['name'])} home">{brand_mark(site)}<span class="brand-word">{E(cfg['name'])}</span></a>
    <nav class="nav" aria-label="Main">{nav}</nav>
    <button class="theme-btn" type="button" data-theme-toggle aria-label="Switch to night mode">{THEME_ICONS}</button>
    <button class="menu-btn" type="button" aria-label="Menu" aria-expanded="false" data-menu><span></span><span></span></button>
  </div>
</header>"""
    return f"""<!doctype html>
<html lang="en"{f' data-kc="{E(site.cfg["kimi_chart"])}"' if site.cfg.get("kimi_chart") else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full_title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(share_title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{E(cfg['name'])}">
<meta property="og:image" content="{E(img_url)}">
{img_size}<meta property="og:image:alt" content="{E(img_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{E(share_title)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{E(img_url)}">
<meta name="twitter:image:alt" content="{E(img_alt)}">
<meta name="theme-color" content="#F4F3EF">
{"<meta http-equiv=\"Cache-Control\" content=\"no-cache\">" if site.cfg.get("preview_max_quality") or __import__("os").environ.get("EO_PREVIEW_MAXQ") else ""}
<script>(function(){{var t="light";try{{t=localStorage.getItem("eo-theme")||"light"}}catch(e){{}}if(t==="light")document.documentElement.dataset.theme="light"}})()</script>
<link rel="icon" href="{site.vasset('brand/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{site.vasset('brand/favicon-16.png')}" type="image/png" sizes="16x16">
<link rel="icon" href="{site.vasset('brand/favicon-32.png')}" type="image/png" sizes="32x32">
<link rel="icon" href="{site.vasset('brand/favicon-48.png')}" type="image/png" sizes="48x48">
<link rel="icon" href="{site.vasset('brand/favicon-64.png')}" type="image/png" sizes="64x64">
<link rel="apple-touch-icon" href="{site.vasset('brand/apple-touch-icon.png')}">
<link rel="preload" href="{site.asset('fonts/intertight-var.woff2')}" as="font" type="font/woff2" crossorigin>
{_preconnect(path)}<style>{model_vars(site)}</style>
<link rel="stylesheet" href="{site.asset('css/site.css')}">
<link rel="stylesheet" href="{site.asset('css/story.css')}">
{"".join(f'<link rel="stylesheet" href="{site.asset(c)}">' for c in css)}
<link rel="stylesheet" href="{site.asset('css/polish.css')}">
</head>
<body class="{body_class}">
{icon_sprite(site)}
<a class="skip" href="#main">Skip to content</a>
{topbar}
<main id="main">
{lazy_media(body)}
</main>
{footer(site)}
<script src="{site.asset('js/site.js')}" defer></script>
</body>
</html>
"""


def _preconnect(path: str) -> str:
    """Pages that play match videos (sport pages) open the two hosts of the match-video dataset early (VIDPERF N5);
    no crossorigin: media requests are no-cors."""
    if not path.startswith("sports/"):
        return ""
    return '<link rel="preconnect" href="https://huggingface.co">\n<link rel="preconnect" href="https://us.aws.cdn.hf.co">\n'


def lazy_media(html_s: str) -> str:
    """Images and video posters load near the viewport only (VIDPERF N3): poster= becomes data-poster= (the hero's own
    videos keep theirs), <img> without a loading attribute gets loading="lazy" (the hero's still is a <link preload>), and
    <image href=> inside the figures becomes data-href=; site.js restores them 400 px before they scroll into view."""
    def vid(m):
        tag = m.group(0)
        return tag if re.search(r'class="[^"]*\b(h3-v|h2o-v)\b', tag) or "data-eager" in tag else tag.replace(' poster="', ' data-poster="', 1)
    html_s = re.sub(r'<video\b[^>]*\bposter="[^"]*"[^>]*>', vid, html_s)
    html_s = re.sub(r'<img\b(?![^>]*\bloading=)', '<img loading="lazy"', html_s)
    return re.sub(r'<image\b([^>]*?)\shref="', r'<image\1 data-href="', html_s)


OG_IMAGE = "assets/media/eo/img/poster/soccer_ssl_r1107.jpg"  # an existing 1280x720 still (Wheeled Soccer, 11 v 11)


def origin() -> str:
    """"https://<custom domain>" from the repository's CNAME (empty without one): the site's absolute address."""
    f = ROOT / "CNAME"
    host = f.read_text(encoding="utf-8").strip() if f.is_file() else ""
    return f"https://{host}" if host else ""


def abs_url(path: str) -> str:
    """The production address of a site path (canonical links, og:url, sitemap): origin + "/" + path, base path ignored."""
    o = origin()
    return (o + "/" + path.lstrip("/")) if o else ""


OG_IMAGE_ALT = "A Wheeled Soccer match in Embodied Olympics, eleven robots a side"


def jpeg_size(f: Path) -> tuple[int, int]:
    """(width, height) of a JPEG file from its SOF marker, (0, 0) if it cannot be read."""
    try:
        b = f.read_bytes()
    except OSError:
        return 0, 0
    i = 2
    while i + 9 < len(b) and b[:2] == b"\xff\xd8":
        if b[i] != 0xFF:
            return 0, 0
        m, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], "big")
        if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            return int.from_bytes(b[i + 7:i + 9], "big"), int.from_bytes(b[i + 5:i + 7], "big")
        i += 2 + n
    return 0, 0


def og_image(site: Site, path: str | None = None) -> tuple[str, int, int]:
    """(absolute URL, width, height) of the share image: the custom domain (CNAME) + the page's base path. path: a site
    URL path of a local image (from Site.murl / Site.url), else OG_IMAGE."""
    if path and path.startswith("http"):
        return path, 0, 0
    f = ROOT / "CNAME"
    host = f.read_text(encoding="utf-8").strip() if f.is_file() else ""
    url = path or site.url(OG_IMAGE)
    base = site.url("")
    rel = url.split("?", 1)[0]
    rel = rel[len(base):] if rel.startswith(base) else rel.lstrip("/")
    w, h = jpeg_size(ROOT / rel) if rel.lower().endswith((".jpg", ".jpeg")) else (0, 0)
    return (f"https://{host}" if host else "") + url, w, h


def _platform_nav(cfg: dict) -> bool:
    """site.json platform_nav (EO_PLATFORM_NAV): a main-nav item for the Platform page (only with platform_page on)."""
    def yes(v):
        return str(v or "").strip().lower() in ("1", "true", "on", "yes")
    page_on = yes(os.environ["EO_PLATFORM_PAGE"]) if "EO_PLATFORM_PAGE" in os.environ else bool(cfg.get("platform_page"))
    return page_on and yes(os.environ.get("EO_PLATFORM_NAV", cfg.get("platform_nav")))


def model_vars(site: Site) -> str:
    """--m-<model>: the model colour (same in both themes) and --m-<model>-ol: a thin outline on every mark where the colour
    would vanish into the ground (dark theme: Kimi black -> light outline); colour_light replaces a colour that is too pale on white (GLM).
    Dark overlays on footage (.sbo, .stagebg, .shero) use the dark set in both themes."""
    dark = ";".join(f'--m-{m["css_key"]}:{m["hex"]};--m-{m["css_key"]}-ol:{m.get("outline_dark") or "transparent"}' for m in site.models)
    light = ";".join((f'--m-{m["css_key"]}:{m["colour_light"]};' if m.get("colour_light") else "") + f'--m-{m["css_key"]}-ol:transparent'
                     for m in site.models)
    return f':root{{{dark}}}:root[data-theme="light"]{{{light}}}:root[data-theme="light"] .sbo,:root[data-theme="light"] .stagebg,:root[data-theme="light"] .shero{{{dark}}}'


# the sibling sites of the Embodied First Exam, in the footer's resources column
FAMILY = [("https://www.embodied-first-exam.ai/", "Embodied First Exam"), ("https://roboarc.embodied-first-exam.ai/", "RoboARC"),
          ("https://www.embodied-first-exam.ai/blogs/embodied-olympics/", "Blog post")]


def footer(site: Site) -> str:
    cfg = site.cfg
    explore = "".join(f'<li><a href="{site.url(p)}">{E(l)}</a></li>' for p, l in NAV + ([("platform/", "Platform")] if _platform_nav(cfg) else []) + [("watch/", "Watch")])
    import paperpage  # noqa: PLC0415  (the hosted paper, Chi 12-04)
    pp = paperpage.href(site)
    res = ((f'<li><a href="{E(pp)}">Paper</a></li>' if pp else "")
           + "".join(f"<li>{x}</li>" for k, l in [("docs", "Docs"), ("code", "Code"), ("paper", "Paper")]
                     if not (k == "paper" and pp) and (x := site.ext_link(k, l)))
           + "".join(f'<li><a href="{E(h)}">{E(l)}</a></li>' for h, l in FAMILY))
    return f"""
<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <a class="foot-brand" href="{site.url()}">{brand_mark(site)}<span>{E(cfg['name'])}</span></a>
    </div>
    <div class="foot-cols"><ul>{explore}</ul><ul>{res}</ul></div>
    <p class="foot-fine">A research benchmark. Not affiliated with or endorsed by the International Olympic Committee. Footage: replays of recorded simulation runs.</p>
  </div>
</footer>"""


def icon_sprite(site: Site) -> str:
    return site.cfg.get("_sprite", "")


def jump_link(href: str, label: str, extra: str = "") -> str:
    """The home page's one jump-link component (Chi 12-03): text + arrow, the last word and the arrow never part."""
    head, _, last = label.rpartition(" ")
    txt = (E(head) + " " if head else "") + f'<span class="nowrap">{E(last)}&nbsp;<span aria-hidden="true">→</span></span>'
    return f'<a class="link jlink{(" " + extra) if extra else ""}" href="{E(href)}"><span>{txt}</span></a>'
