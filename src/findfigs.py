"""Findings page figures added 12-03 (Chi: native site figures from the paper's own data where practical, the paper's
figure image where a redraw would risk errors).

Native, from the paper's figure inputs copied unchanged into data/paper/ (paper repo arxiv/figure_scripts at origin/main
0b0698b):
  eng_v3.json  = F_engineering_v3/data.json  -> engineering_bc(): panels (b) how each part is made, (c) trains a policy
  eng_dev.json = F_eng_dev/data.json         -> eng_dev(): (a) from GPU to the match, (b) practice service,
                                               (c) rehearsed before deploy
  reach.json   = fig4_reach/reach.json       -> reach(): panel (e) of the Physical figure
Paper images (assets/img/paper/*.svg, pdftocairo from arxiv/fig/*.pdf at 0b0698b), shown on a light card:
  F2g_wide (Overall; Chi asked for the paper's own overall figure), F_dynamic_levels, F_process, F_case.
"""
from __future__ import annotations

import json

from layout import ROOT, E, Site

FULL = {"Fable 5.2": "Claude Fable 5.2", "Astra": "GPT-6 Astra", "Opus 5.5": "Claude Opus 5.5", "Gemini": "Gemini 4 Argon",
        "Kimi": "Kimi 3.1 Pro", "DeepSeek": "DeepSeek V4.1 Flash", "GLM": "GLM 5.3 Flash"}
REACH_KEY = [("fable", "Claude Fable 5.2"), ("astra-sub", "GPT-6 Astra"), ("opus", "Claude Opus 5.5"), ("gemini", "Gemini 4 Argon"),
             ("kimi", "Kimi 3.1 Pro"), ("deepseek-flash-sh", "DeepSeek V4.1 Flash"), ("glm-flash-sh", "GLM 5.3 Flash")]


def _load(name: str) -> dict:
    f = ROOT / "data" / "paper" / name
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def paper_dark(site: Site) -> bool:
    """site.json findings_paper_dark (EO_FINDINGS_PAPER_DARK): in the dark theme show the recoloured copy of a paper
    figure (*_dark.svg: greys inverted, data colours kept; tools: /data/eo/herofix1203/tools/svg_dark.py) without the
    light card; the light theme always shows the original."""
    import os  # noqa: PLC0415
    v = os.environ.get("EO_FINDINGS_PAPER_DARK", str(site.cfg.get("findings_paper_dark", "0")))   # off: Chi 12-03, the original reads best
    return v.strip().lower() in ("1", "true", "on", "yes")


def svg_size(name: str) -> str:
    """width / height attributes from the SVG's own size, so the page reserves the figure's space before it loads (an
    anchor link then lands where it should)."""
    import re  # noqa: PLC0415
    f = ROOT / "assets" / "img" / "paper" / f"{name}.svg"
    m = re.search(r'<svg [^>]*width="([\d.]+)" height="([\d.]+)"', f.read_text(encoding="utf-8")[:2000]) if f.is_file() else None
    return f' width="{round(float(m.group(1)) * 4)}" height="{round(float(m.group(2)) * 4)}"' if m else ""


def paper_img(site: Site, name: str, alt: str, wide: bool = True, maxw: int = 0) -> str:
    """One of the paper's figures as published (vector), on a light card so it reads in both themes; with a dark copy
    (assets/img/paper/<name>_dark.svg) and findings_paper_dark on, the dark theme shows that copy without the card."""
    st = f' style="max-width:{maxw}px"' if maxw else ""
    lt = f'<img class="pi-lt" src="{site.vasset("img/paper/" + name + ".svg")}" alt="{E(alt)}" loading="lazy"{svg_size(name)}{st}>'
    if paper_dark(site) and (ROOT / "assets" / "img" / "paper" / f"{name}_dark.svg").is_file():
        dk = f'<img class="pi-dk" src="{site.vasset("img/paper/" + name + "_dark.svg")}" alt="{E(alt)}" loading="lazy"{st}>'
        return f'<figure class="pimg pimg--dk{" pimg--wide" if wide else ""}"><div class="pimg-card">{dk}{lt}</div></figure>'
    return f'<figure class="pimg{" pimg--wide" if wide else ""}"><div class="pimg-card">{lt}</div></figure>'


def _seg(parts: list, total: float) -> str:
    """A stacked bar: parts = (class, value, label shown inside or "")."""
    out = []
    for cls, v, lab in parts:
        if v <= 0:
            continue
        w = v / total * 100
        out.append(f'<i class="nb-s {cls}" style="width:{w:.3f}%"><b>{E(lab) if w >= 5 else ""}</b></i>')
    return f'<span class="nb-bar">{"".join(out)}</span>'


def _key(items: list) -> str:
    return '<p class="nb-key">' + "".join(f'<span><i class="nb-s {c}"></i>{E(t)}</span>' for c, t in items) + "</p>"


def engineering_bc(site: Site) -> str:
    d = _load("eng_v3.json")
    if not d:
        return ""
    n = d["parts_n"]
    order = [("learned", "nb-learn"), ("mix", "nb-mix"), ("searched", "nb-search"), ("written", "nb-write"),
             ("still", "nb-still"), ("na", "nb-na")]
    rows = "".join(f'<div class="nb-row"><span class="nb-n">{E(p["name"])}</span>'
                   + _seg([(c, p["counts"].get(k, 0), str(p["counts"].get(k, 0))) for k, c in order], n) + '</div>'
                   for p in d["parts"])
    b = (f'<div class="nb-p"><h4>b · How each part is made</h4><p class="nb-sub">{n} seat-matches read in full (one per agent and sport)</p>'
         f'{rows}' + _key([("nb-learn", "learned policy"), ("nb-mix", "learned + written"), ("nb-search", "search"),
                           ("nb-write", "written by hand"), ("nb-still", "kept still"), ("nb-na", "not needed")]) + '</div>')
    grp = {"walk": "nb-learn", "net": "nb-still", "other": "nb-search"}
    srows = "".join(f'<div class="nb-row nb-row--s"><span class="nb-n">{E(s["name"].replace("x", "×") if s["name"].startswith("3x3") else s["name"])}</span>'
                    f'<span class="nb-bar nb-bar--t"><i class="nb-s {grp[s["group"]]}" style="width:{s["train"] / s["n"] * 100:.2f}%"></i></span>'
                    f'<span class="nb-v">{round(s["train"] / s["n"] * 100)}%<small>{s["train"]} of {s["n"]}</small></span></div>'
                    for s in d["sports"])
    c = (f'<div class="nb-p"><h4>c · Trains a policy</h4><p class="nb-sub">% of GPU seat-matches, by sport</p>{srows}'
         + _key([("nb-learn", "walking and running"), ("nb-still", "racket and net"), ("nb-search", "other")]) + '</div>')
    return b + c


def eng_dev(site: Site) -> str:
    d = _load("eng_dev.json")
    if not d:
        return ""
    top = d["funnel"][0][1]
    fun = "".join(f'<div class="nb-fun"><span class="nb-n">{E(t)}</span><span class="nb-bar nb-bar--t"><i class="nb-s {c}" '
                  f'style="width:{v / top * 100:.2f}%"><b>{v}</b></i></span></div>'
                  for (t, v), c in zip(d["funnel"], ("nb-still", "nb-search", "nb-learn")))
    r = d["read"]
    read = (f'<div class="nb-fun"><span class="nb-n">{r["fielded"]} fielded policies in the {r["n"]} we read</span>'
            + _seg([("nb-learn", r["works"], str(r["works"])), ("nb-mix", r["part"], str(r["part"])),
                    ("nb-write", r["fails"], str(r["fails"])), ("nb-still", r["other"], str(r["other"]))], r["fielded"]) + '</div>')
    a = (f'<div class="nb-p"><h4>a · From GPU to the match</h4><p class="nb-sub">Episodic seat-matches</p>{fun}{read}'
         + _key([("nb-learn", "does its job"), ("nb-mix", "in part"), ("nb-write", "fails"), ("nb-still", "not exercised")]) + '</div>')
    prow = "".join(f'<div class="nb-row nb-row--m"><span class="nb-n">{E(FULL.get(x["name"], x["name"]))}</span>'
                   + _seg([("nb-learn", x["pp"], ""), ("nb-mix", x["self_or_none"], ""), ("nb-still", x["none"], "")], x["n"])
                   + f'<span class="nb-v"><small>n = {x["n"]}</small></span></div>' for x in d["rows"])
    b = (f'<div class="nb-p"><h4>b · Practice service</h4><p class="nb-sub">% of seat-matches, by what they practise against</p>{prow}'
         + _key([("nb-learn", "practice player"), ("nb-mix", "self or none only"), ("nb-still", "no practice")]) + '</div>')
    crow = []
    for x in d["rows"]:
        i, p = x["init_ex"] / x["init"] * 100, x["play_ex"] / x["play"] * 100
        lo, hi = min(i, p), max(i, p)
        crow.append(f'<div class="nb-row nb-row--m"><span class="nb-n">{E(FULL.get(x["name"], x["name"]))}</span>'
                    f'<span class="nb-db"><i class="nb-dl" style="left:{lo:.2f}%;width:{hi - lo:.2f}%"></i>'
                    f'<i class="nb-do nb-do--play" style="left:{p:.2f}%" title="versions during play {x["play_ex"]} of {x["play"]}"></i>'
                    f'<i class="nb-do nb-do--init" style="left:{i:.2f}%" title="Initial version {x["init_ex"]} of {x["init"]}"></i></span>'
                    f'<span class="nb-v">{round(i)}%<small>{round(p)}% in play</small></span></div>')
    c = (f'<div class="nb-p"><h4>c · Rehearsed before deploy</h4><p class="nb-sub">% of fielded versions, 0 to 100</p>{"".join(crow)}'
         + '<p class="nb-key"><span><i class="nb-do nb-do--init nb-do--k"></i>Initial version</span>'
           '<span><i class="nb-do nb-do--play nb-do--k"></i>versions during play</span></p></div>')
    return f'<figure class="nbfig nbfig--3">{a}{b}{c}</figure>'


def reach(site: Site) -> str:
    d = (_load("reach.json").get("badminton_g1") or {}).get("players") or {}
    if not d:
        return ""
    marks = []
    for k, name in REACH_KEY:
        x = d.get(k) or {}
        if x.get("pct") is None:
            continue
        marks.append(f'<i class="rc-m" style="left:{x["pct"]:.2f}%" title="{E(name)}: {x["k"]} of {x["n"]}"></i>')
    pp = d.get("practice_player") or {}
    agents = [d[k]["pct"] for k, _ in REACH_KEY if (d.get(k) or {}).get("pct") is not None]
    kimi = (d.get("kimi") or {}).get("pct")
    others = [v for k, v in ((k, (d.get(k) or {}).get("pct")) for k, _ in REACH_KEY) if v is not None and k != "kimi"]
    return (f'<div class="rc"><h4>e · Reach, badminton</h4><p class="nb-sub">of the shuttles out of the robot&rsquo;s standing reach, '
            f'the share it moves to</p><div class="rc-ax">{"".join(marks)}'
            f'<i class="rc-m rc-m--pp" style="left:{pp.get("pct", 0):.2f}%" title="our practice player: {pp.get("k")} of {pp.get("n")}"></i>'
            f'<span class="rc-l" style="left:0">five agents {min(others):.0f}–{max(others):.0f}%</span>'
            f'<span class="rc-l rc-l--k" style="left:{kimi:.2f}%">Kimi 3.1 Pro {kimi:.0f}%</span>'
            f'<span class="rc-l rc-l--pp" style="left:{pp.get("pct", 0):.2f}%">our practice player {pp.get("pct", 0):.0f}% ★</span></div>'
            '<div class="rc-t"><span>0</span><span>50</span><span>100%</span></div></div>')


# ---------------------------------------------------------------- Overall, native (Chi 12-03: native over the paper image)
SITE_ID = {"sprint_g1": "sprint", "hurdles_g1": "hurdles", "javelin_g1": "javelin", "stuntcar": "stuntcar",
           "badminton_g1": "badminton", "tennis_g1": "tennis", "tabletennis_g1": "tabletennis", "curling_g1": "curling",
           "billiards_g1": "billiards", "soccer_hsl": "soccer_hsl", "soccer_hsl_team": "soccer_hsl_team",
           "soccer_ssl": "soccer_ssl", "beachvolleyball_g1": "beachvolleyball", "basketball_g1": "basketball",
           "amfootball": "amfootball", "baseball_g1": "baseball", "drone": "drone", "racing_full": "racing"}


def overall_native(site: Site) -> str:
    """The paper's overall figure (fig/F2g_wide.pdf) drawn from its own table (data/paper/overall_F2g.json): (a) medals
    on the 16 medal boards per format, one column per sport in the paper's order and groups (exhibitions, which award
    no medal, left out), (b) Bradley-Terry strength: official fit (dot, 95 % bar) and match-replay fit (tick, 95 % line),
    with both numbers. Numbers are formatted as the paper prints them (format .0f)."""
    from layout import icon  # noqa: PLC0415
    import paperfigs  # noqa: PLC0415
    d = paperfigs._load("overall_F2g.json")
    if not d:
        return ""
    fmt = {a["id"]: a["format"] for a in d["assign"]}
    cols = [s for s in d["ordered"] if not d["medal_rows"].get(f"{s}|episodic", {}).get("exhibition")]
    groups = []
    for s in cols:
        if not groups or groups[-1][0] != fmt[s]:
            groups.append([fmt[s], []])
        groups[-1][1].append(s)
    LO, HI, W = 300.0, 1850.0, 260
    sx = lambda v: (v - LO) / (HI - LO) * W  # noqa: E731
    ticks = [400, 1000, 1600]
    sp = site.sport_by_id

    def head_cells():
        g = "".join(f'<span class="ov-g" style="grid-column:span {len(ss)}">{E(f)}</span>' for f, ss in groups)
        ic = "".join(f'<span class="ov-ic" title="{E(sp[SITE_ID[s]]["name"]) if SITE_ID.get(s) in sp else s}">'
                     f'{icon(SITE_ID.get(s, s), "ov-sic")}{"<sup>†</sup>" if s == "billiards_g1" else ""}</span>' for s in cols)
        return g, ic
    gh, ih = head_cells()
    blocks = []
    for mode, title in (("episodic", "Episodic"), ("continual", "Continual")):
        st = d["strength_elo"][mode]
        off, rep = st["official"]["models"], st["replay"]["cell"]["models"]
        med = paperfigs.medal_counts(mode)
        ents = sorted(off, key=lambda e: (-med.get(e, [0, 0, 0])[0], -med.get(e, [0, 0, 0])[1], -med.get(e, [0, 0, 0])[2], -off[e]["elo"]))
        rows = []
        for i, e in enumerate(ents):
            cells = []
            for s in cols:
                pod = (d["medal_rows"].get(f"{s}|{mode}") or {})
                pod = pod.get("podium_corrected") or pod.get("podium") or {}
                place = next((int(p) for p, who in pod.items() if who == e), 0)
                cells.append(f'<i class="ov-d ov-d--{place}"></i>' if place else '<i class="ov-d ov-d--0"></i>')
            g, s_, b = med.get(e, [0, 0, 0])
            o, r = off[e], rep[e]
            a_, b_ = sx(r["elo_ci"][0]), sx(r["elo_ci"][1])
            grid = "".join(f'<line x1="{sx(t):.1f}" x2="{sx(t):.1f}" y1="0" y2="30" class="of-g{" of-g--ref" if t == 1000 else ""}"/>' for t in ticks)
            bar = (f'<svg class="of-bar of-bar--both" viewBox="0 0 {W} 30" preserveAspectRatio="none" aria-hidden="true">{grid}'
                   f'<rect x="{sx(o["elo_ci"][0]):.1f}" y="5" width="{sx(o["elo_ci"][1]) - sx(o["elo_ci"][0]):.1f}" height="9" rx="4.5" class="of-ci"/>'
                   f'<line x1="{a_:.1f}" x2="{b_:.1f}" y1="23" y2="23" class="of-rci"/>'
                   f'<line x1="{a_:.1f}" x2="{a_:.1f}" y1="20" y2="26" class="of-rci"/><line x1="{b_:.1f}" x2="{b_:.1f}" y1="20" y2="26" class="of-rci"/>'
                   f'<line x1="{sx(r["elo"]):.1f}" x2="{sx(r["elo"]):.1f}" y1="17.5" y2="28.5" class="of-rep"/>'
                   f'<line x1="{sx(o["elo"]):.1f}" x2="{sx(o["elo"]):.1f}" y1="9.5" y2="9.5" class="of-dot"/></svg>')
            rows.append(f'<div class="ov-r"><span class="ov-rk">{i + 1}</span><span class="ov-nm">{E(paperfigs.NAMES.get(e, e))}</span>'
                        f'<span class="ov-cells" style="--n:{len(cols)}">{"".join(cells)}</span>'
                        f'<span class="ov-c{" is-0" if not g else ""}">{g}</span><span class="ov-c{" is-0" if not s_ else ""}">{s_}</span>'
                        f'<span class="ov-c{" is-0" if not b else ""}">{b}</span>'
                        f'<span class="ov-st">{bar}</span><span class="ov-e">{o["elo"]:.0f}</span><span class="ov-e ov-e--r">{r["elo"]:.0f}</span></div>')
        blocks.append(f'<div class="ov-blk"><p class="ov-t">{title}</p>{"".join(rows)}</div>')
    axis = "".join(f'<span style="left:{sx(t) / W * 100:.2f}%">{t}</span>' for t in ticks)
    head = (f'<div class="ov-r ov-h"><span></span><span class="ov-nm"><b>a</b> Medals</span>'
            f'<span class="ov-cells ov-cells--h" style="--n:{len(cols)}">{gh}{ih}</span>'
            f'<span class="ov-c"><i class="ov-d ov-d--1"></i></span><span class="ov-c"><i class="ov-d ov-d--2"></i></span><span class="ov-c"><i class="ov-d ov-d--3"></i></span>'
            f'<span class="ov-st"><b>b</b> Strength: Elo<span class="of-ax">{axis}</span></span><span class="ov-e">official</span><span class="ov-e ov-e--r">replay</span></div>')
    key = ('<p class="ov-key"><span><i class="ov-d ov-d--1"></i>gold</span><span><i class="ov-d ov-d--2"></i>silver</span>'
           '<span><i class="ov-d ov-d--3"></i>bronze</span><span><i class="of-key-dot"></i>official matches</span>'
           '<span><i class="of-key-ci"></i>95 % interval</span><span><i class="of-key-tick"></i>match replays</span>'
           '<span><i class="of-key-rci"></i>replay 95 % interval</span><span>† Billiards podium after a tie-break correction</span></p>')
    return f'<figure class="ovfig"><div class="ov-scroll"><div class="ov-in">{head}{"".join(blocks)}</div></div>{key}</figure>'


def overall_switch(site: Site) -> str:
    """Native overall figure, with the paper's figure one click away (Chi compares; 12-03)."""
    nat = overall_native(site)
    pap = paper_img(site, "F2g_wide", "The paper's overall figure: medals per sport and strength in both formats.")
    return ('<div class="fd-alt" data-alt><p class="fd-alt-b" role="tablist"><button type="button" role="tab" aria-selected="true" data-alt-k="n">Site figure</button>'
            '<button type="button" role="tab" aria-selected="false" data-alt-k="p">Paper figure</button></p>'
            f'<div data-alt-p="n">{nat}</div><div data-alt-p="p" hidden>{pap}</div></div>'
            '<script>document.querySelectorAll("[data-alt]").forEach(function(r){r.querySelectorAll("[data-alt-k]").forEach(function(b){'
            'b.addEventListener("click",function(){var k=b.dataset.altK;r.querySelectorAll("[data-alt-k]").forEach(function(x){x.setAttribute("aria-selected",x===b)});'
            'r.querySelectorAll("[data-alt-p]").forEach(function(p){p.hidden=p.dataset.altP!==k;if(!p.hidden)p.querySelectorAll("img[loading=lazy]").forEach(function(i){i.loading="eager"})})})})});</script>')
