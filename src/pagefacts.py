"""Machine-readable copies of the site, written by build.py after the pages:

- a JSON-LD block (schema.org) and, on /paper/, citation_* tags in every page head;
- robots.txt (every agent allowed) and sitemap.xml (every page, with the build date);
- llms.txt (what the site is, one line per page) and llms-full.txt (the text of every page, as Markdown);
- check(): stops the build when a page could not be read by outside readers (noindex, Disallow, a missing title,
  description or canonical link, a page left out of the sitemap). Every page stays open to every reader, finished or not.
"""
from __future__ import annotations

import html as H
import json
import re
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

AGENTS = ["*", "Googlebot", "Bingbot", "Applebot", "Applebot-Extended", "Google-Extended", "GPTBot", "OAI-SearchBot",
          "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "CCBot",
          "Meta-ExternalAgent", "Meta-ExternalFetcher", "Amazonbot", "DuckAssistBot", "MistralAI-User", "Bytespider"]
EFE = "https://www.embodied-first-exam.ai/"
# pages that would otherwise share the site's general description get their own (at most 160 characters)
DESCRIPTIONS = {
    "": "Coding agents build, run and revise robot control systems in 18 sports, 16 of them in real time, and compete. "
        "Leaderboard, findings and paper.",
    "sports/": "The 18 sports of Embodied Olympics, from humanoid soccer and tennis to drone racing: robots, sensors, "
               "rules and match replays.",
    "leaderboard/": "Embodied Olympics leaderboard: medal tables, Elo strength and head-to-head records of coding "
                    "agents in Episodic and Continual Learning.",
    "findings/": "What the matches show: how coding agents engineer robot systems, adapt across matches, read "
                 "opponents and judge their own updates.",
    "news/": "News from Embodied Olympics: releases, new sports and the open ranking.",
    "watch/": "Watch Embodied Olympics: the film and replays of official matches between robots programmed by "
              "coding agents.",
}


def build_date() -> str:
    """Date of the commit being built (the checkout's HEAD), else today."""
    try:
        d = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs"], capture_output=True, text=True,
                           timeout=10).stdout.strip()
        return d or date.today().isoformat()
    except Exception:  # noqa: BLE001
        return date.today().isoformat()


def forwards(html: str) -> bool:
    """A forwarding page (old or short address): its canonical link names the target; it is not listed itself."""
    return 'http-equiv="refresh"' in html or "<title>Moved</title>" in html


def _meta(html: str, attr: str, key: str) -> str:
    m = re.search(rf'<meta {attr}="{re.escape(key)}" content="([^"]*)"', html)
    return H.unescape(m.group(1)) if m else ""


def _title(html: str) -> str:
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    return H.unescape(m.group(1)).strip() if m else ""


def _people():
    import paperpage  # noqa: PLC0415
    aff = dict(paperpage.AFFIL)
    return [{"@type": "Person", "name": n, "affiliation": {"@type": "CollegeOrUniversity", "name": aff[a]}}
            for n, a, _ in paperpage.AUTHORS]


def head_block(site, path: str, html: str, origin: str) -> str:
    """The page's JSON-LD (and citation_* tags on /paper/), inserted before </head>."""
    import paperpage  # noqa: PLC0415
    if not origin or path.endswith(".html") or forwards(html):
        return html
    from layout import E  # noqa: PLC0415
    general = f'content="{E(site.cfg["description"])}"'
    if path in DESCRIPTIONS and html.count(general) >= 1:
        head, rest = html.split("</head>", 1)
        html = head.replace(general, f'content="{E(DESCRIPTIONS[path])}"') + "</head>" + rest
    url = origin + "/" + path
    name = site.cfg["name"]
    title, desc = _title(html), _meta(html, "name", "description")
    paper_url, pdf_url = origin + "/paper/", origin + "/assets/" + paperpage.PDF
    website = {"@type": "WebSite", "@id": origin + "/#website", "url": origin + "/", "name": name,
               "alternateName": ["Embodied Olympics benchmark", paperpage.TITLE],
               "description": site.cfg["description"], "inLanguage": "en",
               "publisher": {"@type": "Organization", "name": "Embodied First Exam", "url": EFE}}
    article = {"@type": "ScholarlyArticle", "@id": paper_url + "#paper", "headline": paperpage.TITLE,
               "name": paperpage.TITLE, "author": _people(), "abstract": paperpage.ABSTRACT, "url": paper_url,
               "datePublished": "2026", "inLanguage": "en", "isAccessibleForFree": True,
               "encoding": {"@type": "MediaObject", "contentUrl": pdf_url, "encodingFormat": "application/pdf"},
               "about": ["Agentic robotics", "Coding agents", "Robot competition", "Embodied AI benchmark",
                         "Real-time robot control", "Self-improving agents"],
               "isPartOf": {"@id": origin + "/#website"}}
    webpage = {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc,
               "isPartOf": {"@id": origin + "/#website"}, "inLanguage": "en"}
    graph = [website, webpage]
    if path in ("", "paper/"):
        graph.append(article)
        webpage["about"] = {"@id": paper_url + "#paper"}
    if path:  # breadcrumb: home > section > page
        parts = [p for p in path.strip("/").split("/") if p]
        items = [{"@type": "ListItem", "position": 1, "name": name, "item": origin + "/"}]
        for i in range(len(parts)):
            sub = "/".join(parts[: i + 1]) + "/"
            label = title.split(" · ")[0] if i == len(parts) - 1 else parts[i].replace("-", " ").title()
            items.append({"@type": "ListItem", "position": i + 2, "name": label, "item": origin + "/" + sub})
        graph.append({"@type": "BreadcrumbList", "itemListElement": items})
    film = (site.cfg.get("film") or {})
    if path == "watch/" and film.get("src") and film.get("show"):
        graph.append({"@type": "VideoObject", "name": f"{name}: the film", "description": desc or site.cfg["description"],
                      "thumbnailUrl": origin + "/assets/media" + film.get("poster", ""),
                      "contentUrl": origin + "/assets/media" + film["src"], "uploadDate": build_date(),
                      "isPartOf": {"@id": origin + "/#website"}})
    block = ('<script type="application/ld+json">'
             + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
             + "</script>\n")
    if path == "paper/":
        tags = [("citation_title", paperpage.TITLE)] + [("citation_author", n) for n, _, _ in paperpage.AUTHORS]
        tags += [("citation_publication_date", "2026"), ("citation_pdf_url", pdf_url),
                 ("citation_abstract_html_url", paper_url), ("citation_language", "en")]
        block += "".join(f'<meta name="{k}" content="{H.escape(v)}">\n' for k, v in tags)
    return html.replace("</head>", block + "</head>", 1)


def robots_txt(origin: str) -> str:
    s = "".join(f"User-agent: {a}\nAllow: /\n\n" for a in AGENTS)
    return s + (f"Sitemap: {origin}/sitemap.xml\n" if origin else "")


def sitemap_xml(urls: list[str], day: str) -> str:
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{day}</lastmod></url>\n" for u in urls)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + body + "</urlset>\n")


# ---- page text as Markdown ----------------------------------------------------------------------------------------

def _svg_words(m: re.Match) -> str:
    """A chart keeps its own description (its <title> or aria-label) as one line of text."""
    svg = m.group(0)
    t = re.search(r"<title>(.*?)</title>", svg, re.S) or re.search(r'aria-label="([^"]+)"', svg)
    return f"\n\n[Figure: {t.group(1).strip()}]\n\n" if t else " "


def page_text(html: str) -> str:
    m = re.search(r"<main[^>]*>(.*)</main>", html, re.S)
    s = m.group(1) if m else html
    s = re.sub(r"<(script|style|noscript|template)\b[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<svg\b.*?</svg>", _svg_words, s, flags=re.S | re.I)
    for n in range(1, 5):
        s = re.sub(rf"<h{n}\b[^>]*>(.*?)</h{n}>", lambda x, n=n: f"\n\n{'#' * (n + 1)} {x.group(1)}\n\n", s, flags=re.S | re.I)
    s = re.sub(r"<(br|/p|/li|/tr|/div|/section|/figure|/figcaption|/dd|/dt|/table|/ul|/ol)\b[^>]*>", "\n", s, flags=re.I)
    s = re.sub(r"<li\b[^>]*>", "\n- ", s, flags=re.I)
    s = re.sub(r"</t[dh]>", " | ", s, flags=re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = H.unescape(s)
    lines = [re.sub(r"[ \t ]+", " ", ln).strip(" |") for ln in s.splitlines()]
    out, blank = [], False
    for ln in lines:
        if not ln.strip() or ln.strip() in ("-", "‹", "›", "×"):
            blank = True
            continue
        if blank and out:
            out.append("")
        out.append(ln)
        blank = False
    return "\n".join(out).strip()


def text_copies(site, pages: list[tuple[str, str]], origin: str) -> tuple[str, str]:
    """(llms.txt, llms-full.txt) from the built pages (path, html), in sitemap order."""
    import paperpage  # noqa: PLC0415
    name = site.cfg["name"]
    head = (f"# {name}\n\n> {paperpage.TITLE}. {site.cfg['description']}\n\n"
            f"Site: {origin}/\nPaper (PDF): {origin}/assets/{paperpage.PDF}\nPart of the Embodied First Exam: {EFE}\n")
    short = [head, "\n## Pages\n"]
    full = [head, "\n## Abstract\n\n" + paperpage.ABSTRACT + "\n\n## Citation\n\n```bibtex\n" + paperpage.BIBTEX + "\n```\n"]
    for path, html in pages:
        url = origin + "/" + path
        short.append(f"- [{_title(html)}]({url}): {_meta(html, 'name', 'description')}\n")
        full.append(f"\n\n---\n\n# {_title(html)}\n\nURL: {url}\n\n{page_text(html)}\n")
    short.append(f"\n## Full text\n\n- [Every page as plain text]({origin}/llms-full.txt)\n")
    return "".join(short), "".join(full)


# ---- the check ----------------------------------------------------------------------------------------------------

def check(dist: Path, origin: str) -> None:
    """Every page open to outside readers; stops the build with the list of problems otherwise."""
    bad = []
    robots = (dist / "robots.txt").read_text(encoding="utf-8") if (dist / "robots.txt").is_file() else ""
    if re.search(r"^\s*Disallow:\s*\S", robots, re.M | re.I):
        bad.append("robots.txt has a Disallow line")
    if origin and "Sitemap:" not in robots:
        bad.append("robots.txt names no sitemap")
    smap = (dist / "sitemap.xml").read_text(encoding="utf-8") if (dist / "sitemap.xml").is_file() else ""
    listed = set(re.findall(r"<loc>([^<]+)</loc>", smap))
    for f in sorted(dist.rglob("*.html")):
        if "/assets/" in str(f):
            continue
        s = f.read_text(encoding="utf-8", errors="ignore")
        rel = str(f.relative_to(dist))
        if re.search(r'<meta[^>]+name="(robots|googlebot|bingbot)"[^>]+content="[^"]*(noindex|none)', s, re.I):
            bad.append(f"{rel}: noindex")
        if forwards(s) or rel == "404.html":
            continue  # forwarding pages carry a canonical link to their target; 404.html is served with status 404
        url = origin + "/" + rel.replace("index.html", "")
        for what, ok in (("title", _title(s)), ("description", _meta(s, "name", "description")),
                         ("canonical", 'rel="canonical"' in s), ("JSON-LD", "application/ld+json" in s)):
            if not ok:
                bad.append(f"{rel}: no {what}")
        if origin and url not in listed:
            bad.append(f"{rel}: not in sitemap.xml")
    for t in ("llms.txt", "llms-full.txt"):
        if origin and not (dist / t).is_file():
            bad.append(f"{t} missing")
    if bad:
        raise SystemExit("pages closed to outside readers:\n  " + "\n  ".join(bad))
