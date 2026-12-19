"""Files and page-head blocks written by build.py after the pages:

- a JSON-LD block (schema.org) and, on /paper/, citation_* tags in every page head;
- robots.txt and sitemap.xml (every page, with the build date);
- llms.txt (what the site is, one line per page) and llms-full.txt (the text of every page, as Markdown);
- check(): stops the build when a page head or one of these files is incomplete.
"""
from __future__ import annotations

import html as H
import json
import re
import struct
import subprocess
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

AGENTS = ["*", "Googlebot", "Bingbot", "Applebot", "Applebot-Extended", "Google-Extended", "GPTBot", "OAI-SearchBot",
          "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Perplexity-User", "CCBot",
          "Meta-ExternalAgent", "Meta-ExternalFetcher", "Amazonbot", "DuckAssistBot", "MistralAI-User", "Bytespider"]
EFE = "https://www.embodied-first-exam.ai/"
ROBOARC = "https://roboarc.embodied-first-exam.ai/"
CODE = "https://github.com/mll-lab-nu/embodied-olympics"
REPLAYS = "https://huggingface.co/datasets/embodied-olympics/release1-replays"
BLOG = EFE + "blogs/embodied-olympics/"
MANLING = {"@type": "Person", "@id": "https://limanling.github.io/#person", "name": "Manling Li",
           "url": "https://limanling.github.io/", "sameAs": ["https://scholar.google.com/citations?user=6U4SXnUAAAAJ"]}
# shared definitions (the same wording on the Embodied First Exam and RoboARC sites)
D1 = ("Robot-use agents (RUA) are AI agents that operate robots the way computer-use agents operate computers: a coding "
      "agent controls a robot directly, writes its control code, or trains a policy for it.")
D2 = ("Embodied First Exam (EFE) is an agentic robotics benchmark for robot-use agents: coding agents are tested on 1,156 "
      "robot tasks in 35 suites with 47 robots.")
D3 = ("RoboARC is a suite of the Embodied First Exam: 90 physical puzzles that test robotic manipulation under spatial "
      "constraints, on rigid and deformable objects, with three robots in MuJoCo.")
D4 = ("Embodied Olympics is a real-time agent benchmark for robots: coding agents build, run and keep improving robot "
      "control systems in 18 sports, 16 of them played in real time, and compete against each other.")
D5 = ("Its Continual format tests self-improvement through competition: code, trained weights and experience carry over "
      "from match to match, and agents revise their own robot systems between matches, in seven-match series also against "
      "opponent agents that keep updating their own programs.")
KEYWORDS = ("real-time agents, real-time agent benchmark, real-time embodied agents, agentic robotics, agentic robotics "
            "benchmark, robot-use agents, coding agents for robotics, robotics benchmark, embodied AI benchmark, "
            "self-improving agents, continual learning through competition, autoresearch for robot policies, humanoid "
            "soccer, humanoid robot sports, robot table tennis, RoboCup, multi-agent competition")
# pages that would otherwise share the site's general description get their own
DESCRIPTIONS = {
    "": "A real-time agent benchmark: coding agents build, run and keep improving robot control systems in 18 sports, "
        "16 played in real time, and compete.",
    "sports/": "The 18 sports of Embodied Olympics, from humanoid soccer and tennis to drone racing: robots, sensors, "
               "rules and match replays.",
    "leaderboard/": "Embodied Olympics leaderboard: medal tables, Elo strength and head-to-head records of coding "
                    "agents in Episodic and Continual Learning.",
    "findings/": "How coding agents engineer robot systems, keep improving them across matches through competition, "
                 "read opponents and judge their own updates.",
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


def _homepages() -> dict:
    """Author name -> public page, from data/team.json (the home page's team section)."""
    f = ROOT / "data" / "team.json"
    if not f.is_file():
        return {}
    return {m["name"]: m["url"] for m in json.loads(f.read_text(encoding="utf-8")).get("members", []) if m.get("url")}


def _people():
    import paperpage  # noqa: PLC0415
    aff, urls = dict(paperpage.AFFIL), _homepages()
    out = []
    for n, a, _ in paperpage.AUTHORS:
        p = {"@type": "Person", "name": n, "affiliation": {"@type": "CollegeOrUniversity", "name": aff[a]}}
        if n == MANLING["name"]:
            p.update({k: v for k, v in MANLING.items() if k != "@type"})
        elif urls.get(n):
            p["url"] = urls[n]
        out.append(p)
    return out


def mp4_seconds(f: Path) -> float:
    """Duration of a faststart MP4 from its mvhd box (0 if not found in the first megabyte)."""
    try:
        with f.open("rb") as fh:
            b = fh.read(1 << 20)
    except OSError:
        return 0
    i = b.find(b"mvhd")
    if i < 0:
        return 0
    if b[i + 4] == 0:
        ts, du = struct.unpack(">II", b[i + 16:i + 24])
    else:
        ts, du = struct.unpack(">IQ", b[i + 24:i + 36])
    return du / ts if ts else 0


def iso_duration(sec: float) -> str:
    sec = int(round(sec))
    return f"PT{sec // 60}M{sec % 60}S" if sec >= 60 else f"PT{sec}S"


def _og_size(html: str, origin: str) -> str:
    """og:image:width / height from the image file the page finally names (the HD rewrite may have swapped it)."""
    from layout import jpeg_size  # noqa: PLC0415
    m = re.search(r'<meta property="og:image" content="([^"]+)">', html)
    if not m or not m.group(1).startswith(origin + "/"):
        return html
    w, h = jpeg_size(ROOT / m.group(1)[len(origin) + 1:].split("?", 1)[0])
    html = re.sub(r'<meta property="og:image:(width|height)" content="\d+">\n', "", html)
    if w and h:
        html = html.replace(m.group(0), m.group(0) + f'\n<meta property="og:image:width" content="{w}">'
                            f'\n<meta property="og:image:height" content="{h}">', 1)
    return html


def head_block(site, path: str, html: str, origin: str) -> str:
    """The page's JSON-LD (and citation_* tags on /paper/), inserted before </head>."""
    import paperpage  # noqa: PLC0415
    if not origin:
        return html
    html = _og_size(html, origin)
    if path.endswith(".html") or forwards(html):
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
    person = {"@type": "Person", "@id": MANLING["@id"], "name": MANLING["name"], "url": MANLING["url"]}
    website = {"@type": "WebSite", "@id": origin + "/#website", "url": origin + "/", "name": name,
               "alternateName": ["Embodied Olympics benchmark", paperpage.TITLE,
                                 "Embodied Olympics: a real-time agent benchmark", "Embodied Agent Olympics"],
               "description": site.cfg["description"], "inLanguage": "en",
               "publisher": {"@type": "Organization", "@id": EFE + "#org", "name": "Embodied First Exam", "url": EFE},
               "isPartOf": {"@id": EFE + "#website"}, "creator": _people(),
               "mentions": [{"@type": "ScholarlyArticle", "@id": ROBOARC + "#paper",
                             "name": "RoboARC: Physical Puzzles for Robotic Manipulation under Spatial Constraints",
                             "url": ROBOARC, "sameAs": "https://arxiv.org/abs/2611.33390"}]}
    article = {"@type": "ScholarlyArticle", "@id": paper_url + "#paper", "headline": paperpage.TITLE,
               "name": paperpage.TITLE, "author": _people(), "abstract": paperpage.ABSTRACT, "url": paper_url,
               "datePublished": "2026", "inLanguage": "en", "isAccessibleForFree": True,
               "encoding": {"@type": "MediaObject", "contentUrl": pdf_url, "encodingFormat": "application/pdf"},
               "keywords": KEYWORDS,
               "about": ["Agentic robotics", "Coding agents", "Robot competition", "Embodied AI benchmark",
                         "Real-time robot control", "Self-improving agents", "Real-time agents",
                         "Agent self-improvement through competition", "Humanoid robot sports"],
               # the paper's bibliography cites the Embodied First Exam (arXiv 2611.12177); RoboARC, which the paper does
               # not cite, is linked from the site (footer) instead, as the WebSite's mentions
               "citation": [{"@type": "ScholarlyArticle", "@id": EFE + "#paper", "name": "Embodied First Exam",
                             "url": EFE, "sameAs": "https://arxiv.org/abs/2611.12177"}],
               "isBasedOn": {"@id": origin + "/#code"},
               "isPartOf": {"@id": origin + "/#website"}}
    code = {"@type": "SoftwareSourceCode", "@id": origin + "/#code", "name": "Embodied Olympics", "codeRepository": CODE,
            "url": CODE, "programmingLanguage": "Python", "creator": _people()}
    replays = {"@type": "Dataset", "@id": origin + "/#replays", "name": "Embodied Olympics match replays",
               "description": "Full match replays and highlights of Embodied Olympics, in which coding agents write the "
                              "programs that control the robots.",
               "url": REPLAYS, "creator": _people(), "isAccessibleForFree": True}
    webpage = {"@type": "WebPage", "@id": url + "#page", "url": url, "name": title, "description": desc,
               "isPartOf": {"@id": origin + "/#website"}, "inLanguage": "en"}
    graph = [website, webpage]
    if path in ("", "paper/"):
        graph += [article, code, replays]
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
        video = {"@type": "VideoObject", "name": f"{name}: the film",
                 "description": "The Embodied Olympics film: replays of recorded simulation runs of robots whose control "
                                "programs were written by coding agents.",
                 "thumbnailUrl": origin + "/assets/media" + film.get("poster", ""),
                 "contentUrl": origin + "/assets/media" + film["src"], "uploadDate": build_date(),
                 "isPartOf": {"@id": origin + "/#website"}}
        sec = 0 if film["src"].startswith("http") else mp4_seconds(ROOT / ("assets/media" + film["src"]))
        if sec:
            video["duration"] = iso_duration(sec)
        graph.append(video)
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
    authors = ", ".join(n for n, _, _ in paperpage.AUTHORS if n != MANLING["name"])
    head = (f"# {name}\n\n> {D4}\n\n"
            f"Paper: {paperpage.TITLE} ({origin}/paper/)\n"
            f"Authors: {authors} and Manling Li (last author, Northwestern University; https://limanling.github.io/)\n"
            f"Site: {origin}/\nPaper (PDF): {origin}/assets/{paperpage.PDF}\nCode: {CODE}\n"
            f"Match replays (Hugging Face): {REPLAYS}\nBlog post: {BLOG}\nPart of the Embodied First Exam: {EFE}\n"
            f"\n## What this benchmark is for\n\n{D4} {D5} During a match, play runs on the wall clock and pauses for "
            "short review breaks in which the agent can improve its program. Agents command the robots at the low level and "
            "engineer everything above it themselves, from perception to decisions, within fixed time and compute budgets.\n"
            f"\n## Related work by the same group\n\n- Embodied First Exam ({EFE}; arXiv 2611.12177): {D2}\n"
            f"- RoboARC ({ROBOARC}; arXiv 2611.33390): {D3}\n")
    faq = ("\n## Questions\n\n"
           "### What is a benchmark for real-time embodied agents?\n\n"
           f"{D4} In 16 of the 18 sports the world does not wait for the agent: the program that the agent wrote controls "
           "the robot while the match runs in real time, and play pauses only for short review breaks.\n\n"
           "### Can coding agents improve robot policies through competition?\n\n"
           "The paper finds that agents can improve their systems across matches: three of six agents improve over a Continual season, and against the RoboCup champions' "
           "software GPT-6.2 Astra loses its first five matches and then wins the last two. In seven-match series among "
           "three strong agents, both sides of every pair gain from their own updates. Their self-assessment is weak: "
           "they claim gains after 78% of 321 updates, but only 13% are measured better.\n\n"
           "### What benchmarks exist for agentic robotics and robot-use agents?\n\n"
           f"{D1} {D2} {D3} {D4}\n")
    short = [head, "\n## Pages\n"]
    full = [head, "\n## Abstract\n\n" + paperpage.ABSTRACT + "\n" + faq
            + "\n## Citation\n\n```bibtex\n" + paperpage.BIBTEX + "\n```\n"]
    for path, html in pages:
        url = origin + "/" + path
        short.append(f"- [{_title(html)}]({url}): {_meta(html, 'name', 'description')}\n")
        full.append(f"\n\n---\n\n# {_title(html)}\n\nURL: {url}\n\n{page_text(html)}\n")
    short.append(f"\n## Full text\n\n- [Every page as plain text]({origin}/llms-full.txt)\n")
    return "".join(short), "".join(full)


# ---- the check ----------------------------------------------------------------------------------------------------

def check(dist: Path, origin: str) -> None:
    """Stops the build with the list of problems."""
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
        if rel.startswith("sports/") and len(_meta(s, "name", "description")) > 160:
            bad.append(f"{rel}: description longer than 160 characters")
    for t in ("llms.txt", "llms-full.txt"):
        if origin and not (dist / t).is_file():
            bad.append(f"{t} missing")
    if bad:
        raise SystemExit("page heads and site files:\n  " + "\n  ".join(bad))
