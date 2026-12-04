"""Findings (Chi 11-25, round 4): the paper's results, written as the paper writes them: the conclusion first (the bold
lead sentence of a results paragraph), the supporting numbers second. One section per direction of the results, in the
paper's order and with its section titles, each opening with that section's figure (src/paperfigs.py).
home_section() = one full-screen home section in the style of the others: three findings and a link to the page."""
from __future__ import annotations

import json

import paperfigs
from layout import ROOT, E, Site, page, jump_link


def load() -> dict:
    f = ROOT / "data" / "findings.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


FIGS = {"overall": paperfigs.overall, "physical": paperfigs.physical, "competitive": paperfigs.competitive,
        "engineering": paperfigs.engineering, "season": paperfigs.season,
        "improve": paperfigs.improve}
HOME_FIGS = {"overall": paperfigs.home_strength, "competitive": paperfigs.home_funnel, "adaptive": paperfigs.home_season}


def item(f: dict, claim: bool = True) -> str:
    """One finding in a block's fold; claim=False when the block already shows this claim as its visible sentence."""
    head = f'<strong class="fd-c">{E(f["claim"])}</strong>' if claim else ""
    return f'<li>{head}<span class="fd-sup">{E(f["support"])}</span></li>'


def home_section(site: Site) -> str:
    picks = sorted(((s, f) for s in load().get("sections", []) for f in s["findings"] if f.get("home")), key=lambda x: x[1]["home"])[:3]
    if not picks:
        return ""
    cards = "".join(f'<a class="hf" href="{site.url("findings/")}#{E(OLD_ANCHOR.get(s["id"], s["id"]))}"><span class="hf-fig">{HOME_FIGS.get(s["id"], lambda: "")()}</span>'
                    f'<span class="hf-k">{E(s["title"])}</span><strong class="fd-c">{E(f["claim"])}</strong><span class="fd-sup">{E(f.get("home_support") or f["support"])}</span></a>'
                    for s, f in picks)
    return f"""
<section class="pg pgr2 pglb" data-inview id="findings" data-snav="Findings">
  <div class="wrap">
    <header class="ch-head ch-head--k"><h2>Findings</h2>
      <p class="lbx-def">From the paper&rsquo;s results. <a class="link" href="{site.url("findings/")}">All findings, with the paper&rsquo;s figures →</a></p></header>
    <div class="hf-row">{cards}</div>
  </div>
</section>"""


def home_section_areas(site: Site) -> str:
    """Home layout R2: Findings right after What we measure (Chi 12-03, round 2). The four findings mirror What we
    measure exactly (home.MEASURE_GROUPS is the master): the same two columns under the same group names (left How the
    Agent Builds It: Engineering over Adaptive; right What the System Can Do: Physical over Competitive), read column by
    column, one column on phones in the same order. Each cell has one anatomy: the capability as its label (name in the
    What-we-measure type, with that section's one-liner), a short headline, one supporting line with the number, and a
    figure in a box of one size; cells share rows (subgrid), so headlines, lines and figures line up across the columns.
    The section's exit is one button in the hero's button family."""
    import home  # noqa: PLC0415  (the groups and one-liners of What we measure)
    secs = {s["id"]: s for s in load().get("sections", [])}
    lines = {c[0]: c[5] for c in home.CAPS}
    out = []
    d = load()
    parts = {p["id"]: p for p in d.get("parts") or []}
    for col, (_, group, names) in enumerate(home.MEASURE_GROUPS, 1):
        out.append(f'<span class="kicker hfz-row hfz-c{col}">{E(group)}</span>')
        for r, n in enumerate(names, 1):
            if n not in HOME_CARDS:
                continue
            pid, ti, anchor, figname = HOME_CARDS[n]
            t = parts[pid]["takeaways"][ti]
            # Chi 12-03: Engineering keeps its 89-of-98 mini; the other three are the earlier site-drawn card figures
            fig = (paperfigs.HOME_MINIS[n]() if n == "Engineering" else paperfigs.card_physical_bars() if n == "Physical"
                   else paperfigs.CARD_FIGS[n.lower()]())
            href = f'{site.url("findings/")}#{E(anchor)}'
            sub = HOME_SUBLINK.get(n)
            # a card with a second link (Chi 12-03, Adaptive): a div with a cover link, so the two links do not nest
            opn, cls = ((f'<div class="hfz hfz--sub hfz-c{col} hfz-r{r}"><a class="hfz-cover" href="{href}" aria-label="{E(n)}: the finding"></a>', "</div>")
                        if sub else (f'<a class="hfz hfz-c{col} hfz-r{r}" href="{href}">', "</a>"))
            subl = (f'<a class="hfz-sub" href="{site.url("findings/")}#{E(sub[1])}">{f"<b>{E(sub[2])}:</b> " if len(sub) > 2 else ""}{arrow_text(sub[0])}</a>'
                    if sub else "")
            out.append(opn +
                       f'<span class="hfz-cap"><strong class="hfz-name">{E(n)}</strong><span class="hfz-what">{E(lines.get(n, ""))}</span></span>'
                       f'<span class="hfz-body"><span class="hfz-txt"><strong class="hfz-h">{E(HOME_TEXT[n][0] if n in HOME_TEXT else wording(d, t["head"]))}</strong>'
                       f'<span class="hfz-l">{E(HOME_TEXT[n][1] if n in HOME_TEXT else t["line"])}</span></span><span class="hfz-fig{" hfz-fig--y" if n == "Engineering" else ""}">{fig}</span></span>{subl}{cls}')
    return f"""
<section class="pg pgr2 pglb pg-hfz" data-inview id="findings" data-snav="Findings">
  <div class="wrap hfz-wrap">
    <header class="ch-head ch-head--k hfz-head"><h2>Findings</h2></header>
    <div class="hfz-grid">{"".join(out)}</div>
    <p class="fw-ptr hfz-ptr">{jump_link(site.url("findings/"), "All findings")}</p>
  </div>
</section>"""


def wording(d: dict, text: str) -> str:
    """Chi's site wording where it differs from the paper (data/findings.json site_wording; use_site_wording)."""
    return (d.get("site_wording") or {}).get(text, text) if d.get("use_site_wording") else text


def em(t: dict) -> str:
    return f'<em>{E(t["label"])}</em>' if t.get("label") else ""


# anchors of earlier versions of the page, kept as aliases of the sub-section they became (no link goes dead)
ALIASES = {"overall": ["capability-overall"], "physical": ["capability-physical"], "competitive": ["capability-competitive"],
           "what-agents-build": ["engineering", "engineering-part-what-agents-build"],
           "trained-skills": ["engineering-part-trained-skills"], "testing": ["engineering-part-testing"],
           "across-matches": ["adaptive", "improve", "adaptive-part-across-matches"],
           "co-adaptation": ["adaptive-part-co-adaptation"], "update-loop": ["adaptive-part-update-loop"]}
# home cards (What we measure order) -> (part, takeaway index, sub-section anchor, paper figure or panel crop shown there)
HOME_CARDS = {"Physical": ("capability", 1, "physical", "F_physical"),
              "Competitive": ("capability", 2, "competitive", "F_competitive_a"),
              "Engineering": ("engineering-part", 0, "what-agents-build", "F_engineering_v3_a"),
              "Adaptive": ("adaptive-part", 0, "across-matches", "F_improve_b")}
OLD_ANCHOR = {"engineering": "what-agents-build", "adaptive": "across-matches"}
# the home Physical card (Chi 12-03): the short headline and a sentence matching its mini (data/paper/physical.json, Fable
# 5.2 means 81.31, 88.18, 81.46, 67.02 over 10, 9, 14 and 9 sports); the Findings page keeps the paper's takeaway
def arrow_text(text: str) -> str:
    """Link text with its arrow: the last word and the arrow never part (Chi 12-03)."""
    head, _, last = text.rpartition(" ")
    # one wrapping span: inside a flex link (.link) the parts would otherwise become separate flex items with a gap
    return f'<span>{E(head) + " " if head else ""}<span class="nowrap">{E(last)}&nbsp;<span aria-hidden="true">→</span></span></span>'


# a second, smaller link under a card's sentence (Chi 12-03)
HOME_SUBLINK = {"Adaptive": ("two agents play each other and both keep improving", "co-adaptation", "Co-adaptation")}  # Chi 12-03: the term first
HOME_TEXT = {"Physical": ("Agents plan actions well but often fail to complete them.",
                          "Claude Fable 5.2 scores 81 on state estimation, 88 on prediction and 81 on execution, but 67 on the outcome.")}


def native_on(site: Site) -> bool:
    """site.json findings_native (EO_FINDINGS_NATIVE): the site-drawn figures in place of the paper's (off: Chi 12-03)."""
    import os  # noqa: PLC0415
    v = os.environ.get("EO_FINDINGS_NATIVE", str(site.cfg.get("findings_native") or ""))
    return v.strip().lower() in ("1", "true", "on", "yes")


def _fig(site: Site, key: str, alt: str = "", maxw: int = 0) -> str:
    import findfigs  # noqa: PLC0415
    if key.startswith("paper:"):
        return findfigs.paper_img(site, key[6:], alt, maxw=maxw)
    if key == "overall":
        return findfigs.overall_native(site)
    if key == "overall_switch":
        return findfigs.overall_switch(site)
    if key == "physical":
        return paperfigs.physical(site).replace("</figure>", findfigs.reach(site) + "</figure>", 1)
    if key == "engineering":
        a = paperfigs.engineering(site).replace("<h4>Final level against cost per Episodic seat-match</h4>", "<h4>a · Level against cost</h4>", 1)
        return f'<figure class="nbfig nbfig--3 nbfig--eng"><div class="nb-p nb-p--a">{a}</div>{findfigs.engineering_bc(site)}</figure>'
    if key == "eng_dev":
        return findfigs.eng_dev(site)
    return FIGS[key](site) if key in FIGS else ""


def _slug(t: str) -> str:
    import re  # noqa: PLC0415
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def findings_page(site: Site):
    """The paper's structure (Chi 12-03): three parts with the paper's titles and a sticky side navigation (Part 1 with its
    sub-sections Overall, Physical, Competitive). Each part: its key takeaways, large; then one block per paper figure:
    (sub-section heading,) one sentence, the paper's figure, one line on what to see; the rest folded."""
    import re  # noqa: PLC0415
    import findfold  # noqa: PLC0415
    d = load()
    secs = {s["id"]: s for s in d.get("sections", [])}
    parts = d.get("parts") or []
    nat = native_on(site)
    out, nav = [], []
    for p in parts:
        box = "".join(f'<li>{em(t)}<strong>{E(wording(d, t["head"]))}</strong><span>{E(t["line"])}</span></li>' for t in p["takeaways"])
        body, subs = "", []
        for b in p.get("blocks") or []:
            f0 = secs[b["say"][0]]["findings"][b["say"][1]]
            if nat and b.get("native"):
                fig = _fig(site, b["native"])
            elif b.get("figs"):   # several paper figures (or panel crops) in one block, stacked
                fig = "".join(_fig(site, f["fig"], f.get("alt", ""), f.get("maxw", 0)) for f in b["figs"])
            else:
                fig = _fig(site, b["fig"], b.get("alt", ""), b.get("maxw", 0))
            caps = re.findall(r"<figcaption>(.*?)</figcaption>", fig, re.S)
            fig = re.sub(r"<figcaption>.*?</figcaption>", "", fig, flags=re.S)
            more = "".join(item(secs[sid]["findings"][i], [sid, i] != list(b["say"]) or bool(b.get("say_text")))
                           for sid, i in b.get("more") or [])
            about = "".join(f'<p class="fd-cap">{c}</p>' for c in caps)
            sid_ = _slug(b["sub"]) if b.get("sub") else ""
            alias = "".join(f'<span class="fd-alias" id="{E(a)}" aria-hidden="true"></span>' for a in ALIASES.get(sid_, ()))
            head = f'{alias}<h3 class="fd-subh" id="{E(sid_)}">{E(b["sub"])}</h3>' if b.get("sub") else ""
            if b.get("sub"):
                subs.append((sid_, b["sub"]))
            intro = f'<p class="fd-intro">{E(b["intro"])}</p>' if b.get("intro") else ""
            body += (f'<div class="fd-blk{" fd-blk--sub" if head else ""}">{head}{intro}<p class="fd-say">{E(b.get("say_text") or f0["claim"])}</p>{fig}'
                     f'<p class="fd-line">{E(b["line"])}</p>{findfold.AFTER[sid_]() if sid_ in findfold.AFTER else ""}'
                     f'<details class="fd-more"><summary>More on this</summary>{findfold.FOLDS.get(sid_, "")}<ul class="fd-list2">{more}</ul>{about}</details></div>')
        nav.append((p["id"], p["n"], p["title"], subs))
        out.append(f'<section class="fd-sec" id="{E(p["id"])}" data-fd-sec>'
                   f'<h2 class="h2 fd-h"><span class="fd-n">{E(p["n"])}</span>{E(p["title"])}</h2>'
                   f'<div class="fd-box fd-box--big"><p class="kicker">Key takeaways</p><ul>{box}</ul></div>{body}</section>')
    head = '<section class="phead fd-phead"><div class="wrap"><h1 class="display">Findings</h1></div></section>'
    body = (head + f'<div class="fd-layout">{side_nav(nav, "Parts of the findings")}'
            f'<div class="fd-main">{"".join(out)}</div></div>' + side_js())
    return "findings/", page(site, path="findings/", title="Findings", body=body)


def side_nav(nav: list, label: str) -> str:
    """The sticky side navigation (Findings, Platform; Chi 12-03): nav = [(id, kicker, title, [(sub id, sub label)])]."""
    side = "".join(f'<li><a href="#{E(i)}" data-fd-nav="{E(i)}">{f"<span class=fd-sn>{E(n)}</span>" if n else ""}{E(t)}</a>'
                   + (f'<ul>{"".join(f"<li><a href='#{E(a)}' data-fd-nav='{E(a)}'>{E(l)}</a></li>" for a, l in subs)}</ul>' if subs else "")
                   + '</li>' for i, n, t, subs in nav)
    return f'<nav class="fd-side" aria-label="{E(label)}"><ul>{side}</ul></nav>'


def side_js() -> str:
    """Lights the part (an element with data-fd-sec) and the sub-section inside it that the reader is in."""
    return ('<script>(function(){var L=[].slice.call(document.querySelectorAll("[data-fd-nav]"));if(!L.length)return;'
          'var T=L.map(function(a){return document.getElementById(a.dataset.fdNav)}).filter(Boolean);'
          'function on(){var y=innerHeight*0.3,cs=null,cur=null;T.forEach(function(t){if(t.getBoundingClientRect().top<y){if(t.hasAttribute("data-fd-sec"))cs=t.id;else cur=t}});'
          'var sub=cur&&cs&&cur.closest("[data-fd-sec]")&&cur.closest("[data-fd-sec]").id===cs?cur.id:null;'
          'L.forEach(function(a){var k=a.dataset.fdNav;a.classList.toggle("is-on",k===cs||k===sub)});'
          'var s=document.querySelector(".fd-side");if(s&&s.scrollWidth>s.clientWidth){var a=L.filter(function(x){return x.classList.contains("is-on")}).pop();if(a)s.scrollTo({left:a.offsetLeft-16})}}'
          'addEventListener("scroll",on,{passive:true});addEventListener("hashchange",function(){setTimeout(on,60)});on();'
          'addEventListener("load",function(){var t=location.hash&&document.getElementById(decodeURIComponent(location.hash.slice(1)));if(t)t.scrollIntoView();setTimeout(on,50)})})();</script>')


# Short addresses for the Findings sections without "#" (Chi 12-04: X reads "#" in a link as a hashtag). Each is a small
# page that sends the reader on to the section's anchor; it carries the Findings page's share card with the section's
# takeaway as its description. (address, label, anchor, (part id, takeaway index))
SHORT = [("overall", "Overall", "overall", ("capability", 0)),
         ("physical", "Physical", "physical", ("capability", 1)),
         ("competitive", "Competitive", "competitive", ("capability", 2)),
         ("engineering", "Engineering", "what-agents-build", ("engineering-part", 0)),
         ("self-improving", "Self-improvement", "across-matches", ("adaptive-part", 0)),
         ("co-adaptation", "Co-adaptation", "co-adaptation", ("adaptive-part", 1)),
         ("self-assessment", "Self-assessment", "update-loop", ("adaptive-part", 2)),
         ("csi", "Competitive Self-Improvement score", "csi", ("adaptive-part", 1))]
# a short address whose description is not the part's takeaway (Chi 12-04)
SHORT_DESC = {"csi": "Competitive Self-Improvement score (CSI), per own update in goal share: GPT-6.2 Astra 0.12 [0.08, 0.15], "
                     "Claude Fable 5.2 0.09 [0.07, 0.13], Gemini 4 Carbon 0.07 [0.03, 0.12]."}


def short_pages(site: Site) -> list:
    from layout import og_image  # noqa: PLC0415
    d = load()
    parts = {p["id"]: p for p in d.get("parts") or []}
    cn = ROOT / "CNAME"   # "https://<custom domain>" (empty without a CNAME), as layout.og_image
    host = f"https://{cn.read_text(encoding='utf-8').strip()}" if cn.is_file() and cn.read_text(encoding="utf-8").strip() else ""
    name = site.cfg["name"]
    out = []
    for slug, label, anchor, (pid, k) in SHORT:
        t = parts[pid]["takeaways"][k]
        desc = SHORT_DESC.get(slug) or f'{wording(d, t["head"])} {t["line"]}'
        title = f"Findings: {label} · {name}"
        to = site.url("findings/") + "#" + anchor
        img = og_image(site)
        html = (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
                f'<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{E(title)}</title>\n'
                f'<meta name="description" content="{E(desc)}">\n<meta name="robots" content="noindex">\n'
                f'<link rel="canonical" href="{E(host + site.url("findings/"))}">\n'
                f'<meta property="og:title" content="{E(title)}">\n<meta property="og:description" content="{E(desc)}">\n'
                f'<meta property="og:type" content="website">\n<meta property="og:url" content="{E(host + site.url("findings/" + slug + "/"))}">\n'
                f'<meta property="og:image" content="{E(img)}">\n<meta name="twitter:card" content="summary_large_image">\n'
                f'<meta name="twitter:title" content="{E(title)}">\n<meta name="twitter:description" content="{E(desc)}">\n'
                f'<meta name="twitter:image" content="{E(img)}">\n'
                f'<meta http-equiv="refresh" content="0; url={E(to)}">\n'
                f'<script>location.replace({json.dumps(to)})</script>\n'
                f'<style>body{{font:16px/1.5 system-ui,sans-serif;margin:40px 16px;color:#0F141A;background:#F4F6F9}}a{{color:#C8380C}}</style>\n'
                f'</head>\n<body>\n<p><a href="{E(to)}">{E(label)} · Findings · {E(name)} →</a></p>\n</body>\n</html>\n')
        out.append((f"findings/{slug}/", html))
    return out
