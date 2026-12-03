"""How a new model enters the board (Chi 12-03): the loop of the 11-21 group-meeting figure (meeting/assets/2026-11-21/
entry_flow.en.svg) redrawn in the site's style, with the terms and numbers of the Open Ranking Protocol v1.5
(docs/OPEN_RANKING_PROTOCOL.md: the ladder of frozen programs, 2 seeding matches, about 4 official Episodic matches,
confirmation clauses, 3 rungs per confirmed model). Two layouts in one figure: wide (760 x 430) and stacked for phones.
entry_cost(): the meeting's companion chart (entry_cost.en.svg), behind site.json entry_cost_chart / EO_ENTRY_COST."""
from __future__ import annotations

from layout import E

STATIONS = [  # (title, line, accent) in loop order
    ("1  A new model arrives", "registered with its harness", "b"),
    ("2  Two seeding matches", "v frozen programs on the ladder", "b"),
    ("3  Official Episodic matches", "about four, v models near its level", "b"),
    ("4  Board updated", "live on this page once confirmed", "o"),
    ("5  Programs join the ladder", "three of its programs as rungs", "b"),
    ("6  The ladder grows", "covers more levels", "o"),
]


def _box(x, y, w, h, title, line, acc, tcls="el-h"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="el-box el-box--{acc}"/>'
            f'<text x="{x + w / 2:.0f}" y="{y + 28}" text-anchor="middle" class="{tcls} el-{acc}">{E(title)}</text>'
            f'<text x="{x + w / 2:.0f}" y="{y + 50}" text-anchor="middle" class="el-s">{E(line)}</text>')


def _arrow(x1, y1, x2, y2, cls="el-ar", ns="w"):
    return f'<path d="M{x1} {y1} L{x2} {y2}" class="{cls}" marker-end="url(#el-{ns}-{"o" if "--o" in cls else "b"})"/>'


def _objects(lx, ly, bx, by):
    """The two things the loop feeds: the ladder (rungs, +1) and the leaderboard (a small window with rows, one new)."""
    rungs = "".join(f'<rect x="{lx + 8 - 2 * i}" y="{ly + 16 * i}" width="{70 + 4 * i}" height="12" rx="3" class="el-rung{" el-rung--new" if i == 0 else ""}"/>'
                    for i in range(5))
    lad = (rungs + f'<text x="{lx + 86}" y="{ly + 10}" class="el-h el-o">+3</text>'
           f'<text x="{lx + 43}" y="{ly + 104}" text-anchor="middle" class="el-h">The ladder</text>'
           f'<text x="{lx + 43}" y="{ly + 122}" text-anchor="middle" class="el-s">grows with every model</text>')
    rows = "".join(f'<rect x="{bx + 12}" y="{by + 24 + 15 * i}" width="{110 - 14 * i}" height="9" rx="2" class="el-row{" el-row--new" if i == 2 else ""}"/>'
                   for i in range(5))
    board = (f'<rect x="{bx}" y="{by}" width="150" height="100" rx="6" class="el-win"/>'
             f'<rect x="{bx}" y="{by}" width="150" height="15" rx="6" class="el-winbar"/>' + rows
             + f'<text x="{bx + 116}" y="{by + 63}" class="el-s el-o">new</text>'
             f'<text x="{bx + 75}" y="{by + 122}" text-anchor="middle" class="el-h">The leaderboard</text>'
             f'<text x="{bx + 75}" y="{by + 140}" text-anchor="middle" class="el-s">updates with every model</text>')
    return lad + board


def _defs(ns):   # marker ids per layout: the hidden layout's markers would not draw in the shown one
    return ('<defs>' + "".join(
        f'<marker id="el-{ns}-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
        f'<path d="M1 1 L9 5 L1 9" class="el-mk el-mk--{k}"/></marker>' for k in ("b", "o")) + '</defs>')


def _wide():
    W, H, bw, bh = 760, 446, 214, 66
    xs, yt, yb = (22, 273, 524), 20, 346
    out = [_defs("w")]
    top, bot = STATIONS[:3], STATIONS[3:][::-1]   # bottom row reads right to left: 4 at the right, 6 at the left
    for x, (t, l, a) in zip(xs, top):
        out.append(_box(x, yt, bw, bh, t, l, a))
    for x, (t, l, a) in zip(xs, bot):
        out.append(_box(x, yb, bw, bh, t, l, a))
    out += [_arrow(240, yt + 33, 266, yt + 33), _arrow(491, yt + 33, 517, yt + 33), _arrow(631, yt + bh + 4, 631, yb - 7),
            _arrow(520, yb + 33, 494, yb + 33), _arrow(269, yb + 33, 243, yb + 33),
            _arrow(129, yb - 4, 129, yt + bh + 7, "el-ar el-ar--o")]
    out.append('<text x="141" y="214" class="el-h el-o">next new model</text>')
    out.append(_objects(282, 126, 440, 116))
    out.append(f'<text x="{W / 2:.0f}" y="{H - 8}" text-anchor="middle" class="el-s">more rungs to place the next model against</text>')
    return (f'<svg class="el-svg el-wide" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="How a new model enters: a loop">{"".join(out)}</svg>')


def _tall():
    W, bw, bh, x = 360, 300, 66, 30
    out = [_defs("t")]
    y = 8
    for k, (t, l, a) in enumerate(STATIONS):
        out.append(_box(x, y, bw, bh, t, l, a))
        if k < 5:
            out.append(_arrow(x + bw / 2, y + bh + 3, x + bw / 2, y + bh + 25, ns="t"))
        y += bh + 30
        if k == 4:
            y += 0
    yo = y + 6
    out.append(_objects(48, yo, 190, yo - 6))
    yl = yo + 166
    out.append(f'<path d="M{x} {y - 30 - bh / 2:.0f} H{x - 22} V{8 + bh / 2:.0f} H{x - 4}" class="el-ar el-ar--o" marker-end="url(#el-t-o)"/>')
    out.append(f'<text x="{W / 2:.0f}" y="{yl}" text-anchor="middle" class="el-s">then the next new model: more rungs to place it against</text>')
    H = yl + 8
    return (f'<svg class="el-svg el-tall" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="How a new model enters: a loop">{"".join(out)}</svg>')


CAPTION = ("A new model plays two seeding matches against frozen programs on the ladder, then official Episodic matches "
           "(about four) against the board models that tell most about it. It is confirmed when its interval is narrow "
           "enough, when no opponent would tell more, or after twelve matches; its three programs then join the ladder.")


def entry_loop() -> str:
    return (f'<figure class="el-fig">{_wide()}{_tall()}<figcaption>{E(CAPTION)}</figcaption></figure>')


# ---------------------------------------------------------------- the companion chart (meeting entry_cost.en.svg)
COST = {"n": (7, 20, 50), "old": (6, 19, 49), "new_model": (6.2, 12.7, 14), "board": (4.2, 10.7, 12)}


def entry_cost() -> str:
    """Live matches for a new model, one match with every model v this procedure; two panels as in the meeting figure."""
    W, H, L, R, T, B = 720, 332, 46, 16, 44, 80
    pw = (W - L - R - 40) / 2
    out = []
    for p, (title, key) in enumerate((("the new model plays", "new_model"), ("the board models play", "board"))):
        x0 = L + p * (pw + 40)
        X = lambda n, x0=x0: x0 + (n - 0) / 55 * pw  # noqa: E731
        Y = lambda v: T + (1 - v / 50) * (H - T - B)  # noqa: E731
        out.append(f'<text x="{x0}" y="20" class="el-h">{E(title)}</text>')
        for v in (0, 10, 20, 30, 40, 50):
            out.append(f'<line x1="{x0}" x2="{x0 + pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="ec-g"/>'
                       f'<text x="{x0 - 10}" y="{Y(v) + 4:.1f}" text-anchor="end" class="el-s">{v}</text>')
        for n in COST["n"]:
            out.append(f'<text x="{X(n):.1f}" y="{H - B + 18}" text-anchor="middle" class="el-s">{n}</text>')
        for series, cls in (("old", "ec-old"), (key, "ec-new")):
            pts = [(X(n), Y(v)) for n, v in zip(COST["n"], COST[series])]
            out.append('<path d="M' + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" class="{cls}"/>')
            for i, ((a, b), v) in enumerate(zip(pts, COST[series])):
                big = series != "old" and i == 0   # the measured back-test point
                old = series == "old"   # old-way values above left of their dot, this procedure's below right
                out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{6 if big else 3.5}" class="{cls}-d{" ec-meas" if big else ""}"/>'
                           f'<text x="{a + (-9 if old else 10):.1f}" y="{b + (-9 if old else 18):.1f}" text-anchor="{"end" if old else "start"}" class="el-s {cls}-t">{v:g}</text>')
        out.append(f'<text x="{x0 + pw / 2:.0f}" y="{H - B + 36}" text-anchor="middle" class="el-s">models on the board, the new one included</text>')
    leg = ('<g class="ec-leg">'
           f'<line x1="{L}" x2="{L + 22}" y1="{H - 8}" y2="{H - 8}" class="ec-old"/><text x="{L + 32}" y="{H - 4}" class="el-s">one match with every model</text>'
           f'<line x1="{L + 230}" x2="{L + 252}" y1="{H - 8}" y2="{H - 8}" class="ec-new"/><text x="{L + 262}" y="{H - 4}" class="el-s">this procedure (new model: incl. 2 seeding)</text>'
           '</g>')
    svg = (f'<svg class="el-svg ec-svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="Live matches for a new model: one match with every model v this procedure">{"".join(out)}{leg}</svg>')
    cap = ("Live matches per sport for a new model: one match with every model v this procedure. Large dot: measured "
           "back-test with 7 models on the board; the others are simulated, 150 boards per size; at most 12 Episodic matches.")
    return f'<figure class="el-fig ec-fig">{svg}<figcaption>{E(cap)}</figcaption></figure>'
