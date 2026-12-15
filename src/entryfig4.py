"""How a new model enters, E4 v2 (Chi 12-03, second round): four numbered steps, each = title (the action), ONE purpose
line, a simple picture. Two variants for Chi's comparison, both only in side previews until he has looked:

  e4  static: four cards in a row (a stack below 1100 px), arrows between them, one return arrow 4 -> 2.
  e4a animated: the stepped "How this board is made" pattern (numbered stage tabs with a progress line, one stage at a
      time, auto-advance, pause on hover, click a stage); the new model is one dot that moves through all stages; reduced
      motion = the static cards.

Facts and purpose lines: Open Ranking Protocol v1.5 on release/v1.0.1. 1: section 9.1 and "Taking part" step 2 (one
pinned version; any change makes a new entrant). 2: 4.2 (seeding against ladder rungs whose ratings are fixed; the seed
only moves the scheduling target, 4.3) and section 1 item 2. 3: 4.3 (each opponent is the board model with the most
expected information, a neighbour first) and 4.5 (confirmed when a stopping clause holds). 4: 4.4 and section 1 ("Official
ranks come only from model-versus-model matches"); 4.5 (a provisional entrant shows a rank range, never a single rank).
Return: 8.5 item 1 (after confirmation 3 of its programs join the ladder). Parameters (Appendix A): seeding matches 2,
offline games per seeding program about 12, status minimum / width / cap 4 / 1.15 x board median / 12, 3 new rungs."""
from __future__ import annotations

from layout import E

GOAL = "Open Ranking Protocol"   # Chi 12-03; links to docs/OPEN_RANKING_PROTOCOL.md once the release repo is public
GOAL_LINE = "To join the Episodic Learning board, a player goes through four steps."
CONT_NOTE = "For Continual Learning, we take the top players of the Episodic Learning board."
STEPS = [
    ("A new player enters", "One player: model, reasoning effort and harness."),
    ("Seeding: k live matches", "To find quickly where it stands, by playing stored programs of known strength; "
                                        "no board model has to play."),
    ("Official matches", "To settle its exact place: it plays the board models that tell most about its level, its "
                         "neighbours first, until its rating is confirmed."),
    ("On the board", "It is ranked once its rating is confirmed; only official matches count for the rating."),
]
TAG = {1: '<span class="e4-tag-k">k = 2</span>'}   # the current setting of k, beside the title
RETURN = "Its programs join the library, so the next model can be placed too."

# the pictures: one shared language (weaker -> stronger left to right, the new model = the accent dot)
LIB = [0.06, 0.2, 0.34, 0.48, 0.62, 0.76, 0.92]
BOARD = [(0.08, 0.06), (0.3, 0.06), (0.5, 0.05), (0.66, 0.05), (0.88, 0.06)]
EST = 0.55
NEAR = (1, 2, 3)
PW, PH = 260, 150


def _x(f: float) -> float:
    return 14 + f * (PW - 28)


def _axis(o: list, y: float) -> None:
    o.append(f'<line x1="10" x2="{PW - 10}" y1="{y}" y2="{y}" class="e4-axis"/>'
             f'<text x="10" y="{y + 17}" class="e4-ax">weaker</text>'
             f'<text x="{PW - 10}" y="{y + 17}" text-anchor="end" class="e4-ax">stronger →</text>')


def pic1(anim: bool = False) -> str:
    # Chi 12-03: the dot is a player; its label sits under the dot with clear space to the bracket
    o = ['<circle cx="32" cy="70" r="11" class="e4-new a1-dot"/>',
         '<path d="M84 26 Q76 26 76 34 V106 Q76 114 84 114" class="e4-brace a1-brace"/>',
         '<text x="32" y="100" text-anchor="middle" class="e4-t e4-t--o a1-lab">player</text>']
    for i, t in enumerate(("model", "reasoning effort", "harness")):
        y = 28 + i * 31
        o.append(f'<g class="a1-tag" style="--i:{i}"><rect x="92" y="{y}" width="{len(t) * 7.9 + 22:.0f}" height="26" rx="13" class="e4-tag"/>'
                 f'<text x="103" y="{y + 18}" class="e4-t">{E(t)}</text></g>')
    return "".join(o)


def pic2(anim: bool = False) -> str:
    o = ['<text x="10" y="16" class="e4-t">program library</text>']
    for f in LIB:
        o.append(f'<rect x="{_x(f) - 4:.1f}" y="26" width="8" height="22" rx="2" class="e4-rung"/>')
    if anim:   # three of its programs join the library (the return arrow's end)
        o += [f'<rect x="{_x(f) - 3:.1f}" y="28" width="6" height="18" rx="2" class="e4-rung--a a2-join" style="--i:{k}"/>'
              for k, f in enumerate((0.535, 0.565, 0.69))]
    nx, ny = _x(EST), 96
    for k, f in enumerate((0.48, 0.76)):
        o.append(f'<path d="M{nx:.1f} {ny - 11} L{_x(f):.1f} 52" class="e4-live a2-l" style="--i:{k}" pathLength="1"/>')
    o.append(f'<rect x="{_x(EST - 0.26):.1f}" y="{ny - 8}" width="{_x(EST + 0.26) - _x(EST - 0.26):.1f}" height="16" rx="8" class="e4-band a2-band"/>'
             f'<circle cx="{nx:.1f}" cy="{ny}" r="11" class="e4-new a2-dot"/>'
             f'<text x="{nx:.1f}" y="{ny + 27}" text-anchor="middle" class="e4-t e4-t--o a2-lab">first estimate</text>')
    _axis(o, 132)
    return "".join(o)


def pic3(anim: bool = False) -> str:
    o = []
    nx, ny, by = _x(EST), 26, 84
    for k, i in enumerate(NEAR):
        o.append(f'<path d="M{nx:.1f} {ny + 11} L{_x(BOARD[i][0]):.1f} {by - 10}" class="e4-live a3-l" style="--i:{k}" pathLength="1"/>')
    o.append(f'<rect x="{_x(EST - 0.07):.1f}" y="{ny - 7}" width="{_x(EST + 0.07) - _x(EST - 0.07):.1f}" height="14" rx="7" class="e4-band a3-band"/>'
             f'<circle cx="{nx:.1f}" cy="{ny}" r="11" class="e4-new a3-dot"/>'
             f'<text x="{_x(EST + 0.07) + 8:.1f}" y="{ny + 5}" class="e4-t e4-t--o a3-lab">narrower</text>')
    for i, (f, hw) in enumerate(BOARD):
        k = NEAR.index(i) if i in NEAR else 0
        o.append(f'<rect x="{_x(f - hw):.1f}" y="{by - 4}" width="{_x(f + hw) - _x(f - hw):.1f}" height="8" rx="4" class="e4-ci"/>'
                 f'<circle cx="{_x(f):.1f}" cy="{by}" r="8" class="{"e4-opp a3-opp" if i in NEAR else "e4-dot"}" style="--i:{k}"/>'
                 + (f'<circle cx="{_x(f):.1f}" cy="{by}" r="8" class="a3-gry" style="--i:{k}"/>' if anim and i in NEAR else ""))
    o.append(f'<text x="10" y="{by + 28}" class="e4-t">board models</text>')
    _axis(o, 132)
    return "".join(o)


def pic4(anim: bool = False) -> str:
    o = []
    rows = [(1, 0.86, 0.05, False), (2, 0.74, 0.05, False), (3, 0.62, 0.06, True), (4, 0.5, 0.05, False), (5, 0.36, 0.06, False)]
    x0, x1 = 40, PW - 14
    X = lambda f: x0 + f * (x1 - x0)  # noqa: E731
    for k, (r, v, hw, new) in enumerate(rows):
        y = 16 + k * 28
        g = []
        if new:
            g.append(f'<rect x="2" y="{y - 13}" width="{PW - 4}" height="26" rx="8" class="e4-hl"/>')
        g.append(f'<text x="14" y="{y + 5}" class="e4-t{" e4-t--a" if new else ""}">{r}</text>'
                 f'<rect x="{x0}" y="{y - 5}" width="{X(v) - x0:.1f}" height="10" rx="3" class="e4-bar{" e4-bar--a" if new else ""}"/>'
                 f'<line x1="{X(v - hw):.1f}" x2="{X(v + hw):.1f}" y1="{y}" y2="{y}" class="e4-int"/>')
        if new:
            g.append(f'<circle cx="{X(v):.1f}" cy="{y}" r="9" class="e4-new a4-dot"/>')
            o.append(f'<g class="a4-row">{"".join(g)}</g>')
        else:
            o.append("".join(g))
    return "".join(o)


PICS = (pic1, pic2, pic3, pic4)


def _svg(body: str, cls: str = "") -> str:
    return f'<svg class="e4-pic {cls}" viewBox="0 0 {PW} {PH}" aria-hidden="true">{body}</svg>'


def static(anim: bool = False) -> str:
    cards = "".join(
        f'<li class="e4-card" data-k="{i + 1}">{'<i class="an-veil"></i><i class="an-ring"></i>' if anim else ''}<div class="e4-hd"><b>{i + 1}</b><strong>{E(t)}</strong>{TAG.get(i, "")}</div>'
        f'<p class="e4-why">{E(w)}</p>{_svg(PICS[i](anim))}</li>' for i, (t, w) in enumerate(STEPS))
    extra = ('<i class="an-trav" aria-hidden="true"></i><button type="button" class="an-replay" aria-label="Replay the steps">'
             '↻ Replay</button>') if anim else ""
    return (f'<div class="e4s{" e4an2" if anim else ""}"{" data-an2" if anim else ""} role="group" aria-label="How a new model enters the board, in four steps">{extra}'
            f'<ol class="e4s-row">{cards}</ol>'
            f'<div class="e4s-ret" aria-hidden="true"><i></i></div><p class="e4s-retl">{E(RETURN)}</p></div>')


# ---------------------------------------------------------------- the animated variant: one canvas, one dot
AW, AH = 900, 250


def _ax(f: float) -> float:
    return 70 + f * (AW - 140)


def animated() -> str:
    o = []
    # the library row (stages 2 and 4) and the board models (stage 3) on one weaker -> stronger line
    o.append(f'<g class="ea-lib"><text x="70" y="40" class="ea-t">program library</text>'
             + "".join(f'<rect x="{_ax(f) - 5:.1f}" y="52" width="10" height="28" rx="2" class="e4-rung"/>' for f in LIB)
             + f'<g class="ea-join">' + "".join(
                 f'<rect x="{_ax(f) - 5:.1f}" y="52" width="10" height="28" rx="2" class="e4-rung e4-rung--a" style="--d:{k * 0.15:.2f}s"/>'
                 for k, f in enumerate((0.55, 0.58, 0.69))) + '</g></g>')
    o.append('<g class="ea-links2">' + "".join(
        f'<path d="M{_ax(EST):.1f} 138 L{_ax(f):.1f} 84" class="e4-live ea-l" style="--d:{0.5 + k * 0.7:.1f}s" pathLength="1"/>'
        for k, f in enumerate((0.48, 0.76))) + '</g>')
    by = 190
    o.append('<g class="ea-board"><text x="70" y="226" class="ea-t">board models</text>' + "".join(
        f'<rect x="{_ax(f - hw):.1f}" y="{by - 5}" width="{_ax(f + hw) - _ax(f - hw):.1f}" height="10" rx="5" class="e4-ci"/>'
        f'<circle cx="{_ax(f):.1f}" cy="{by}" r="10" class="{"e4-opp ea-opp" if i in NEAR else "e4-dot"}" style="--d:{0.4 + list(NEAR).index(i) * 0.6 if i in NEAR else 0:.1f}s"/>'
        for i, (f, hw) in enumerate(BOARD)) + '</g>')
    o.append('<g class="ea-links3">' + "".join(
        f'<path d="M{_ax(EST):.1f} 148 L{_ax(BOARD[i][0]):.1f} {by - 12}" class="e4-live ea-l" style="--d:{0.4 + k * 0.6:.1f}s" pathLength="1"/>'
        for k, i in enumerate(NEAR)) + '</g>')
    # stage 1: the three things that make one player
    o.append('<g class="ea-tags">' + "".join(
        f'<rect x="{250 + k * 170}" y="118" width="{w}" height="32" rx="16" class="e4-tag"/><text x="{250 + k * 170 + 16}" y="140" class="ea-t">{E(t)}</text>'
        for k, (t, w) in enumerate((("model", 84), ("reasoning effort", 160), ("harness", 98)))) + '</g>')
    # stage 4: the mini board
    rows = [(1, 0.86), (2, 0.74), (3, 0.62), (4, 0.5), (5, 0.36)]
    o.append('<g class="ea-mini">' + "".join(
        f'<text x="560" y="{118 + k * 26 + 5}" class="ea-t{" e4-t--a" if r == 3 else ""}">{r}</text>'
        f'<rect x="590" y="{118 + k * 26 - 5}" width="{v * 250:.0f}" height="10" rx="3" class="e4-bar{" e4-bar--a ea-newrow" if r == 3 else ""}"/>'
        for k, (r, v) in enumerate(rows)) + '</g>')
    # the one dot (moved by CSS per stage) with its band (wide in seeding, narrow in official matches)
    o.append('<g class="ea-me"><rect class="e4-band ea-band" x="-90" y="-9" width="180" height="18" rx="9"/>'
             '<circle r="13" class="e4-new"/><text y="40" text-anchor="middle" class="ea-t ea-bl ea-bl2">first estimate</text>'
             '<text x="72" y="6" class="ea-t ea-bl ea-bl3">narrower</text></g>')
    o.append(f'<line x1="70" x2="{AW - 70}" y1="{AH - 12}" y2="{AH - 12}" class="e4-axis ea-axis"/>'
             f'<text x="70" y="{AH + 6}" class="e4-ax ea-axis">weaker</text>'
             f'<text x="{AW - 70}" y="{AH + 6}" text-anchor="end" class="e4-ax ea-axis">stronger →</text>')
    svg = f'<svg class="ea-svg" viewBox="0 0 {AW} {AH + 12}" aria-hidden="true">{"".join(o)}</svg>'
    tabs = "".join(f'<li><button type="button" data-ea-go="{i + 1}"><b>{i + 1:02d}</b><strong>{E(t)}{" (k = 2)" if i == 1 else ""}</strong></button><i class="ea-prog"></i></li>'
                   for i, (t, _) in enumerate(STEPS))
    whys = "".join(f'<p class="ea-why" data-ea-why="{i + 1}">{E(w)}</p>' for i, (_, w) in enumerate(STEPS))
    return (f'<div class="ea" data-ea data-step="1" role="group" aria-label="How a new model enters the board, in four steps">'
            f'<ol class="ea-steps">{tabs}</ol><div class="ea-stage">{svg}</div><div class="ea-whys">{whys}</div>'
            f'<p class="ea-ret">{E(RETURN)}</p></div>'
            f'<div class="ea-static">{static()}</div>' + ANIM_JS)


# the stages advance every 2.8 s (a loop of about 11 s); hover pauses, a click on a stage jumps there; only while visible
ANIM_JS = ("<script>(()=>{document.querySelectorAll('[data-ea]').forEach(r=>{if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;"
           "const T=2800;let s=1,t=null,paused=false,vis=false;const go=k=>{s=k;r.dataset.step=String(k);"
           "r.querySelectorAll('.ea-prog').forEach(p=>{p.style.display='none';p.offsetHeight;p.style.display=''});clearTimeout(t);if(!paused&&vis)t=setTimeout(()=>go(s%4+1),T)};"
           "r.querySelectorAll('[data-ea-go]').forEach(b=>b.addEventListener('click',()=>go(+b.dataset.eaGo)));"
           "r.addEventListener('mouseenter',()=>{paused=true;r.classList.add('is-paused');clearTimeout(t)});"
           "r.addEventListener('mouseleave',()=>{paused=false;r.classList.remove('is-paused');go(s)});"
           "new IntersectionObserver(([e])=>{vis=e.isIntersecting;if(vis)go(s);else clearTimeout(t)},{threshold:.3}).observe(r);})})()</script>")


def figure(v: str) -> str:
    """e4: the four static panels; e4a (Chi 12-03, third round): the same panels animated in place (AN_JS)."""
    return f'<div class="e4v e4v--{v}">{static(True) + AN_JS if v == "e4a" else static()}</div>'


# The in-place animation: all four panels stay; one dot travels 1 -> 2 -> 3 -> 4 along the arrows and each picture plays
# its action when the dot arrives; the active panel is lit, the others dimmed; the return arrow draws last and three
# programs join the library; it plays once when it comes into view and stops on the complete picture (Chi 12-03).
# Hover pauses the clock; "Replay" restarts. Phones (<= 700 px) and reduced motion keep the static end state (no is-run class).
AN_JS = ("<script>(()=>{const R=matchMedia('(prefers-reduced-motion: reduce)');"
         "document.querySelectorAll('[data-an2]').forEach(r=>{if(R.matches)return;"
         "const tv=r.querySelector('.an-trav'),dots=['.a1-dot','.a2-dot','.a3-dot','.a4-dot'].map(q=>r.querySelector(q));"
         "const wide=()=>innerWidth>700;let anim=null;"
         "const play=()=>{if(!wide())return;r.classList.remove('is-play');if(anim)anim.cancel();void r.offsetWidth;"
         "const b=r.getBoundingClientRect(),P=dots.map(d=>{const a=d.getBoundingClientRect();return[a.left+a.width/2-b.left,a.top+a.height/2-b.top]});"
         "const T=14200,leg=(k,s0)=>[{offset:s0/T,opacity:0,transform:`translate(${P[k][0]}px,${P[k][1]}px)`},"
         "{offset:(s0+1)/T,opacity:1,transform:`translate(${P[k][0]}px,${P[k][1]}px)`},"
         "{offset:(s0+700)/T,opacity:1,transform:`translate(${P[k+1][0]}px,${P[k+1][1]}px)`},"
         "{offset:(s0+701)/T,opacity:0,transform:`translate(${P[k+1][0]}px,${P[k+1][1]}px)`}];"
         "const kf=[{offset:0,opacity:0,transform:`translate(${P[0][0]}px,${P[0][1]}px)`},...leg(0,2000),...leg(1,5100),...leg(2,8400),"
         "{offset:1,opacity:0,transform:`translate(${P[3][0]}px,${P[3][1]}px)`}];"
         "anim=tv.animate(kf,{duration:T,easing:'linear',fill:'both'});r.classList.add('is-play');r.classList.remove('is-wait')};"
         "r.querySelector('.an-replay').addEventListener('click',play);"
         "const io=new IntersectionObserver(([e])=>{if(e.intersectionRatio>=.5){io.disconnect();play()}},{threshold:[.5]});"
         "if(wide()){r.classList.add('is-play','is-wait');io.observe(r)}})})()</script>")


# ---------------------------------------------------------------- Details: the comparison chart, then the parameters
COST = {"n": (7, 20, 50), "old": (6, 19, 49), "new": (6.2, 12.7, 14)}


def cost_chart() -> str:
    return (f'<figure class="ec2"><p class="ec2-h">With 50 models on the board, a new model plays about 14 matches; one match against every model would take 49.</p>'
            f'{_cost_svg(False)}{_cost_svg(True)}<figcaption>Filled: measured with 7 models on the board. Open: simulated, '
            f'150 boards per size. This procedure counts its k = 2 seeding matches and at most 12 official ones.</figcaption></figure>')


def _cost_svg(phone: bool) -> str:
    W, H, L, R, T, B = (400, 316, 44, 160, 30, 60) if phone else (800, 340, 64, 250, 30, 52)
    X = lambda n: L + n / 52 * (W - L - R)  # noqa: E731
    Y = lambda v: T + (1 - v / 50) * (H - T - B)  # noqa: E731
    o = []
    for v in (0, 10, 20, 30, 40, 50):
        o.append(f'<line x1="{L}" x2="{W - R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="ec2-g"/>'
                 f'<text x="{L - 10}" y="{Y(v) + 5:.1f}" text-anchor="end" class="ec2-s">{v}</text>')
    for n in COST["n"]:
        o.append(f'<text x="{X(n):.1f}" y="{H - B + 24}" text-anchor="middle" class="ec2-s">{n}</text>')
    o.append(f'<text x="{(L + W - R) / 2:.0f}" y="{H - 10}" text-anchor="middle" class="ec2-s">models already on the board</text>'
             f'<text x="16" y="{(T + H - B) / 2:.0f}" text-anchor="middle" transform="rotate(-90 16 {(T + H - B) / 2:.0f})" class="ec2-s">live matches for one new model</text>')
    for key, cls, lab in (("old", "ec2-old", "one match against every model"), ("new", "ec2-new", "this procedure")):
        pts = [(X(n), Y(v)) for n, v in zip(COST["n"], COST[key])]
        o.append('<path d="M' + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" class="{cls}"/>')
        for i, ((a, b), v) in enumerate(zip(pts, COST[key])):
            meas = i == 0 or key == "old"   # the old way is arithmetic (n - 1 matches): no measured / simulated mark
            o.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{5 if key == "old" else 7}" class="{cls}-d{"" if meas else " ec2-sim"}"/>'
                     f'<text x="{a:.1f}" y="{b + (-14 if key == "old" else 26):.1f}" text-anchor="middle" class="ec2-v {cls}-t">{v:g}</text>')
        a, b = pts[-1]
        lines = (["one match against", "every model"] if key == "old" else ["this procedure"]) if phone else [lab]
        for j, ln in enumerate(lines):
            o.append(f'<text x="{a + 14:.1f}" y="{b + 5 + j * 18:.1f}" class="ec2-l {cls}-t">{E(ln)}</text>')
    ly = H + 18 if phone else T + 8   # phones: the key under the axis title (the plot is narrow)
    o.append(f'<circle cx="{L + 16}" cy="{ly}" r="6" class="ec2-new-d"/><text x="{L + 28}" y="{ly + 5}" class="ec2-s">measured</text>'
             f'<circle cx="{L + 116}" cy="{ly}" r="6" class="ec2-new-d ec2-sim"/><text x="{L + 128}" y="{ly + 5}" class="ec2-s">simulated</text>')
    svg = (f'<svg class="ec2-svg {"ec2-tall" if phone else "ec2-wide"}" viewBox="0 0 {W} {H + (30 if phone else 0)}" role="img" aria-label="Live matches for one new model: one match '
           f'against every model 6, 19, 49 with 7, 20, 50 models on the board; this procedure 6.2, 12.7, 14">{"".join(o)}</svg>')
    return svg


def repo_file(site, path: str) -> str:
    """URL of a file in the public code repository at the release ref (site.json links.code + repo_ref), or "" while the
    repository is not public (links.code unset, or "code" in links_pending): no dead links."""
    if site is None:
        return ""
    links, pending = site.cfg.get("links") or {}, site.cfg.get("links_pending") or {}
    base = (links.get("code") or "").rstrip("/")
    if not base or "code" in pending:
        return ""
    return f"{base}/blob/{site.cfg.get('repo_ref') or 'main'}/{path}"


def protocol_link(site, label: str = "Open Ranking Protocol v1.5") -> str:
    href = repo_file(site, "docs/OPEN_RANKING_PROTOCOL.md")
    if href:
        return (f'<a class="link e4d-doc" href="{E(href)}" target="_blank" rel="noopener">{E(label)} '
                f'<span aria-hidden="true">→</span></a>')
    return f'{E(label)} <span class="e4d-soon">Code · when public</span>'


# The protocol's Details (Chi 12-03): numbered points in four groups, every fact from Open Ranking Protocol v1.5
# (release/v1.0.1); the section behind each point is in the comment after it. Library size: ladder v2.4 (34 rungs).
DETAILS = [
    ("How the program library was built", [
        "Its programs are the final programs each model fielded in its official Episodic matches of the sport.",  # 8.2.1
        "A program counts only if it acts, does not crash and scores at least a tenth of the goals against the easiest scripted level.",  # 8.2.2
        "Three programs per model are kept: the two closest to the model's typical level and its strongest one.",  # 8.1, 8.2.4
        "The three scripted levels and the practice player are library programs too, with no fixed strength.",  # 8.1
        "Every pair of programs from different models played two games, one per seat, without model access: 558 games for the first 25 programs.",  # 8.3.1
        "One joint fit of these games orders the library; a line through the models that are both in the library and on the board ties its scale to the board's ratings.",  # 8.3.3-4, 4.2 step 6
        "Today the Wheeled Soccer library holds 34 programs: three for each of the ten models and the four reference players.",  # 8.1, ladder v2.4
    ]),
    ("How a player enters, step by step", [
        "The player is registered as one pinned version: model, reasoning effort and harness; any change makes a new player.",  # 9.1
        "It plays k live seeding matches against library programs, k = 2 now: the first opponent comes from an external intelligence index, the second by bisection from the first result.",  # 4.2.1-2, App. A
        "The two programs it wrote then play about 12 offline games each against the library programs nearest its level; together they give a first estimate of its strength.",  # 4.2.4-5
        "The estimate only chooses opponents; it never enters the rating.",  # 4.3, 4.4
        "Each official match is against the board model that tells most about its level, a neighbour first; every match starts from a fresh workspace.",  # 4.3, 1
        "It is confirmed when its interval is narrow enough after at least 4 matches, when no opponent would tell more, when it has met every board model, or after 12 matches.",  # 4.5
        "Its rating comes only from official matches between board entrants.",  # 1, 4.4 (12-15: the champion software is an entrant)
        "The open Episodic board continues Wheeled Soccer's Season 1 board: those matches count, and each new player adds its own.",  # 4.8 founding
    ]),
    ("How the library grows", [
        "After confirmation, each of the player's qualified final programs plays about 12 games against the nearest library programs; three are chosen as above and join.",  # 8.5.1, 8.2
        "The whole library is fitted again and gets a new version; earlier placements stay valid.",  # 8.5.3-4
        "Each player adds programs at its own level, so the library reaches stronger play as models improve; weaker programs stay in the fit and are played only when a new program is near them.",  # 8.1, 8.5.5
        "Wheeled Soccer is the first sport with open boards; each further sport gets its own library, built the same way.",  # Taking part, 8.6
    ]),
    ("Continual Learning", [
        "The top three of the Episodic board founded it: one seven-match series for each pair.",  # 5.5, 5.3
        "A later player can enter once it is confirmed in the Episodic top four and above the easiest scripted level, with one series against each of its two nearest Continual players.",  # 5.1, 5.2
        "Each series starts from an empty workspace, which then carries over through its seven matches.",  # 5.3
        "Series against the champion software count for the rating like any other series.",  # 5.1 rule 5 (protocol change of 12-15), 5.8, 5.10
    ]),
]


def details(open_line: str = "", relation: str = "", site=None) -> str:
    out = []
    for gi, (head, pts) in enumerate(DETAILS):
        li = "".join(f"<li>{E(t)}</li>" for t in pts)
        out.append(f'<section class="e4d-g"><h4 class="e4d-h"><b>{"ABCD"[gi]}</b>{E(head)}</h4><ol class="e4d-l">{li}</ol>'
                   + (cost_chart() if gi == 2 else "") + '</section>')
    return f'<div class="e4d">{"".join(out)}<p class="e4d-src">{protocol_link(site)}</p></div>'


