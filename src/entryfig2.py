"""How a new model enters the board, redrawn (Chi 12-03): two alternatives to the 6-box loop of src/entryfig.py, shown in
the Leaderboard's "How the ranking works" fold when site.json entry_fig (EO_ENTRY_FIG) is "e1" or "e2".

E1: a left-to-right line of 4 steps, each with what it uses drawn under it (the ladder for step 2, the board's rating axis
for step 3, the board for step 4) and one return arrow (3 programs join the ladder). E2: the same as two lanes, the new
model's steps on the left, what it plays on the right, matches as links between the lanes. On phones both stack.

Wording and numbers: docs/OPEN_RANKING_PROTOCOL.md v1.5 on release/v1.0.1 (section 1 items 1-3; the ladder: 3 rungs per
board model plus L1, L2, L3 and the practice player; 4.5 the confirmation clauses: interval width after at least 4 matches,
no informative opponent, every board model met, cap 12). The term for the program pool is one variable (site.json
entry_term, EO_ENTRY_TERM: "ladder" by default, or "library"). The drawings are schematic: no positions are data."""
from __future__ import annotations

import os

from layout import E


def term(site=None) -> str:
    v = os.environ.get("EO_ENTRY_TERM") or ((site.cfg.get("entry_term") if site else None) or "ladder")
    return "library" if str(v).strip().lower() == "library" else "ladder"


def choice(site=None) -> str:
    v = os.environ.get("EO_ENTRY_FIG") or ((site.cfg.get("entry_fig") if site else None) or "")
    return v.strip().lower() if v.strip().lower() in ("e1", "e2", "e3", "e4", "e4a") else ""


STEPS = [("1", "Register", "model and harness"), ("2", "Find its level", "2 seeding matches"),
         ("3", "Official matches", "about 4, nearest models"), ("4", "On the board", "rating and interval")]


def caption(t: str) -> str:
    return (f"A new model registers one pinned version: model, reasoning effort and harness. It plays 2 seeding matches against "
            f"stored programs on the {t} (the first chosen from an external index, the second by bisection from the first "
            f"result), which estimate its level. Then about 4 official Episodic matches, each against the board model that tells "
            f"most about it, a neighbour first. It is confirmed when its 95 % interval is narrow enough, when no opponent would "
            f"tell more, when it has met every board model, or after 12 matches. Then 3 of its programs join the {t} for the "
            f"next model. Schematic: positions are not data.")


def _defs(ns):
    return ('<defs>' + "".join(
        f'<marker id="en-{ns}-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
        f'<path d="M1 1 L9 5 L1 9" class="en-mk en-mk--{k}"/></marker>' for k in ("g", "a", "o")) + '</defs>')


def _box(x, y, w, h, n, title, sub):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="en-box"/>'
            f'<circle cx="{x + 22}" cy="{y + h / 2}" r="11" class="en-num"/><text x="{x + 22}" y="{y + h / 2 + 4.5}" text-anchor="middle" class="en-numt">{n}</text>'
            f'<text x="{x + 42}" y="{y + h / 2 - 3}" class="en-h">{E(title)}</text>'
            f'<text x="{x + 42}" y="{y + h / 2 + 16}" class="en-s">{E(sub)}</text>')


def _ladder(x, y, w, t, ns, seed=True):
    """Stored programs as rungs, weak (bottom) to strong (top), the practice player at the top; the new model's two seeding
    matches land on rungs and give an estimated level."""
    o = [f'<text x="{x}" y="{y - 10}" class="en-h2">The {t}</text>']
    n, gap = 7, 22
    for i in range(n):
        yy = y + i * gap
        top = i == 0
        o.append(f'<rect x="{x}" y="{yy}" width="{w}" height="12" rx="3" class="en-rung{" en-rung--pp" if top else ""}"/>')
    o.append(f'<text x="{x + w + 8}" y="{y + 10}" class="en-s">practice player</text>')
    o.append(f'<text x="{x + w + 8}" y="{y + (n - 1) * gap + 10}" class="en-s">weaker</text>')
    if seed:
        for i in (2, 4):   # the two seeding matches
            yy = y + i * gap + 6
            o.append(f'<line x1="{x - 34}" y1="{y + 3 * gap + 6}" x2="{x - 4}" y2="{yy}" class="en-link"/>'
                     f'<circle cx="{x - 4}" cy="{yy}" r="4" class="en-hit"/>')
        o.append(f'<circle cx="{x - 40}" cy="{y + 3 * gap + 6}" r="7" class="en-new"/>')
        ye = y + 3 * gap + 6
        o.append(f'<path d="M{x + w + 4} {ye} l10 -6 v12 z" class="en-est"/><text x="{x + w + 18}" y="{ye + 5}" class="en-s en-s--o">estimated level</text>')
    return "".join(o), y + (n - 1) * gap + 12


def _axis(x, y, w, ns):
    """The board's models on the rating axis; the new model's opponents are those nearest its estimate."""
    xs = [0.06, 0.18, 0.31, 0.44, 0.55, 0.66, 0.80, 0.93]
    est = 0.50
    near = sorted(range(len(xs)), key=lambda i: abs(xs[i] - est))[:3]
    o = [f'<text x="{x}" y="{y - 70}" class="en-h2">Board models by rating</text>',
         f'<line x1="{x}" x2="{x + w}" y1="{y}" y2="{y}" class="en-axis"/>',
         f'<text x="{x}" y="{y + 22}" class="en-s">lower</text><text x="{x + w}" y="{y + 22}" text-anchor="end" class="en-s">higher</text>']
    for i, f in enumerate(xs):
        o.append(f'<circle cx="{x + f * w:.1f}" cy="{y}" r="6" class="{"en-opp" if i in near else "en-dot"}"/>')
    ex = x + est * w
    o.append(f'<path d="M{ex} {y - 12} l-6 -10 h12 z" class="en-est"/>')
    for i in near:   # the official matches: from the new model to each chosen opponent
        o.append(f'<path d="M{ex} {y - 30} Q {(ex + x + xs[i] * w) / 2:.1f} {y - 44} {x + xs[i] * w:.1f} {y - 9}" class="en-link"/>')
    o.append(f'<circle cx="{ex}" cy="{y - 30}" r="7" class="en-new"/>')
    return "".join(o)


def _board(x, y, w):
    o = [f'<text x="{x}" y="{y - 10}" class="en-h2">The board</text>']
    for i in range(5):
        yy = y + i * 20
        new = i == 2
        c = 0.85 - i * 0.15
        o.append(f'<line x1="{x}" x2="{x + w}" y1="{yy + 6}" y2="{yy + 6}" class="en-grid"/>'
                 f'<rect x="{x + w * (c - 0.12):.1f}" y="{yy + 2}" width="{w * 0.24:.1f}" height="8" rx="4" class="{"en-ci-new" if new else "en-ci"}"/>'
                 f'<circle cx="{x + w * c:.1f}" cy="{yy + 6}" r="{5 if new else 4}" class="{"en-new" if new else "en-dot"}"/>')
    return "".join(o)


def _legend(x, y, t, cols=3, dx=200):
    items = [("en-new", "the new model"), ("en-rung", f"stored program on the {t}"), ("en-dot", "board model"),
             ("en-opp", "opponent chosen"), ("en-est", "estimated level"), ("en-link", "a match")]
    o = []
    for k, (c, lab) in enumerate(items):
        lx, ly = x + (k % cols) * dx, y + (k // cols) * 22
        if c == "en-rung":
            o.append(f'<rect x="{lx}" y="{ly - 10}" width="16" height="9" rx="2" class="en-rung"/>')
        elif c == "en-est":
            o.append(f'<path d="M{lx + 2} {ly - 10} h12 l-6 10 z" class="en-est"/>')
        elif c == "en-link":
            o.append(f'<line x1="{lx}" x2="{lx + 16}" y1="{ly - 5}" y2="{ly - 5}" class="en-link"/>')
        else:
            o.append(f'<circle cx="{lx + 7}" cy="{ly - 5}" r="6" class="{c}"/>')
        o.append(f'<text x="{lx + 24}" y="{ly}" class="en-s">{E(lab)}</text>')
    return "".join(o)


def _tall(t: str) -> str:
    """Phones (both variants): each step, then what it uses."""
    W, x, bw, bh = 360, 0, 360, 58
    o, y = [_defs("t")], 4
    for k, (n, ti, sub) in enumerate(STEPS):
        o.append(_box(x, y, bw, bh, n, ti, sub))
        y += bh + 22
        if k == 1:
            lad, yb = _ladder(70, y + 12, 140, t, "t")
            o.append(lad)
            y = yb + 30
        elif k == 2:
            o.append(_axis(20, y + 84, 320, "t"))
            y += 124
        elif k == 3:
            o.append(_board(20, y + 12, 320))
            y += 120
        if k < 3:
            o.append(f'<path d="M{W / 2} {y - 18} v12" class="en-ar" marker-end="url(#en-t-g)"/>')
    o.append(f'<text x="0" y="{y}" class="en-s en-s--o">3 of its programs join the {E(t)} for the next model</text>')
    y += 28
    o.append(_legend(0, y, t, cols=2, dx=170))
    H = y + 70
    return f'<svg class="en-svg en-tall" viewBox="0 0 {W} {H}" role="img" aria-label="How a new model enters the board">{"".join(o)}</svg>'


def e1(t: str) -> str:
    W, bw, bh = 1000, 220, 62
    xs = [0, 260, 520, 780]
    o = [_defs("w")]
    for x, (n, ti, sub) in zip(xs, STEPS):
        o.append(_box(x, 10, bw, bh, n, ti, sub))
    for a, b in zip(xs, xs[1:]):
        o.append(f'<path d="M{a + bw + 4} 41 H{b - 6}" class="en-ar" marker-end="url(#en-w-g)"/>')
    lad, yb = _ladder(xs[1] + 50, 130, 100, t, "w")
    o.append(lad)
    o.append(_axis(xs[2], 250, bw, "w"))
    o.append(_board(xs[3], 130, bw))
    # the return: 3 programs join the ladder
    yr = yb + 40
    o.append(f'<path d="M{xs[3] + bw / 2} {130 + 5 * 20 + 6} V{yr} H{xs[1] + 100} V{yb + 8}" class="en-ar en-ar--o" marker-end="url(#en-w-o)"/>')
    o.append(f'<text x="{(xs[1] + xs[3]) / 2 + 60}" y="{yr - 8}" text-anchor="middle" class="en-s en-s--o">3 of its programs join the {E(t)} for the next model</text>')
    o.append(_legend(0, yr + 34, t))
    H = yr + 70
    return f'<svg class="en-svg en-wide" viewBox="0 0 {W} {H}" role="img" aria-label="How a new model enters the board">{"".join(o)}</svg>'


def e2(t: str) -> str:
    W, bw, bh = 1000, 260, 62
    xl, xr = 0, 470
    ys = [10, 130, 330, 470]
    o = [_defs("w")]
    o.append(f'<text x="{xl}" y="0" class="en-k">THE NEW MODEL</text><text x="{xr}" y="0" class="en-k">WHAT IT PLAYS</text>')
    for y, (n, ti, sub) in zip(ys, STEPS):
        o.append(_box(xl, y + 6, bw, bh, n, ti, sub))
    for a, b in zip(ys, ys[1:]):
        o.append(f'<path d="M{bw / 2} {a + bh + 10} V{b - 2}" class="en-ar" marker-end="url(#en-w-g)"/>')
    lad, yb = _ladder(xr + 60, ys[1] + 10, 160, t, "w", seed=False)
    o.append(lad)
    for i in (2, 4):   # seeding matches as links between the lanes
        yy = ys[1] + 10 + i * 22 + 6
        o.append(f'<path d="M{bw + 4} {ys[1] + 37} C {bw + 100} {ys[1] + 37}, {xr - 20} {yy}, {xr + 56} {yy}" class="en-link"/>'
                 f'<circle cx="{xr + 56}" cy="{yy}" r="4" class="en-hit"/>')
    ye = ys[1] + 10 + 3 * 22 + 6
    o.append(f'<path d="M{xr + 224} {ye} l10 -6 v12 z" class="en-est"/><text x="{xr + 238}" y="{ye + 5}" class="en-s en-s--o">estimated level</text>')
    # official matches: links to the board models nearest the estimate
    xa, wa, ya = xr, 460, ys[2] + 50
    xs = [0.06, 0.18, 0.31, 0.44, 0.55, 0.66, 0.80, 0.93]
    near = sorted(range(len(xs)), key=lambda i: abs(xs[i] - 0.5))[:3]
    o.append(f'<text x="{xa}" y="{ya + 46}" class="en-h2">Board models by rating</text>'
             f'<line x1="{xa}" x2="{xa + wa}" y1="{ya}" y2="{ya}" class="en-axis"/>'
             f'<text x="{xa}" y="{ya + 22}" class="en-s">lower</text><text x="{xa + wa}" y="{ya + 22}" text-anchor="end" class="en-s">higher</text>')
    for i, f in enumerate(xs):
        o.append(f'<circle cx="{xa + f * wa:.1f}" cy="{ya}" r="6" class="{"en-opp" if i in near else "en-dot"}"/>')
        if i in near:
            o.append(f'<path d="M{bw + 4} {ys[2] + 37} C {bw + 120} {ys[2] + 37}, {xa + f * wa:.1f} {ya - 60}, {xa + f * wa:.1f} {ya - 9}" class="en-link"/>')
    o.append(f'<path d="M{xa + 0.5 * wa} {ya + 10} l-6 10 h12 z" class="en-est"/>')
    o.append(_board(xr, ys[3] + 16, 300))
    yr = ys[3] + 140
    o.append(f'<path d="M{xr + 310} {ys[3] + 70} H{W - 10} V{ys[1] + 60} H{xr + 236}" class="en-ar en-ar--o" marker-end="url(#en-w-o)"/>')
    o.append(f'<text x="{W - 16}" y="{ys[2] + 140}" text-anchor="end" class="en-s en-s--o">3 of its programs join the {E(t)}</text>')
    o.append(_legend(0, yr, t))
    H = yr + 40
    return f'<svg class="en-svg en-wide" viewBox="0 0 {W} {H}" role="img" aria-label="How a new model enters the board">{"".join(o)}</svg>'


def entry_fig(site=None) -> str:
    v, t = choice(site), term(site)
    if v in ("e4", "e4a"):   # the second-round E4 (src/entryfig4.py): static cards or the animated stages
        import entryfig4  # noqa: PLC0415
        return entryfig4.figure(v)
    if v == "e3":
        return entry_fig3(site)
    wide = e1(t) if v == "e1" else e2(t)
    return f'<figure class="en-fig">{wide}{_tall(t)}<figcaption>{E(caption(t))}</figcaption></figure>'


# ---------------------------------------------------------------- E3 (Chi 12-03): one shared strength axis
# Protocol facts (docs/OPEN_RANKING_PROTOCOL.md v1.5, release/v1.0.1): seeding = 2 LIVE matches, the newcomer's agent
# from a fresh workspace against stored programs (4.2 items 1-3); OFFLINE games: each seeding program, without model
# access, plays the stored programs nearest its predicted level, about 12 games each (4.2 item 4, section 1); the seed
# level is fitted from both and mapped onto the board (4.2 items 5-6); it only picks the opponents (4.3); official matches
# are LIVE model-versus-model matches, each against the board model with the most expected information, a neighbour
# first (4.3); the board rating is fitted on official matches only (section 1 "Official ranks come only from
# model-versus-model matches"; 4.4; 8.6 "ladder results never enter a rating"); confirmation clauses 4.5; after
# confirmation 3 of its programs join the pool (8.2, 8.5 item 1).
LIB = [0.05, 0.12, 0.18, 0.26, 0.31, 0.38, 0.45, 0.52, 0.58, 0.66, 0.72, 0.80, 0.87, 0.94]
BOARD = [(0.10, 0.07), (0.24, 0.06), (0.36, 0.05), (0.49, 0.06), (0.61, 0.05), (0.74, 0.06), (0.88, 0.07)]
EST = 0.55


def caption3(t: str) -> str:
    t = "program library" if t == "library" else t
    return (f"Live matches: the new model's agent prepares and plays, from a fresh workspace. Offline games: stored programs "
            f"replayed without the model. Step 1: 2 live seeding matches against programs from the {t}, then about 12 offline "
            f"games for each of its two seeding programs against the stored programs nearest its level, give a first estimate. "
            f"Step 2: official live matches, each against the board model that tells most about it, a neighbour first. "
            f"Step 3: it is confirmed when its 95 % interval is narrow enough, when no opponent would tell more, when it has met "
            f"every board model, or after 12 matches. Only official matches enter the board rating; the estimate only picks "
            f"the opponents. Then 3 of its programs join the {t}. Schematic: positions are not data.")


def e3(t: str, phone: bool = False) -> str:
    ns = "p" if phone else "w"
    T = "program library" if t == "library" else t
    if phone:
        W, x0, x1 = 360, 10, 350
        ya, yl, yn, yb, yr = 18, 88, 160, 300, 392
    else:
        W, x0, x1 = 1000, 230, 990
        ya, yl, yn, yb, yr = 22, 92, 160, 262, 352
    X = lambda f: x0 + f * (x1 - x0)  # noqa: E731
    o = [_defs(ns)]
    lab = lambda x, y, s, cls="en-s", a="start": o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" class="{cls}">{E(s)}</text>')  # noqa: E731

    def beat(x, y, k):
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" class="en-num"/><text x="{x:.1f}" y="{y + 4.5:.1f}" text-anchor="middle" class="en-numt">{k}</text>')
    # the shared axis
    o.append(f'<line x1="{x0}" x2="{x1}" y1="{ya}" y2="{ya}" class="en-axis" marker-end="url(#en-{ns}-g)"/>')
    lab(x0, ya - 8, "weaker"); lab(x1, ya - 8, "stronger", a="end")
    if not phone:
        lab(0, ya + 4, "Strength", "en-h2")
    # row 1: the program library
    if phone:
        lab(x0, yl - 22, f"Program {t}: stored programs" if t == "library" else f"The {t}: stored programs", "en-h2")
    else:
        lab(0, yl - 2, f"Program {t}" if t == "library" else f"The {t}", "en-h2")
        lab(0, yl + 16, "programs from earlier matches")
    for f in LIB:
        o.append(f'<rect x="{X(f) - 3:.1f}" y="{yl - 10}" width="6" height="20" rx="2" class="en-rung"/>')
    # step 1: the new model, 2 live matches against library programs, offline games, first estimate with a wide band
    nx = X(EST)
    seeds = [0.45, 0.66]
    for f in seeds:
        o.append(f'<path d="M{nx:.1f} {yn - 8} L{X(f):.1f} {yl + 12}" class="en-live"/>')
    for f in (0.38, 0.52, 0.58, 0.72):   # offline games of the seeding programs against nearby stored programs
        o.append(f'<path d="M{nx:.1f} {yn - 8} L{X(f):.1f} {yl + 12}" class="en-off"/>')
    o.append(f'<rect x="{X(EST - 0.16):.1f}" y="{yn - 6}" width="{X(EST + 0.16) - X(EST - 0.16):.1f}" height="12" rx="6" class="en-band"/>')
    o.append(f'<circle cx="{nx:.1f}" cy="{yn}" r="8" class="en-new"/>')
    if phone:
        beat(14, yn, 1); lab(30, yn + 30, "2 live matches + offline games", "en-s en-s--b")
        lab(X(EST + 0.17), yn + 4, "first estimate", "en-s en-s--o")
    else:
        beat(0 + 11, yn, 1); lab(28, yn - 4, "2 live matches", "en-s en-s--b"); lab(28, yn + 14, "+ offline games refine")
        lab(X(EST + 0.17) + 6, yn + 5, "first estimate", "en-s en-s--o")
    # row 2: board models with their intervals; the closest to the estimate are the official opponents
    if phone:
        lab(x0, yb - 34, "Board models: rating, interval", "en-h2")
    else:
        lab(0, yb + 4, "Board models", "en-h2"); lab(0, yb + 22, "rating with its interval")
    near = sorted(range(len(BOARD)), key=lambda i: abs(BOARD[i][0] - EST))[:3]
    for i, (f, hw) in enumerate(BOARD):
        y = yb + (-9 if i % 2 else 9)
        o.append(f'<rect x="{X(f - hw):.1f}" y="{y - 4}" width="{X(f + hw) - X(f - hw):.1f}" height="8" rx="4" class="en-ci"/>'
                 f'<circle cx="{X(f):.1f}" cy="{y}" r="6" class="{"en-opp" if i in near else "en-dot"}"/>')
    # step 2: down from the estimate to the nearest board models, live official matches
    o.append(f'<line x1="{nx:.1f}" x2="{nx:.1f}" y1="{yn + 10}" y2="{yb - 22}" class="en-guide"/>')
    for i in near:
        f = BOARD[i][0]
        y = yb + (-9 if i % 2 else 9)
        o.append(f'<path d="M{nx:.1f} {yb - 22} Q {(nx + X(f)) / 2:.1f} {yb - 30} {X(f):.1f} {y - 8}" class="en-live"/>')
    if phone:
        beat(14, yb - 84, 2); lab(30, yb - 79, "live matches v closest models", "en-s en-s--b")
    else:
        beat(nx + 26, (yn + yb) / 2 - 4, 2)
        lab(nx + 44, (yn + yb) / 2 - 8, "official matches v closest models", "en-s en-s--b")
        lab(nx + 44, (yn + yb) / 2 + 10, "they tell most about it")
    # step 3: on the board once the interval is narrow; its rating from official matches only
    o.append(f'<rect x="{X(EST - 0.05):.1f}" y="{yr - 5}" width="{X(EST + 0.05) - X(EST - 0.05):.1f}" height="10" rx="5" class="en-ci-new"/>'
             f'<circle cx="{nx:.1f}" cy="{yr}" r="7" class="en-new"/>')
    o.append(f'<line x1="{nx:.1f}" x2="{nx:.1f}" y1="{yb + 20}" y2="{yr - 12}" class="en-guide"/>')
    if phone:
        beat(14, yr, 3); lab(30, yr - 16, "on the board: official results only", "en-s")
    else:
        beat(nx + 26, yr, 3); lab(nx + 44, yr - 3, "on the board, interval narrow", "en-s en-s--b"); lab(nx + 44, yr + 15, "rating from official matches only")
        lab(0, yr + 4, "The new row", "en-h2")
    # return: 3 programs join the library
    xr = X(0.985) if not phone else X(0.97)
    yret = yr + (34 if not phone else 46)
    o.append(f'<path d="M{nx:.1f} {yr + 10} V{yret} H{xr:.1f} V{yl + 14}" class="en-ar en-ar--o" marker-end="url(#en-{ns}-o)"/>')
    lab(xr - 8, yret + 20, f"3 programs join the {T}", "en-s en-s--o", "end")
    # legend
    y = yr + (84 if not phone else 100)
    items = [("en-new", "the new model"), ("en-rung", "stored program"), ("en-dot", "board model"), ("en-opp", "official opponent"),
             ("en-live", "live match"), ("en-off", "offline game"), ("en-band", "estimate, its uncertainty")]
    cols, dx = (2, 175) if phone else (4, 230)
    for k, (c, s) in enumerate(items):
        lx, ly = (k % cols) * dx, y + (k // cols) * 22
        if c == "en-rung":
            o.append(f'<rect x="{lx + 4}" y="{ly - 13}" width="6" height="14" rx="2" class="en-rung"/>')
        elif c in ("en-live", "en-off"):
            o.append(f'<line x1="{lx}" x2="{lx + 18}" y1="{ly - 5}" y2="{ly - 5}" class="{c}"/>')
        elif c == "en-band":
            o.append(f'<rect x="{lx}" y="{ly - 10}" width="18" height="10" rx="5" class="en-band"/>')
        else:
            o.append(f'<circle cx="{lx + 8}" cy="{ly - 5}" r="6" class="{c}"/>')
        lab(lx + 26, ly, s)
    H = y + ((len(items) + cols - 1) // cols) * 22
    return (f'<svg class="en-svg {"en-tall" if phone else "en-wide"}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="How a new model enters the board, on one strength axis">{"".join(o)}</svg>')


def entry_fig3(site=None) -> str:
    t = term(site)
    return f'<figure class="en-fig">{e3(t)}{e3(t, phone=True)}<figcaption>{E(caption3(t))}</figcaption></figure>'


# ---------------------------------------------------------------- E4 (Chi 12-03): a storyboard of four panels
# The same facts as E3 (Open Ranking Protocol v1.5 on release/v1.0.1): 4.1 entry with a pinned version (9.1); 4.2 seeding
# (Appendix A "Seeding matches": 2, the first from the external index, the second by bisection from the first result;
# "Offline games per seeding program": about 12); 4.3 official matches against the board models that tell most, a
# neighbour first; 4.4 rating from official matches only; 4.5 confirmation (Appendix A "Status: minimum / width / cap":
# 4 / 1.15 x board median / 12); 8.2 and 8.5: after confirmation 3 of its programs join the pool. The parameters are the
# current settings (Chi 12-03: "k seeding matches, k = 2 here"; "at most 12 here").
K_SEED, CAP, JOIN = 2, 12, 3
CAPTION4 = ("A model enters through k seeding matches against stored programs (k = 2 here), then plays the board models "
            "nearest its level until its rating is confirmed.")


def _wrap(s: str, n: int) -> list:
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    return out + ([cur] if cur else [])


def _panel(o, x, y, w, h, n, title, result, pic, nchar):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" class="e4-box"/>'
             f'<circle cx="{x + 26}" cy="{y + 30}" r="14" class="en-num"/>'
             f'<text x="{x + 26}" y="{y + 35.5}" text-anchor="middle" class="e4-numt">{n}</text>'
             f'<text x="{x + 50}" y="{y + 37}" class="e4-h">{E(title)}</text>')
    pic(o, x, y, w)
    for i, line in enumerate(_wrap(result, nchar)):
        o.append(f'<text x="{x + 18}" y="{y + 290 + i * 21}" class="e4-r">{E(line)}</text>')


def _axis4(o, x, y, w, ya):
    o.append(f'<line x1="{x + 18}" x2="{x + w - 18}" y1="{y + ya}" y2="{y + ya}" class="e4-axis"/>'
             f'<text x="{x + 18}" y="{y + ya + 18}" class="e4-s">weaker</text>'
             f'<text x="{x + w - 18}" y="{y + ya + 18}" text-anchor="end" class="e4-s">stronger →</text>')


def _p1(o, x, y, w):
    cx, cy = x + 44, y + 150
    o.append(f'<circle cx="{cx}" cy="{cy}" r="11" class="en-new"/>'
             f'<text x="{cx}" y="{cy + 32}" text-anchor="middle" class="e4-s e4-s--a">new model</text>')
    tags = ["model", "reasoning effort", "harness"]
    bx = cx + 64
    o.append(f'<path d="M{bx - 6} {cy - 46} Q{bx - 14} {cy - 46} {bx - 14} {cy - 36} V{cy + 36} Q{bx - 14} {cy + 46} {bx - 6} {cy + 46}" class="e4-brace"/>')
    for i, t in enumerate(tags):
        ty = cy - 40 + i * 30
        o.append(f'<rect x="{bx}" y="{ty}" width="{len(t) * 7.4 + 22:.0f}" height="24" rx="12" class="e4-tag"/>'
                 f'<text x="{bx + 11}" y="{ty + 16.5}" class="e4-s e4-s--fg">{E(t)}</text>')


LIB4 = [0.06, 0.2, 0.34, 0.48, 0.62, 0.76, 0.92]
EST4 = 0.55


def _p2(o, x, y, w, ns):
    X = lambda f: x + 24 + f * (w - 48)  # noqa: E731
    o.append(f'<text x="{x + 50}" y="{y + 58}" class="e4-s">k = {K_SEED} here: match a, then b</text>'
             f'<text x="{x + 18}" y="{y + 82}" class="e4-s e4-s--fg">program library: stored programs</text>')
    for f in LIB4:
        o.append(f'<rect x="{X(f) - 3.5:.1f}" y="{y + 92}" width="7" height="22" rx="2" class="en-rung"/>')
    nx, ny = X(EST4), y + 158
    o.append(f'<rect x="{X(EST4 - 0.22):.1f}" y="{ny - 7}" width="{X(EST4 + 0.22) - X(EST4 - 0.22):.1f}" height="14" rx="7" class="en-band"/>')
    for f, k in ((0.48, "a"), (0.76, "b")):
        o.append(f'<path d="M{nx:.1f} {ny - 10} L{X(f):.1f} {y + 116}" class="e4-live"/>'
                 f'<text x="{(nx + X(f)) / 2 + (-12 if k == "a" else 9):.1f}" y="{(ny + y + 116) / 2 + 2:.1f}" text-anchor="middle" class="e4-s e4-s--b">{k}</text>')
    o.append(f'<circle cx="{nx:.1f}" cy="{ny}" r="10" class="en-new"/>'
             f'<text x="{nx:.1f}" y="{ny + 28}" text-anchor="middle" class="e4-s e4-s--o">first estimate</text>'
             f'<text x="{x + 18}" y="{y + 214}" class="e4-n">+ offline games of its {K_SEED} programs</text>')
    _axis4(o, x, y, w, 232)


BOARD4 = [(0.1, 0.07), (0.3, 0.06), (0.5, 0.06), (0.66, 0.05), (0.86, 0.07)]


def _p3(o, x, y, w, ns):
    X = lambda f: x + 24 + f * (w - 48)  # noqa: E731
    # the loop: repeat until the interval is narrow
    lx, ly = x + 30, y + 74
    o.append(f'<path d="M{lx + 8} {ly - 7} A8 8 0 1 0 {lx + 8.5} {ly + 4}" class="e4-loop" marker-end="url(#e4-{ns}-o)"/>'
             f'<text x="{lx + 22}" y="{ly + 1}" class="e4-s e4-s--fg">repeat until its interval is narrow</text>'
             f'<text x="{lx + 22}" y="{ly + 20}" class="e4-s">(at most {CAP} matches here)</text>')
    nx, ny = X(EST4), y + 128
    near = [1, 2, 3]
    by = y + 196
    for i in near:
        o.append(f'<path d="M{nx:.1f} {ny + 9} L{X(BOARD4[i][0]):.1f} {by - 9}" class="e4-live"/>')
    o.append(f'<rect x="{X(EST4 - 0.22):.1f}" y="{ny - 7}" width="{X(EST4 + 0.22) - X(EST4 - 0.22):.1f}" height="14" rx="7" class="en-band"/>'
             f'<circle cx="{nx:.1f}" cy="{ny}" r="10" class="en-new"/>')
    for i, (f, hw) in enumerate(BOARD4):
        o.append(f'<rect x="{X(f - hw):.1f}" y="{by - 4}" width="{X(f + hw) - X(f - hw):.1f}" height="8" rx="4" class="en-ci"/>'
                 f'<circle cx="{X(f):.1f}" cy="{by}" r="7" class="{"en-opp" if i in near else "en-dot"}"/>')
    o.append(f'<text x="{x + 18}" y="{by + 26}" class="e4-s e4-s--fg">board models, the nearest ringed</text>')
    _axis4(o, x, y, w, 232)


def _p4(o, x, y, w, ns):
    rows = [(1, 0.86, 0.05, False), (2, 0.74, 0.05, False), (3, 0.62, 0.06, True), (4, 0.5, 0.05, False), (5, 0.36, 0.06, False)]
    x0, x1 = x + 52, x + w - 22
    X = lambda f: x0 + f * (x1 - x0)  # noqa: E731
    for k, (r, v, hw, new) in enumerate(rows):
        yy = y + 76 + k * 32
        cls = "e4-bar e4-bar--a" if new else "e4-bar"
        if new:
            o.append(f'<rect x="{x + 12}" y="{yy - 14}" width="{w - 24}" height="28" rx="8" class="e4-hl"/>')
        o.append(f'<text x="{x + 24}" y="{yy + 5}" class="e4-s{" e4-s--a" if new else ""}">{r}</text>'
                 f'<rect x="{x0}" y="{yy - 5}" width="{X(v) - x0:.1f}" height="10" rx="3" class="{cls}"/>'
                 f'<line x1="{X(v - hw):.1f}" x2="{X(v + hw):.1f}" y1="{yy}" y2="{yy}" class="e4-int{" e4-int--a" if new else ""}"/>')
        if new:
            o.append(f'<circle cx="{X(v):.1f}" cy="{yy}" r="8" class="en-new"/>')
    o.append(f'<text x="{x + 18}" y="{y + 246}" class="e4-s">rating with its interval</text>')


def e4(t: str, phone: bool = False) -> str:
    ns = "p" if phone else "w"
    T = "program library" if t == "library" else t
    o = [f'<defs><marker id="e4-{ns}-g" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
         f'<path d="M1 1 L9 5 L1 9 Z" class="e4-mk"/></marker>'
         f'<marker id="e4-{ns}-o" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
         f'<path d="M1 1 L9 5 L1 9 Z" class="e4-mk e4-mk--o"/></marker></defs>']
    titles = ["A new model enters", f"Seeding: k live matches", "Official matches", "On the board"]
    results = ["One pinned version: model, effort, harness.",
               "A first estimate of its strength.",
               "Live, model against model: only these matches count for the rating.",
               "Ranked with its interval."]
    pics = [lambda o_, x, y, w: _p1(o_, x, y, w), lambda o_, x, y, w: _p2(o_, x, y, w, ns),
            lambda o_, x, y, w: _p3(o_, x, y, w, ns), lambda o_, x, y, w: _p4(o_, x, y, w, ns)]
    if phone:
        W, w, h, gap, x = 360, 320, 335, 46, 6
        ys = [4 + i * (h + gap) for i in range(4)]
        for i in range(4):
            _panel(o, x, ys[i], w, h, i + 1, titles[i], results[i], pics[i], 36)
            if i < 3:
                o.append(f'<line x1="{x + w / 2}" x2="{x + w / 2}" y1="{ys[i] + h + 6}" y2="{ys[i + 1] - 6}" class="e4-ar" marker-end="url(#e4-{ns}-g)"/>')
        # return: from panel 4 up the right margin into panel 2's library
        xr, y4 = W - 10, ys[3] + h / 2
        o.append(f'<path d="M{x + w} {y4} H{xr} V{ys[1] + 100} H{x + w + 4}" class="e4-ret" marker-end="url(#e4-{ns}-o)"/>')
        yb = ys[3] + h + 26
        for i, line in enumerate(_wrap(f"↑ {JOIN} of its programs join the {T} for the next model.", 44)):
            o.append(f'<text x="{x}" y="{yb + i * 20}" class="e4-s e4-s--o">{E(line)}</text>')
        H = yb + 30
    else:
        W, w, h, gap = 1200, 270, 360, 40
        xs = [i * (w + gap) for i in range(4)]
        y = 4
        for i in range(4):
            _panel(o, xs[i], y, w, h, i + 1, titles[i], results[i], pics[i], 30)
            if i < 3:
                o.append(f'<line x1="{xs[i] + w + 6}" x2="{xs[i + 1] - 6}" y1="{y + h / 2}" y2="{y + h / 2}" class="e4-ar" marker-end="url(#e4-{ns}-g)"/>')
        yr = y + h + 34
        x4, x2 = xs[3] + w / 2, xs[1] + w / 2
        o.append(f'<path d="M{x4} {y + h + 2} V{yr} H{x2} V{y + h + 8}" class="e4-ret" marker-end="url(#e4-{ns}-o)"/>')
        o.append(f'<rect x="{(x4 + x2) / 2 - 250}" y="{yr - 12}" width="500" height="24" class="e4-retbg"/>'
                 f'<text x="{(x4 + x2) / 2}" y="{yr + 5}" text-anchor="middle" class="e4-s e4-s--o">{JOIN} of its programs join the {E(T)} for the next model</text>')
        H = yr + 18
    # the seeding count as the current setting, once
    return (f'<svg class="en-svg e4 {"en-tall" if phone else "en-wide"}" viewBox="0 0 {W} {H}" role="img" '
            f'aria-label="How a new model enters the board, in four steps">{"".join(o)}</svg>')


def entry_fig4(site=None) -> str:
    t = term(site)
    return (f'<figure class="en-fig en-fig--e4">{e4(t)}{e4(t, phone=True)}'
            f'<figcaption>{E(CAPTION4)}</figcaption></figure>')
