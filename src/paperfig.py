"""The paper's Figure 2 (Framework) and Figure 3 (One match) on the site (PAPERFIGS 11-26, stills for Chi; off by default).

site.json paper_fig2 / paper_fig3 = "" (off) | "<treatment>-<placement>"; EO_PAPER_FIG2 / EO_PAPER_FIG3 override them for
preview builds.
  treatment t1 = the paper figure as published (vector SVG exported from the paper PDF) on a light card;
            t2 = redrawn in the site's dark style and fonts, same content and wording (Figure 3 keeps its match frames).
  Figure 2 placement p1 = a compact block inside #architecture under the existing diagram; p2 = its own section between
            #architecture and #measure.
  Figure 3 placement p1 = inside #lifecycle above the existing timeline; p2 = a "How it works" page, linked from #lifecycle.
Sources: the paper's fig/F_framework.pdf and fig/F2_match.pdf (pdftocairo -svg) and figure_scripts/fig2/fig2.html
(Figure 3's own HTML/SVG source, recoloured here by CSS for t2); captions = the paper's, unchanged.
"""
from __future__ import annotations

import os
import re

from layout import ROOT, E, Site

CAP2 = ("Framework", "Players and sports plug into a sport-independent core, so a new player or a new sport leaves the "
        "rest unchanged.")
CAP3_TAIL = ("Play alternates with review windows, and every fielded version is saved for Checkpoint Evaluation (bottom "
             "left). The Continual format keeps the workspace across matches, and the Episodic format resets it (bottom right).")
# the site's words (Chi 11-26): the paper's development world = Practice Arena, official world = Competition Arena
CAP3_HEAD = {"seat": "Each agent develops its system in its own seat, with a private practice arena and a practice player "
                     "(top left). All systems act in one shared competition arena (top). ",
             "agent": "Each agent develops its system in a private practice arena with a practice player (top left). All "
                      "systems act in one shared competition arena (top). "}
CAP3 = ("One match", CAP3_HEAD["seat"] + CAP3_TAIL)
FRAMES_NOTE = "Frames: a showcase render of Humanoid Soccer · Team; scores illustrative."


def seat_labels(site: Site) -> str:
    """Container labels of the two pictures (site.json seat_labels, EO_SEAT_LABELS): "" = each as it is (System A / B in
    the architecture diagram, Seat of agent A / B in the One match figure); "agent" = Agent A / B on both; "seat" = Seat of
    agent A / B on both."""
    v = os.environ.get("EO_SEAT_LABELS", site.cfg.get("seat_labels") or "").strip().lower()
    return v if v in ("agent", "seat") else ""


def cap3(site: Site) -> tuple:
    return ("One match", CAP3_HEAD["agent" if seat_labels(site) == "agent" else "seat"] + CAP3_TAIL)


def choice(site: Site, n: int) -> tuple[str, str]:
    v = os.environ.get(f"EO_PAPER_FIG{n}", site.cfg.get(f"paper_fig{n}") or "").strip().lower()
    m = re.fullmatch(r"(t[12])-(p[12abc])", v)
    return (m.group(1), m.group(2)) if m else ("", "")


def caption(site: Site, cap: tuple, note: str = "") -> str:
    return (f'<figcaption class="pf-cap"><b>{E(cap[0])}.</b> {E(cap[1])}'
            f'{f" <span class=pf-note>{E(note)}</span>" if note else ""}</figcaption>')


# ---------------------------------------------------------------- Figure 2: framework
def fig2_dark(site: Site) -> str:
    """Figure 2 redrawn: Players (left) and Sports (right) meet only in the Core; the Core writes the match record,
    which the Judge checks before the result counts. Same labels as the paper."""
    W, H = 900, 330
    blue, amber = "var(--pf-blue)", "var(--pf-amber)"

    def box(x, y, w, h, label, col, dashed=False, ic=""):
        dash = ' stroke-dasharray="7 5"' if dashed else ""
        icon = (f'<use href="#i-{ic}" x="{x + 16}" y="{y + (h - 28) / 2}" width="28" height="28" class="pf2-ic"/>' if ic else "")
        tx = x + (w / 2 + (16 if ic else 0))
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="pf2-box" style="stroke:{col}"{dash}/>{icon}'
                f'<text x="{tx}" y="{y + h / 2 + 6}" text-anchor="middle" class="pf2-bt{" pf2-new" if dashed else ""}"'
                f'{f" style=fill:{col}" if dashed else ""}>{E(label)}</text>')
    px, sx, bw, bh, ys = 20, W - 20 - 190, 190, 52, (52, 116, 180)
    players = "".join(box(px, y, bw, bh, t, blue, d) for y, (t, d) in zip(ys, (("Fable 5.2", 0), ("GPT-6 Astra", 0), ("+ new player", 1))))
    sports = "".join(box(sx, y, bw, bh, t, amber, d, ic) for y, (t, d, ic) in
                     zip(ys, (("Badminton", 0, "badminton"), ("Soccer", 0, "soccer_hsl"), ("+ new sport", 1, ""))))
    cx, cw, cy, ch = 330, 240, 46, 192
    fanl = f'<path d="M{px + bw} {ys[0]} L{cx} {cy + 12} L{cx} {cy + ch - 12} L{px + bw} {ys[2] + bh} Z" class="pf2-fan" style="fill:{blue}"/>'
    fanr = f'<path d="M{sx} {ys[0]} L{cx + cw} {cy + 12} L{cx + cw} {cy + ch - 12} L{sx} {ys[2] + bh} Z" class="pf2-fan" style="fill:{amber}"/>'
    core = (f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" rx="14" class="pf2-core"/>'
            f'<text x="{cx + cw / 2}" y="{cy + 66}" text-anchor="middle" class="pf2-ct">Core</text>'
            f'<text x="{cx + cw / 2}" y="{cy + 112}" text-anchor="middle" class="pf2-cs">hosts every match</text>'
            f'<text x="{cx + cw / 2}" y="{cy + 148}" text-anchor="middle" class="pf2-cs2">timing · rules</text>')
    labs = (f'<text x="{px}" y="30" class="pf2-h" style="fill:{blue}">Players</text>'
            f'<text x="{sx + bw}" y="30" text-anchor="end" class="pf2-h" style="fill:{amber}">Sports</text>'
            f'<text x="{(px + bw + cx) / 2}" y="140" text-anchor="middle" class="pf2-l" style="fill:{blue}">seat</text>'
            f'<text x="{(px + bw + cx) / 2}" y="162" text-anchor="middle" class="pf2-l" style="fill:{blue}">protocol</text>'
            f'<text x="{(sx + cx + cw) / 2}" y="140" text-anchor="middle" class="pf2-l" style="fill:{amber}">plugin</text>'
            f'<text x="{(sx + cx + cw) / 2}" y="162" text-anchor="middle" class="pf2-l" style="fill:{amber}">interface</text>')
    yb = 290
    # every label keeps >= 8 units from any stroke or glyph (Chi 12-03): the arrow from the Core stops above
    # "match record", the arrow to the Judge starts after it, and the tick sits clear of "result"
    bottom = (f'<path d="M{cx + 30} {cy + ch} V{yb - 30}" class="pf2-ar pf2-ar--b" marker-end="url(#pf2-hb)"/>'
              f'<text x="{cx + 30}" y="{yb + 7}" text-anchor="middle" class="pf2-l" style="fill:{blue}">match record</text>'
              f'<path d="M{cx + 108} {yb} H{cx + 152}" class="pf2-ar" marker-end="url(#pf2-hk)"/>'
              f'<rect x="{cx + 160}" y="{yb - 22}" width="104" height="44" rx="9" class="pf2-judge"/>'
              f'<text x="{cx + 212}" y="{yb + 7}" text-anchor="middle" class="pf2-j">Judge</text>'
              f'<path d="M{cx + 272} {yb} H{cx + 312}" class="pf2-ar" marker-end="url(#pf2-hk)"/>'
              f'<text x="{cx + 330}" y="{yb + 7}" class="pf2-j">result</text>'
              f'<path d="M{cx + 416} {yb - 2} l7 8 l15 -17" class="pf2-tick"/>')
    defs = ('<defs><marker id="pf2-hk" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path d="M1.5 1 L8.6 5 L1.5 9" fill="none" stroke="var(--fg-2)" stroke-width="1.6" stroke-linecap="round"/></marker>'
            '<marker id="pf2-hb" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path d="M1.5 1 L8.6 5 L1.5 9" fill="none" stroke="var(--pf-blue)" stroke-width="1.6" stroke-linecap="round"/></marker></defs>')
    return (f'<svg class="pf2-svg" viewBox="0 0 {W} {H}" role="img" aria-label="{E(CAP2[0] + ". " + CAP2[1])}">'
            f'{defs}{fanl}{fanr}{players}{sports}{core}{labs}{bottom}</svg>')


def fig2(site: Site, t: str, cap: bool = True) -> str:
    if t == "t1":
        body = (f'<div class="pf-card pf-card--fw"><img src="{site.asset("img/paper/fig-framework.svg")}" width="234" height="81" '
                f'alt="{E(CAP2[0] + ". " + CAP2[1])}" loading="lazy"></div>')
    else:
        body = f'<div class="pf-dark pf-dark--fw">{fig2_dark(site)}</div>'
    return f'<figure class="pf pf2 pf--{t}">{body}{caption(site, CAP2) if cap else ""}</figure>'


# ---------------------------------------------------------------- Figure 3: one match
def fig3_markup(site: Site) -> str:
    """Figure 3's own source (the paper's figure_scripts/fig2/fig2.html, copied to data/paper/fig3.html): its markup,
    frame paths pointed at assets/img/paper/fig3/, marker and clip ids prefixed so they cannot clash with the page."""
    src = (ROOT / "data" / "paper" / "fig3.html").read_text(encoding="utf-8")
    body = src[src.index("<body>") + 6: src.index("</body>")]
    body = body.replace('href="assets/sc_', f'href="{site.url("assets/img/paper/fig3/sc_")}')
    # the figure's own class names clash with site classes (.panel is a leaderboard tab panel): prefix them
    body = body.replace('class="fig"', 'class="pf3-fig"').replace('class="panel"', 'class="pf3-panel"').replace('class="bot"', 'class="pf3-bot"')
    for i in re.findall(r'id="([A-Za-z0-9]+)"', body):
        body = re.sub(rf'(id="|url\(#|href="#){i}(["\)])', rf"\g<1>pf3-{i}\2", body)
    # the site's words: Practice Arena / Competition Arena (label box fitted to the shorter word)
    body = body.replace('<rect x="13.5" y="22.5" width="72" height="11" rx="2.5" fill="#fff"/><text x="49.5" y="30.3" font-size="7" '
                        'font-weight="700" text-anchor="middle">Development world</text>',
                        '<rect x="13.5" y="22.5" width="62" height="11" rx="2.5" fill="#fff"/><text x="44.5" y="30.3" font-size="7" '
                        'font-weight="700" text-anchor="middle">Practice Arena</text>')
    body = body.replace(">Official world</text>", ">Competition Arena</text>")
    if seat_labels(site) == "agent":
        body = body.replace(">Seat of agent A</text>", ">Agent A</text>")
        body = re.sub(r'<use href="#pf3-chipB" x="450.5" y="22.17[0-9]*" width="8" height="8"/><text x="461.0" y="28.775"([^>]*)>Seat of</text>'
                      r'<text x="467.5" y="38.275"([^>]*)>agent B</text>',
                      r'<use href="#pf3-chipB" x="449.5" y="27.8" width="8" height="8"/><text x="471" y="34.4"\2>Agent B</text>', body)
    assert "Development world" not in body and "Official world" not in body
    return body


PARTS = {"top": ("<!-- top: two worlds -->", '<div class="pf3-bot">', 660),
         "match": ("<!-- one match, four frames", "<!-- across matches -->", 456),
         "across": ("<!-- across matches -->", None, 197)}


def fig3_part(site: Site, part: str) -> str:
    """One panel of Figure 3 on its own (top = seats and arenas, match = the One match strip, across = Across matches),
    recoloured like the whole figure; ids prefixed per part so several parts can share a page. Scales to its box."""
    body = fig3_markup(site)
    defs = body[: body.index('<div class="pf3-fig">')]
    a, b, w = PARTS[part]
    start = body.index(a)
    end = body.index(b, start) if b else body.rindex("</div>", 0, body.rindex("</div>"))
    panel = body[start:end].strip()
    html = defs + f'<div class="pf3-fig pf3-fig--{part}">{panel}</div>'
    html = html.replace("pf3-", f"pf3{part[0]}-").replace(f"pf3{part[0]}-fig", "pf3-fig").replace(f"pf3{part[0]}-panel", "pf3-panel")
    return (f'<div class="pf-dark pf-dark--m pf-part pf-part--{part}" data-pfw="{w}" title="{E(FRAMES_NOTE)}">{html}</div>'
            '<script>(()=>{const f=()=>document.querySelectorAll("[data-pfw]").forEach(b=>{const g=b.querySelector(".pf3-fig");'
            'if(g)g.style.zoom=b.clientWidth/+b.dataset.pfw});f();addEventListener("resize",f)})();</script>')


def fig3(site: Site, t: str, cap: tuple | None = None) -> str:
    if t == "t1":
        body = (f'<div class="pf-scroll"><div class="pf-card pf-card--m"><img src="{site.asset("img/paper/fig-match.svg")}" '
                f'width="495" height="168" alt="{E(CAP3[0] + ". " + CAP3[1])}" loading="lazy"></div></div>')
    else:
        # the frames' note (showcase render, illustrative scores) is the figure's tooltip, so the caption stays short
        body = (f'<div class="pf-scroll"><div class="pf-dark pf-dark--m" data-pf3 title="{E(FRAMES_NOTE)}">{fig3_markup(site)}</div>'
                f'{cadence(site)}</div>'
                '<script>(()=>{const f=()=>document.querySelectorAll("[data-pf3]").forEach(b=>{const g=b.querySelector(".pf3-fig");'
                'const z=b.clientWidth/660;if(g)g.style.zoom=z;const s=b.closest(".pf-scroll");if(s)s.style.setProperty("--pfz",z)});'
                'f();addEventListener("resize",f)})();</script>')
    return (f'<figure class="pf pf3 pf--{t}">{body}<p class="pf-swipe" aria-hidden="true">Swipe to see the whole figure →</p>'
            f'{caption(site, cap or cap3(site))}</figure>')


def cadence_choice(site: Site) -> str:
    """How the per-sport review rhythm joins the One match figure (site.json cadence, EO_CADENCE): "rows" = the older
    text rows under the figure (match_timeline); "a" = a fourth panel in the figure's card style; "b" = a strip under
    the figure's One match panel on the same horizontal axis ("the same match in two sports")."""
    if os.environ.get("EO_LIFECYCLE", site.cfg.get("lifecycle") or "") in ("steps", "full"):
        return "rows"  # the lifecycle variants draw their own "When does play pause?"
    lay = os.environ.get("EO_HOME_LAYOUT", site.cfg.get("home_layout") or "").strip().upper() in ("R", "E")
    v = os.environ.get("EO_CADENCE", site.cfg.get("cadence") or ("a" if lay else "rows")).strip().lower()
    return v if v in ("a", "b") else "rows"


# dark colours of the figure's own chips (see the .pf-dark--m overrides in site.css)
C_PANEL, C_TXT, C_TXT2, C_CHIP, C_LINE, C_REV, C_DASH = "#14171B", "#ECEAE4", "#A3A9B1", "#22262C", "#E8E6E0", "#3A3F46", "#8F969F"
CAD_SPORTS = [  # name, rhythm after preparation (kind, weight, label under a review chip), rule
    ("Table tennis", [("play", 3, "")] + [x for i in range(8) for x in (("rev", 2, "point" if i == 0 else ""), ("play", 3, ""))],
     ["a review after every point, up to 300 s"]),
    ("Humanoid soccer", [("play", 14, ""), ("rev", 2.2, "goal"), ("play", 9, ""), ("rev", 5, "half time"), ("play", 11, ""),
                         ("rev", 2.2, "goal"), ("play", 8, "")],
     ["a review after every goal, up to 120 s;", "at half time, up to 600 s"]),
]


def _prep_chip(x: float, y: float, h: float = 9.8) -> str:
    """The figure's preparation chip (dashed, hourglass), same size as in its One match panel."""
    return (f'<rect x="{x + .35}" y="{y + .35}" width="63.3" height="{h}" rx="2.5" fill="{C_CHIP}" stroke="{C_DASH}" stroke-width=".7" '
            f'stroke-dasharray="2 1.5"/><use href="#pf3-iStop" x="{x + 9.2}" y="{y + (h - 6.5) / 2 + .35}" width="6.5" height="6.5" '
            f'style="color:{C_TXT2}"/><text x="{x + 17.8}" y="{y + h / 2 + 2.6}" font-size="6.5" font-weight="700" fill="{C_TXT2}">preparation</text>')


def _rhythm(seq: list, x0: float, x1: float, y: float, h: float, gap: float = 1.6) -> str:
    """Play chips (outlined, play icon) and review chips (grey, pause icon) as in the figure's One match strip."""
    tot = sum(w for _, w, _ in seq)
    room = x1 - x0 - gap * (len(seq) - 1)
    out, x, first = [], x0, {"play": True, "rev": True}
    for k, w, lab in seq:
        cw = room * w / tot
        if k == "play":
            out.append(f'<rect x="{x:.2f}" y="{y}" width="{cw:.2f}" height="{h}" rx="2" fill="{C_CHIP}" stroke="{C_LINE}" stroke-width=".6"/>')
            if cw >= 9:
                out.append(f'<use href="#pf3-iPlay" x="{x + cw / 2 - 2.6:.2f}" y="{y + h / 2 - 2.6}" width="5.2" height="5.2" style="color:{C_TXT}"/>')
        else:
            out.append(f'<rect x="{x:.2f}" y="{y}" width="{cw:.2f}" height="{h}" rx="2" fill="{C_REV}"/>')
            if cw >= 6.5:
                out.append(f'<use href="#pf3-iPause" x="{x + cw / 2 - 2.6:.2f}" y="{y + h / 2 - 2.6}" width="5.2" height="5.2" style="color:{C_TXT}"/>')
            if lab:
                out.append(f'<text x="{x + cw / 2:.2f}" y="{y + h + 6.6}" font-size="5.6" fill="{C_TXT2}" text-anchor="middle">{E(lab)}</text>')
        x += cw + gap
    out.append(f'<text x="{x1 + 6.5:.2f}" y="{y + h / 2 + 2.8}" font-size="8" font-weight="700" fill="{C_TXT2}" text-anchor="middle">…</text>')
    return "".join(out)


CAD_LEAD = ("Play runs in real time. In each review window the world pauses: the agent watches its opponent and the field,",
            "reflects on its own programs, and decides what to change before play resumes.")
CAD_ARIA = ("How often play stops for review depends on the sport. Table tennis: a review after every point, up to 300 s. "
            "Humanoid soccer: a review after every goal, up to 120 s; at half time, up to 600 s. " + " ".join(CAD_LEAD))


def cadence(site: Site) -> str:
    """The per-sport review rhythm drawn as part of the One match figure (cadence a / b); "" for the older rows."""
    c = cadence_choice(site)
    if c == "a":  # a fourth panel across the whole figure width
        H = 75
        rows = []
        for i, (name, seq, rule) in enumerate(CAD_SPORTS):
            y = 35.5 + i * 21
            rows.append(f'<text x="7" y="{y + 7}" font-size="7" font-weight="700" fill="{C_TXT}">{E(name)}</text>'
                        + _prep_chip(74, y - .3) + _rhythm(seq, 143.5, 322, y, 9.8)
                        + "".join(f'<text x="345" y="{y + 7 + j * 8.4 - (4.2 if len(rule) > 1 else 0)}" font-size="6.5" fill="{C_TXT2}">{E(r)}</text>'
                                  for j, r in enumerate(rule)))
        body = (f'<rect x="0" y="0" width="495" height="{H}" rx="5.76" fill="{C_PANEL}"/>'
                f'<text x="7" y="11.5" font-size="7.5" font-weight="700" fill="{C_TXT}">How often play stops for review depends on the sport</text>'
                + "".join(f'<text x="7" y="{20.5 + j * 8.2}" font-size="6.5" fill="{C_TXT2}">{E(t)}</text>' for j, t in enumerate(CAD_LEAD))
                + "".join(rows))
        return (f'<div class="pf-cad pf-cad--a"><svg viewBox="0 0 495 {H}" role="img" aria-label="{E(CAD_ARIA)}">{body}</svg></div>')
    if c == "b":  # under the figure's One match panel, on its horizontal axis; the review text beside it
        H = 73
        rows = []
        for i, (name, seq, rule) in enumerate(CAD_SPORTS):
            y = 25.5 + i * 24.5
            rows.append(f'<text x="7" y="{y - 3}" font-size="7" font-weight="700" fill="{C_TXT}">{E(name)}</text>'
                        f'<text x="335" y="{y - 3}" font-size="6.5" fill="{C_TXT2}" text-anchor="end">{E(" ".join(rule))}</text>'
                        + _prep_chip(7, y - .3) + _rhythm(seq, 77, 322, y, 9.8))
        lead = ["Play runs in real time. After a point", "or a goal the world pauses for a review", "window: the agent watches its opponent",
                "and the field, reflects on its programs", "and decides what to change before", "play resumes."]
        body = (f'<rect x="0" y="0" width="342" height="{H}" rx="5.76" fill="{C_PANEL}"/>'
                f'<text x="7" y="11.5" font-size="7.5" font-weight="700" fill="{C_TXT}">The same match in two sports</text>' + "".join(rows)
                + f'<rect x="347.04" y="0" width="147.96" height="{H}" rx="5.76" fill="{C_PANEL}"/>'
                f'<text x="354" y="11.5" font-size="7.5" font-weight="700" fill="{C_TXT}">Review windows</text>'
                + "".join(f'<text x="354" y="{23 + j * 8.6}" font-size="6.5" fill="{C_TXT2}">{E(t)}</text>' for j, t in enumerate(lead)))
        return (f'<div class="pf-cad pf-cad--b"><svg viewBox="0 0 495 {H}" role="img" aria-label="{E(CAD_ARIA)}">{body}</svg></div>')
    return ""


# ---------------------------------------------------------------- placements
def arch_block(site: Site) -> str:
    """Figure 2, placement p1: a compact block inside #architecture, under the existing diagram."""
    t, p = choice(site, 2)
    return f'<div class="pf-in pf-in--arch"><h3 class="pf-h3">Framework</h3>{fig2(site, t)}</div>' if p == "p1" else ""


def framework_section(site: Site) -> str:
    """Figure 2, placement p2: its own short section between #architecture and #measure."""
    t, p = choice(site, 2)
    if p != "p2":
        return ""
    return f"""
<section class="chap pg pgfw" data-inview id="framework" data-snav="Framework">
  <div class="wrap">
    <header class="ch-head"><h2>Framework</h2><p>One framework hosts every match and enforces its timing and rules.</p></header>
    {fig2(site, t)}
  </div>
</section>"""


def lifecycle_block(site: Site) -> str:
    """Figure 3, placement p1: inside #lifecycle, above the existing timeline. p2: a link to the How it works page."""
    t, p = choice(site, 3)
    if p == "p1":
        return f'<div class="pf-in pf-in--lc">{fig3(site, t)}</div>'
    if p == "p2":
        return f'<p class="pf-link"><a href="{site.url("how-it-works/")}">How one match runs, in one figure: How it works →</a></p>'
    return ""


def how_page(site: Site):
    """Figure 3 placement p2 (its own page), or Figure 2 placement pc (SITELAYOUT 11-26): a "How it works" page in the
    main nav with the architecture (diagram + the figure's top panel), one match as four steps, and the framework."""
    from layout import page  # noqa: PLC0415
    t3, p3 = choice(site, 3)
    t2, p2 = choice(site, 2)
    if p2 == "pc":
        import home, lifecycle  # noqa: E401,PLC0415
        parts = "".join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b in (
            ("Core", "Sport-independent: runs the phases and clocks, queues the commands and keeps the match record."),
            ("Sport", "A plugin: the world and its physics, the actions, the referee and the observations."),
            ("Player", "A model with its harness, working from its own isolated seat with fixed compute and time."),
            ("Judge", "Replays and checks the match record before the result counts.")))
        body = (f'<section class="phead"><div class="wrap"><h1 class="display">How it works</h1>'
                f'<p class="lede">Who plays, how one match runs, and what hosts it.</p></div></section>'
                f'<section class="band hw-band" style="padding-top:0"><div class="wrap"><h2 class="hw-h">Who plays: agents, workspaces and arenas</h2>'
                f'<div class="ar-both">{home.physloop_svg_only(site)}{f"<div class=ar-panel>{fig3_part(site, chr(116) + chr(111) + chr(112))}</div>"}</div></div></section>'
                f'<section class="band hw-band"><div class="wrap"><h2 class="hw-h">One match</h2>{lifecycle.steps(site)}{lifecycle.pause(site)}</div></section>'
                f'<section class="band hw-band"><div class="wrap"><h2 class="hw-h">What hosts the match: the framework</h2>'
                f'<p class="hw-p">One framework hosts every match and enforces its timing and rules. Players and sports plug into a '
                f'sport-independent core, so a new player or a new sport leaves the rest unchanged.</p>'
                f'<div class="fw-grid"><div class="fw-fig">{fig2(site, t2 or "t2", cap=False)}</div><div class="fw-ways"><ul>{parts}</ul></div></div></div></section>')
        return "how-it-works/", page(site, path="how-it-works/", title="How it works", body=body)
    if p3 != "p2":
        return None
    fw = "" if p2 in ("p1", "p2") else fig2(site, t3)
    body = (f'<section class="phead"><div class="wrap"><h1 class="display">How it works</h1>'
            f'<p class="lede">How one match runs, from the agent&rsquo;s seat to the official world.</p></div></section>'
            f'<section class="band" style="padding-top:0"><div class="wrap">{fig3(site, t3)}{fw}</div></section>')
    return "how-it-works/", page(site, path="how-it-works/", title="How it works", body=body)
