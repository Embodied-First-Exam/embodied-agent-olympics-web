"""The Platform page: what a match is on this platform, what the robots are, how the framework is put together, how it
stays fast and reproducible, and how to take part. Built by SITEPLATFORM (11-26), reworked by SITEPLAT2 (11-27, Chi's
review): every section has the same pattern (heading, one-sentence claim, one figure, a short list, details folded),
and every figure is drawn here in the site's style (inline SVG or HTML, theme tokens only) with a phone variant where
its text would be too small at 390 px.

Order (Chi 12-03): 1 Real time with the native C path as its sub-block, 2 Real robots (real limits, direct body
control), 3 What a program sees, 4 Framework (seven
pieces in the flow of a match), 5 When a match is void (limits, reproducibility), 6 Take part.

site.json platform_page (EO_PLATFORM_PAGE) = true | false: build the page and the home pointers (#architecture, the
closing #framework section, the glance row's links). platform_nav (EO_PLATFORM_NAV) = "" | "1": also a nav item.
Links into the code repository's docs appear only once site.json links.code is set and not in links_pending.

Sources (every sentence; claim -> source table: olympiad_review/handoff/siteplat2_1127.md and the stills page
platform1127): the paper (sec/3_benchmark.tex, 9_app_platform.tex, 9_app_principles.tex, 9_app_timing.tex,
9_app_obsfig.tex), the v1.0.1 release docs (README.md, CHANGELOG.md 0.5.41, docs/RELEASES.md, ARCHITECTURE.md,
STANDARDS.md, SEEDS.md, ENV.md, bodies/README.md, bodies/*/body.toml, core/native/build.py, sports/soccer_ssl/
sim/vision.py, the Engineer task briefs tasks/*/instruction.md) and the v1.0.1 pull request's proofs.
"""
from __future__ import annotations

import os

from layout import E, Site, icon, page

PATH = "platform/"
ANCHORS = {"time": "realtime", "limits": "realistic-robot-limits", "control": "control", "sees": "realistic-sensors", "rules": "real-sport-rules"}  # home glance row -> sections


def on(site: Site) -> bool:
    v = os.environ.get("EO_PLATFORM_PAGE")
    if v is not None:
        return v.strip().lower() in ("1", "true", "on", "yes")
    return bool(site.cfg.get("platform_page"))


def nav_on(site: Site) -> bool:
    v = os.environ.get("EO_PLATFORM_NAV", str(site.cfg.get("platform_nav") or ""))
    return on(site) and v.strip().lower() in ("1", "true", "on", "yes")


def anchor(site: Site, key: str) -> str:
    """URL of a Platform section for the home glance row ("time" | "limits" | "control"); empty when the page is off."""
    return site.url(f"{PATH}#{ANCHORS[key]}") if on(site) and key in ANCHORS else ""


def pointer(site: Site, where: str) -> str:
    """A one-line pointer for the home page: where = "arch" (under the architecture diagram) or "close" (a button in
    the closing framework section)."""
    if not on(site):
        return ""
    if where == "close":
        return f'<a class="btn btn--ghost" href="{site.url(PATH)}">How the platform works →</a>'
    from layout import jump_link  # noqa: PLC0415
    return f'<p class="fw-ptr pt-ptr">{jump_link(site.url(PATH), "How matches keep real time, and the framework behind them")}</p>'


def doc_link(site: Site, doc: str, label: str) -> str:
    """A link to a file of the code repository's docs; empty while the repository is not public."""
    links, pending = site.cfg.get("links") or {}, site.cfg.get("links_pending") or {}
    href = links.get("code")
    if not href or "code" in pending:
        return ""
    return f'<a class="link" href="{E(href.rstrip("/"))}/blob/main/{E(doc)}" target="_blank" rel="noopener">{E(label)} ↗</a>'


def sp(site: Site, sid: str) -> str:
    s = site.sport_by_id.get(sid)
    return f'<a class="pt-sp" href="{site.sport_url(s)}">{E(s["name"])}</a>' if s else E(sid)


def two(wide: str, tall: str, cls: str = "") -> str:
    """A figure with a desktop and a phone drawing (the phone one from 700 px down)."""
    return f'<div class="pt-fig pt-2v {cls}"><div class="pt-wide">{wide}</div><div class="pt-tall">{tall}</div></div>'


def mk(mid: str, col: str) -> str:
    return (f'<marker id="{mid}" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M1.5 1 L8.6 5 L1.5 9" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round"/></marker>')


# ---------------------------------------------------------------- figure 1: the time model (desktop + phone)
def time_svg(phone: bool = False, v: int = 0) -> str:
    """The time model in 3 (phone) or 4 steps (Chi 12-03 cold read): each column is one step of 10 or 20 ms; the World
    applies commands, steps physics, publishes the state and the camera frame, then waits for the wall clock; one camera
    frame captured at step k arrives two steps later (the usual delay; per sport in the fold); program A reads the latest
    state, computes and its command is applied at the next step; program B takes longer than a step, so at the steps it
    misses its robot repeats its last command."""
    if phone:
        W, x0, n = 360, 0, 3
        dx = 120
        yh, yw, yc, ya, yb = 18, 86, 192, 292, 392
        blk = (2, 7, 11, 34, 47, 10)       # apply x, w; physics x, w; publish x, w (offsets inside a step)
        a_len, b_len, hw = 30, 150, 22
    else:
        W, x0, n = 1100, 200, 4
        dx = 225
        yh, yw, yc, ya, yb = 22, 100, 192, 280, 384
        blk = (3, 12, 18, 52, 73, 20)
        a_len, b_len, hw = 64, 290, 28
    bx = [x0 + i * dx for i in range(n + 1)]
    p = f"m{'p' if phone else 'w'}"
    o = []
    pub_end = lambda x: x + blk[4] + blk[5]  # noqa: E731

    def row_label(y, title, sub="", col=None):
        st = f' style="fill:{col}"' if col else ""
        if phone:
            o.append(f'<text x="0" y="{y - 22}" class="t-lab"{st}>{E(title)}'
                     + (f'<tspan class="t-sub" dx="8">{E(sub)}</tspan>' if sub else "") + '</text>')
        else:
            o.append(f'<text x="0" y="{y + 6}" class="t-lab"{st}>{E(title)}</text>'
                     + (f'<text x="0" y="{y + 27}" class="t-sub">{E(sub)}</text>' if sub else ""))

    # columns: one step each, labelled with its length
    for i in range(n):
        x = bx[i]
        o.append(f'<rect x="{x + 1}" y="{yh - 16}" width="{dx - 2}" height="{(yb + 36) - (yh - 16)}" rx="6" class="t-col{" t-col--alt" if i % 2 else ""}"/>')
        o.append(f'<text x="{x + dx / 2}" y="{yh + 2}" text-anchor="middle" class="t-k">step {"k" if i == 0 else f"k+{i}"}'
                 f'<tspan class="t-ms" dx="8">10 or 20 ms</tspan></text>' if not phone else
                 f'<text x="{x + dx / 2}" y="{yh + 2}" text-anchor="middle" class="t-k">{"k" if i == 0 else f"k+{i}"}</text>')
    if phone:
        o.append(f'<text x="{W}" y="{yh + 22}" text-anchor="end" class="t-sub">each step 10 or 20 ms</text>')
    # World
    row_label(yw, "World", "" if phone else "the simulation")
    for i, x in enumerate(bx[:-1]):
        o.append(f'<rect x="{x + blk[0]}" y="{yw - hw / 2}" width="{blk[1]}" height="{hw}" rx="3" class="t-apply"/>'
                 f'<rect x="{x + blk[2]}" y="{yw - hw / 2}" width="{blk[3]}" height="{hw}" rx="3" class="t-phys"/>'
                 f'<rect x="{x + blk[4]}" y="{yw - hw / 2}" width="{blk[5]}" height="{hw}" rx="3" class="t-pub"/>'
                 f'<rect x="{pub_end(x) + 3}" y="{yw - hw / 2}" width="{x + dx - pub_end(x) - 6}" height="{hw}" rx="3" class="t-wait"/>')
    if not phone:
        o.append(f'<text x="{pub_end(bx[0]) + 4}" y="{yw - hw / 2 - 9}" class="t-wt">waits for the wall clock</text>')
    leg = [("t-apply", "apply commands"), ("t-phys", "physics"), ("t-pub", "publish state and frame"), ("t-wait", "wait for the wall clock")]
    if phone:
        lx, ly = [0, 132, 0, 172], [yw + 32, yw + 32, yw + 50, yw + 50]
    else:
        lx, ly = [x0, x0 + 150, x0 + 240, x0 + 440], [yw + 40] * 4
    for (c, t), X, Y in zip(leg, lx, ly):
        o.append(f'<rect x="{X}" y="{Y - 10}" width="11" height="11" rx="2" class="{c}"/><text x="{X + 17}" y="{Y}" class="t-leg">{E(t)}</text>')
    # Camera: one frame, captured at step k, arrives at step k+2
    row_label(yc, "Camera frame")
    fx = bx[0] + blk[4] + blk[5] / 2
    if v != 1:
        o.append(f'<path d="M{fx} {yw + hw / 2 + 2} V{yc - 10}" class="t-drop"/>')
    o.append(f'<rect x="{fx - 8}" y="{yc - 8}" width="16" height="16" rx="3" class="t-frame t-frame--on"/>')
    o.append(f'<path d="M{fx + 10} {yc} H{bx[2] - 6}" class="t-car" marker-end="url(#{p}a)"/>')
    o.append(f'<circle cx="{bx[2]}" cy="{yc}" r="5" class="t-arrive"/>')
    if phone:
        o.append(f'<text x="{fx - 8}" y="{yc + 26}" class="t-amb">captured at k · arrives 2 steps later</text>'
                 f'<text x="{fx - 8}" y="{yc + 42}" class="t-sub">(the delay varies by sport)</text>')
    else:
        o.append(f'<text x="{fx + 14}" y="{yc - 12}" class="t-amb">captured at step k</text>'
                 f'<text x="{bx[2] + 12}" y="{yc + 5}" class="t-amb">arrives 2 steps later<tspan class="t-sub" dx="8">(varies by sport)</tspan></text>')

    def prog(y, col, mk_id, starts_i, length, label, sub, labels):
        """starts_i: the steps whose published state the program reads; each bar runs `length` from the end of that
        publish block; its command is applied at the start of the next step after the bar ends."""
        row_label(y, label, sub, col)
        for j, si in enumerate(starts_i):
            st = pub_end(bx[si])
            o.append(f'<path d="M{st - 4} {yw + hw / 2 + 2} V{y - 14}" class="{"t-sent" if v == 1 else "t-st"}" style="stroke:{col}" marker-end="url(#{mk_id})"/>')
            end = st + length
            eff = next((b for b in bx if b > end), None)
            if eff is None:   # runs past the drawing: fade out at the right edge
                o.append(f'<rect x="{st}" y="{y - 11}" width="{bx[-1] - st}" height="22" rx="4" style="fill:{col}" class="t-bar t-bar--cut"/>')
                continue
            o.append(f'<rect x="{st}" y="{y - 11}" width="{length}" height="22" rx="4" style="fill:{col}" class="t-bar"/>')
            o.append(f'<path d="M{end + 2} {y} H{eff - 7}" style="stroke:{col}" class="t-arr" marker-end="url(#{mk_id})"/>')
            o.append(f'<circle cx="{eff}" cy="{y}" r="5" style="fill:{col}"/>')
            if j == 0 and v != 1:
                for (tx, ty, t, anchor) in labels(st, end, eff, y):
                    o.append(f'<text x="{tx}" y="{ty}" text-anchor="{anchor}" class="t-eff" style="fill:{col}">{E(t)}</text>')

    def a_labels(st, end, eff, y):
        if phone:
            return [(st, y + 28, "compute", "start"), (eff + 8, y + 28, "applied", "start")]
        return [(st - 8, y - 22, "latest state", "end"), (st + length_a / 2, y + 30, "compute time", "middle"),
                (eff + 10, y + 30, "command applied at the next step", "start")]
    length_a = a_len
    prog(ya, "var(--accent)", f"{p}x", list(range(n)), a_len, "Program A", "" if phone else "computes within a step", a_labels)

    def b_labels(st, end, eff, y):
        if phone:
            return [(st, y + 28, "compute", "start"), (eff + 8, y + 28, "applied", "start")]
        return [(st + b_len / 2, y + 30, "compute time, longer than a step", "middle"), (eff + 10, y + 30, "applied", "start")]
    prog(yb, "var(--pf-blue)", f"{p}b", [0, 2], b_len, "Program B", "" if phone else "takes longer than a step", b_labels)
    # missed steps: no new command, the robot repeats its last one (marked above Program B's row at the step's start)
    for k, b in enumerate(bx[1:n:2]):
        ym = yb - 26
        o.append(f'<circle cx="{b}" cy="{ym}" r="8" class="t-miss"/><path d="M{b - 3.8} {ym - 3.8} l7.6 7.6 M{b + 3.8} {ym - 3.8} l-7.6 7.6" class="t-missx"/>')
        if v != 1 and (not phone or k == 0):
            o.append(f'<text x="{b + 14}" y="{ym + 5}" class="t-sub t-sub--d">missed step: its last command stays in force</text>')
    H = yb + (44 if phone else 44)
    if v == 1:   # one legend for every program mark (Chi 12-03: no unlabelled line style)
        items = [("sent", "state sent to the program"), ("bar", "compute time"), ("dot", "command applied at the next step"),
                 ("miss", "missed step: last command stays in force")]
        pos = ([(0, H + 6), (180, H + 6), (0, H + 28), (0, H + 50)] if phone else
               [(x0, H + 10), (x0 + 230, H + 10), (x0 + 380, H + 10), (x0 + 640, H + 10)])
        for (kind, t), (X, Y) in zip(items, pos):
            if kind == "sent":
                o.append(f'<path d="M{X + 6} {Y - 14} V{Y + 2}" class="t-sent" style="stroke:var(--fg-2)" marker-end="url(#{p}g)"/>')
            elif kind == "bar":
                o.append(f'<rect x="{X}" y="{Y - 11}" width="16" height="11" rx="2" style="fill:var(--fg-2)"/>')
            elif kind == "dot":
                o.append(f'<circle cx="{X + 6}" cy="{Y - 5}" r="5" style="fill:var(--fg-2)"/>')
            else:
                o.append(f'<circle cx="{X + 6}" cy="{Y - 5}" r="7" class="t-miss"/><path d="M{X + 2.6} {Y - 8.4} l6.8 6.8 M{X + 9.4} {Y - 8.4} l-6.8 6.8" class="t-missx"/>')
            o.append(f'<text x="{X + 22}" y="{Y}" class="t-leg">{E(t)}</text>')
        H = pos[-1][1] + 12
    defs = (f'<defs>{mk(p + "a", "var(--pf-amber)")}{mk(p + "b", "var(--pf-blue)")}{mk(p + "x", "var(--accent)")}{mk(p + "g", "var(--fg-2)")}'
            f'<pattern id="{p}h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="6" height="6" class="t-wait-bg"/><line x1="0" y1="0" x2="0" y2="6" class="t-wait-ln"/></pattern></defs>')
    aria = ("Time in a match, over a few steps of 10 or 20 ms. In each step the world applies the commands, advances the "
            "physics, publishes the state and the camera frame, then waits for the wall clock. A camera frame captured at step k "
            "arrives two steps later; the delay varies by sport. Program A reads the latest state, computes within the step, and "
            "its command is applied at the next step. Program B takes longer than a step: at the steps it misses, its robot "
            "repeats its last command.")
    svg = f'<svg class="pt-svg pt-time" viewBox="0 0 {W} {H}" role="img" aria-label="{E(aria)}">{defs}{"".join(o)}</svg>'
    return svg.replace('class="t-wait"/>', f'class="t-wait" style="fill:url(#{p}h)"/>')


def time_svg_v2(phone: bool = False) -> str:
    """The Real time figure (V2, Chi 12-03): ONE drawing over a few steps of 10 or 20 ms. World row (apply commands,
    physics, publish state and camera frame, wait for the wall clock); Program 1 computes within a step, so its command
    is applied at the start of the next step, every step (numbered beats 1-3 on its first loop); Program 2 takes longer
    than a step, so its command is applied a step later and at the step in between its last command stays in force
    (core/realtime.py: an act takes effect at the next boundary and stays in force until replaced; the world never waits).
    One legend; no dashed lines."""
    p = f"v{'p' if phone else 'w'}"
    o = []
    if phone:
        W, X0, n, cw = 360, 0, 3, 120
        yh, yw, y1, y2 = 18, 66, 168, 262
        blk = (2, 8, 12, 34, 48, 10)
        b1, hw = 26, 22
    else:
        W, X0, n, cw = 1100, 170, 4, 226
        yh, yw, y1, y2 = 22, 84, 184, 284
        blk = (3, 14, 20, 70, 94, 24)
        b1, hw = 80, 28
    cols = [X0 + i * cw for i in range(n + 1)]
    pub_end = lambda x: x + blk[4] + blk[5]  # noqa: E731

    def lab(x, y, t, cls="t-lab", anchor="start", style=""):
        o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}"{style}>{E(t)}</text>')

    def beat(cx, cy, k):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="11" class="v-beat"/><text x="{cx}" y="{cy + 4.5}" text-anchor="middle" class="v-beatn">{k}</text>')

    for i in range(n):
        x = cols[i]
        o.append(f'<rect x="{x + 1}" y="{yh - 16}" width="{cw - 2}" height="{y2 + 34 - (yh - 16)}" rx="6" class="t-col{" t-col--alt" if i % 2 else ""}"/>')
        o.append(f'<text x="{x + cw / 2}" y="{yh + 2}" text-anchor="middle" class="t-k">{"step " if not phone else ""}{"k" if i == 0 else f"k+{i}"}'
                 + ('<tspan class="t-ms" dx="8">10 or 20 ms</tspan>' if not phone and i == 0 else "") + '</text>')
        o.append(f'<rect x="{x + blk[0]}" y="{yw - hw / 2}" width="{blk[1]}" height="{hw}" rx="3" class="t-apply"/>'
                 f'<rect x="{x + blk[2]}" y="{yw - hw / 2}" width="{blk[3]}" height="{hw}" rx="3" class="t-phys"/>'
                 f'<rect x="{x + blk[4]}" y="{yw - hw / 2}" width="{blk[5]}" height="{hw}" rx="3" class="t-pub"/>'
                 f'<rect x="{pub_end(x) + 3}" y="{yw - hw / 2}" width="{cw - blk[4] - blk[5] - 6}" height="{hw}" rx="3" class="t-wait" style="fill:url(#{p}h)"/>')
    rows = [("World", yw, "var(--fg)", ""), ("Program 1", y1, "var(--accent)", "computes within a step"),
            ("Program 2", y2, "var(--pf-blue)", "takes longer than a step")]
    for name, y, col, sub in rows:
        if phone:
            if name != "World":   # right of the state arrow, which runs down at the first publish block
                o.append(f'<text x="{pub_end(X0) + 6}" y="{y - 22}" class="t-lab t-lab--s" style="fill:{col}">{E(name)}<tspan class="t-sub" dx="8">{E(sub)}</tspan></text>')
        else:
            lab(0, y + 6, name, style=f' style="fill:{col}"')
            if sub:
                lab(0, y + 27, sub, "t-sub")
    if phone:
        lab(0, yw - hw / 2 - 10, "World", "t-lab t-lab--s")

    def bar(y, x1, x2, col):
        o.append(f'<rect x="{x1:.1f}" y="{y - 9}" width="{x2 - x1:.1f}" height="18" rx="4" class="t-bar" style="fill:{col}"/>')

    def applied(y, x, col, new=True):
        o.append(f'<circle cx="{x}" cy="{y}" r="7" class="{"v-new" if new else "v-keep"}" style="{"fill" if new else "stroke"}:{col}"/>')

    # Program 1: reads the state of each step, computes within a step, its command is applied at the next step start
    c1 = "var(--accent)"
    for i in range(n):
        x1 = pub_end(cols[i]) + 4
        bar(y1, x1, x1 + b1, c1)
        o.append(f'<path d="M{x1 + b1 + 3:.1f} {y1} H{cols[i + 1] - 10}" class="t-sent" style="stroke:{c1}" marker-end="url(#{p}x)"/>')
        applied(y1, cols[i + 1], c1)
    # the state goes to the program once, drawn on the first loop with the beats
    st = pub_end(cols[0]) - blk[5] / 2
    o.append(f'<path d="M{st} {yw + hw / 2 + 3} V{y1 - 14}" class="t-sent" style="stroke:{c1}" marker-end="url(#{p}x)"/>')
    if phone:
        beat(st + 16, yw + hw / 2 + 22, 1)
        beat(pub_end(cols[0]) + 4 + b1 / 2, y1 + 24, 2)
        beat(cols[1] + 14, y1 + 24, 3)
    else:
        beat(st, yw - hw / 2 - 18, 1)
        lab(st + 18, yw - hw / 2 - 13, "World publishes the state", "v-bt")
        beat(pub_end(cols[0]) + 4, y1 + 30, 2)
        lab(pub_end(cols[0]) + 22, y1 + 35, "Program computes a command", "v-bt")
        beat(cols[1] + 16, y1 - 28, 3)
        lab(cols[1] + 34, y1 - 23, "Command applied at the next step", "v-bt")
    # Program 2: computes into the following step, its command is applied a step later; in between the last one holds
    c2 = "var(--pf-blue)"
    ym = y2 + 18   # Program 2's commands sit just under its bars (a bar crosses the step start where nothing new arrives)
    for i in range(0, n, 2):
        x1 = pub_end(cols[i]) + 4
        end = cols[i + 1] + cw * 0.62
        tgt = cols[min(i + 2, n)]
        bar(y2 - 8, x1, min(end, cols[n] - 4), c2)
        if i + 2 <= n:
            o.append(f'<path d="M{end + 3:.1f} {y2 - 8} L{tgt - 9:.1f} {ym - 3}" class="t-sent" style="stroke:{c2}" marker-end="url(#{p}b)"/>')
            applied(ym, tgt, c2)
        if i + 1 < n:
            applied(ym, cols[i + 1], c2, new=False)
    # the hollow marker's meaning is in the legend only (Chi 12-03: no label on the panel's edge)
    # one legend
    y = y2 + (62 if phone else 66)
    if phone:
        for k, t in ((1, "World publishes the state"), (2, "Program computes a command"), (3, "Command applied at the next step")):
            beat(11, y, k)
            lab(30, y + 5, t, "v-bt")
            y += 26
        y += 6
    leg = [("t-apply", "apply commands"), ("t-phys", "physics"), ("t-pub", "publish state and camera frame"),
           ("t-wait", "wait for the wall clock"), ("bar", "compute time"), ("new", "command applied"),
           ("keep", "last command stays in force")]
    pos = ([(0, y), (150, y), (0, y + 22), (0, y + 44), (0, y + 66), (150, y + 66), (0, y + 88)] if phone else
           [(X0, y), (X0 + 160, y), (X0 + 260, y), (X0 + 520, y), (X0, y + 26), (X0 + 160, y + 26), (X0 + 340, y + 26)])
    for (c, t), (lx, ly) in zip(leg, pos):
        if c == "bar":
            o.append(f'<rect x="{lx}" y="{ly - 10}" width="16" height="10" rx="2" style="fill:var(--fg-2)"/>')
        elif c in ("new", "keep"):
            o.append(f'<circle cx="{lx + 6}" cy="{ly - 5}" r="6" class="{"v-new" if c == "new" else "v-keep"}" style="{"fill" if c == "new" else "stroke"}:var(--fg-2)"/>')
        else:
            st_ = f' style="fill:url(#{p}h)"' if c == "t-wait" else ""
            o.append(f'<rect x="{lx}" y="{ly - 10}" width="11" height="11" rx="2" class="{c}"{st_}/>')
        o.append(f'<text x="{lx + 22}" y="{ly}" class="t-leg">{E(t)}</text>')
    H = pos[-1][1] + 12
    defs = (f'<defs>{mk(p + "x", "var(--accent)")}{mk(p + "b", "var(--pf-blue)")}'
            f'<pattern id="{p}h" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="6" height="6" class="t-wait-bg"/><line x1="0" y1="0" x2="0" y2="6" class="t-wait-ln"/></pattern></defs>')
    aria = ("Time in a match over a few steps of 10 or 20 ms. In each step the world applies the commands, advances the "
            "physics, publishes the state and the camera frame, then waits for the wall clock. Program 1 computes within a "
            "step: it reads the state, computes a command, and the command is applied at the start of the next step, every "
            "step. Program 2 takes longer than a step: its command is applied a step later, and at the step in between its "
            "last command stays in force.")
    return f'<svg class="pt-svg pt-time pt-time--v2" viewBox="0 0 {W} {H}" role="img" aria-label="{E(aria)}">{defs}{"".join(o)}</svg>'


# the page's line under the title (Chi 12-03; alternatives offered: "How a match runs: in real time, on robots with their
# real limits, in a framework that makes every result checkable." / "What every match runs on."); also the meta description
LEDE = "Real matches between robots that coding agents program, on one framework, with every result verified."
# the page's head description (meta description and share card)
HEAD_DESC = ("How Embodied Olympics robot matches run in real time: what a program sees, realistic robot limits, the match "
             "framework and how results are verified.")


def parts_on(site: Site) -> bool:
    """site.json platform_parts (EO_PLATFORM_PARTS): the page in three parts, each a question (Chi 12-03, preview -plat3)."""
    v = os.environ.get("EO_PLATFORM_PARTS", str(site.cfg.get("platform_parts") or ""))
    return v.strip().lower() in ("1", "true", "on", "yes")


# key points per part: the page's own statements (sources as for the sections they summarise)
PARTS = [
    ("real", "Part 1", "What makes a match real?",
     [("Real time", "The world runs on the wall clock and never waits."),
      ("Realistic robot limits", "Bodies keep the published limits of the real hardware: torque, speed and actuation delay."),
      ("Realistic sensors", "Programs see only through the robot's cameras and onboard sensors, slightly delayed. No ground\u2011truth\u00a0state."),
      ("Real sport rules", "Each sport follows its official rule book, adapted to the robots where needed."),
      ("Low-level control", "Programs send the real robot's own low-level commands; no walking or balance controller is supplied.")]),
    ("run", "Part 2", "The Framework Behind Every Match",
     [("", "One framework runs every match: each sport a plugin, each harness a player, every result judged again."),
      ("", "A sport is a plugin: physics, referee, observations, cameras."),
      ("", "Each duel runs on its own 48-vCPU machine; programs act on about 0.93 of the steps.")]),
    ("trust", "Part 3", "Every Result Is Verified",
     [("", "Every match is checked for keeping real time; if the platform fell behind, it is void and replayed on the same seed."),
      ("", "A separate Judge replays the sealed record; judging again gives the same verdict."),
      ("", "Tasks are identified by content hash; played matches keep their version.")]),
]
# Part 2 title chosen by Chi 12-03 (offered: "How is the platform built?", "What is the platform made of?")


def fw_figure(site: Site) -> str:
    """The framework picture (Chi 12-03: the earlier figure, clearer than the nine-box drawing): the home's Figure 2
    redrawn (src/paperfig.fig2) with the page's concept names: Entries (players), the Host (the core that hosts every
    match), World plugins (sports), the seat protocol and the World plugin contract between them, the match record to the
    Judge. No numbers."""
    import paperfig  # noqa: PLC0415
    t, _ = paperfig.choice(site, 2)
    f = paperfig.fig2(site, t or "t2", cap=False)
    for a, b in ((">Sports<", ">World plugins<"), (">Core<", ">Host<"),
                 (">interface<", ">contract<")):
        f = f.replace(a, b)
    return f


# The framework's opening (Chi 12-03, in the pattern "<name> is a <category> for <task>" + concrete lines); every clause
# checked on release/v1.0.1: 16 of 18 sports real-time (curling, billiards turn-based: sport.toml); 18 sports in 16
# plugins (README.md:42); harness adapters on a pinned multi-seat Harbor fork (players/adapters.toml:31-135,
# players/harnesses/*); eo judge re-derives the verdict from sealed evidence (framework/judge/cli.py:1-5); example sport
# sports/hello, plugin about 200 lines (docs/ARCHITECTURE.md:295-296); tools/check (tools/check:1-8); Compose default
# (framework/cli.py:412), Apptainer under Slurm (framework/backends/apptainer.py:1-5), Harbor task packages
# (tools/generate.py:9-12); three contracts (ARCHITECTURE.md:56-65).
FW_LEAD = ("The Embodied Olympics framework runs matches between robot-control programs written by coding agents, in real time "
           "in 16 of the 18 sports: each sport is a plugin, each agent harness plugs in as a player, and every result is judged "
           "again from its sealed record.")
FW_CAN = [("Run a match between any two agents", "Harnesses today: Claude Code, Codex, Antigravity CLI, Kimi Code, ZCode, DeepSeek Harness."),
          ("Add a sport as a plugin", "Physics, referee, observations, cameras; start from the example sport, a plugin of about 200 lines; "
           "<code class=\"pt-plain\">tools/check</code> runs the generic tests."),
          ("Run on one machine or a cluster", "Docker Compose by default, Apptainer under Slurm; every task also builds as a Harbor task package."),
          ("Reproduce every verdict", "Each match is replayed in a fresh process; three machine-checked contracts: seat protocol, "
           "World plugin contract, match record.")]


# Seat isolation and the Harbor relation (Chi 12-03), checked on release/v1.0.1: one container per seat, the world (Host,
# sport plugin, one metering proxy per seat) in its own `sim` container (tools/generate.py:2478-2518); a seat's private
# internal network shared only with `sim` and its own practice service, egress cut before the match, cross-seat denied
# (generate.py:2526-2547, framework/backends/compose.py:116-117, 308-317; base.py:667-684); Apptainer: no network, unix-socket
# relays per pair (framework/backends/apptainer_plan.py:5-15); Compose is our own default backend (framework/cli.py:412), the
# adapters subclass Harbor's installed agents (players/harnesses/claude_think.py:16), tasks also build as Harbor packages
# (tools/generate.py:9-12), Harbor itself is an optional backend (framework/backends/harbor.py:1-9).
ISOLATION = ('<div class="pt-iso"><p><b>Every seat runs in its own container.</b> A player sees only what the seat protocol gives '
             'it: never the match world&rsquo;s true state, the other seat, the other player&rsquo;s programs or workspace, or the '
             'match record the Judge reads. Its only network links are the match world&rsquo;s service and its model gateway, with no '
             'internet during the match; it shares no files with the other seat, runs on its own CPUs, and practises in its own '
             'private copy of the match world.</p>'
             '<p class="pt-iso-h">The Backend starts these containers: Docker Compose by default, Apptainer on clusters. The harness '
             'adapters use Harbor&rsquo;s agent interface, and every task also builds as a Harbor package.</p></div>')


def fw_concepts(s4: str, site: Site = None) -> str:
    """Part 2's Seven concepts (Chi 12-03): the page's original seven-pieces figure (flow_svg, as on the flat page), the
    seven concepts as a plain list of seven rows, then the flat page's fold with the abstract Entries-Host-World-plugins
    sketch added there, since it illustrates the contracts."""
    fold = s4[s4.find('<details class="pt-det">'):] if '<details class="pt-det">' in s4 else ""
    if fold:
        fold = fold.replace('<div class="pt-det-in">', f'<div class="pt-det-in"><div class="pt-fwfig">{fw_figure(site)}</div>', 1)
    lst = "".join(f'<li><b>{E(n)}</b><span>{E(t)}</span></li>' for n, t in CONCEPTS)
    can = "".join(f'<li><b>{E(a)}</b><span>{b}</span></li>' for a, b in FW_CAN)
    import os  # noqa: PLC0415
    show_can = os.environ.get("EO_PLATFORM_FW_CAN", str(site.cfg.get("platform_fw_can") if site else "")).strip().lower() in ("1", "true", "on", "yes")
    return ((f'<ul class="pt-can">{can}</ul>' if show_can else "")
            + two(flow_svg(), flow_svg(phone=True), "pt-fig--flow")
            + '<p class="pt-cap pt-cap--fig">The figure shows the framework&rsquo;s concepts in the order a match runs through them.</p>'
            + f'<ul class="pt-concepts-list" aria-label="The framework\'s concepts">{lst}</ul>'
            + ISOLATION + fold)


KEY_ICONS = {"realtime": "clock", "limits": "robot", "control": "step", "sees": "cam", "rules": "rec",
             "realistic-robot-limits": "robot", "realistic-sensors": "cam", "real-sport-rules": "rec", "framework": "step", "native": "c",
             "compute": "chip", "valid": "gauge", "same-result": "judge"}
# Parts 2 and 3 as three cards (K1): a short label per point, the sub-section it jumps to
KEY_LABELS = {"run": [("Eight concepts", "framework"), ("Sport plugins", "framework"), ("Speed and compute", "native")],
              "trust": [("Kept real time", "valid"), ("Judged again", "same-result"), ("Fixed versions", "same-result")]}


def keys_variant(site: Site) -> str:
    """site.json platform_keys (EO_PLATFORM_KEYS): "" = the takeaway box (as Findings), "k1" summary cards, "k2" a tinted
    band, "k3" a lead paragraph (Chi 12-03 review)."""
    v = os.environ.get("EO_PLATFORM_KEYS", str(site.cfg.get("platform_keys") or "")).strip().lower()
    return v if v in ("k1", "k2", "k3") else ""


def keys_block(site: Site, pid: str, pts_: list, subs: list, box: str) -> str:
    v = keys_variant(site)
    if v == "k1":   # Chi 12-03: cards labelled exactly as their sub-sections (and the sidebar), one card per sub-section
        noicon = os.environ.get("EO_PLATFORM_KEYS_ICONS", str(site.cfg.get("platform_keys_icons", "1"))).strip().lower() in ("0", "false", "off", "no")
        lines = {k: t for k, t in pts_} if pid == "real" else {}
        short = {"run": {"framework": "One framework runs every match: each sport a plugin, each harness a player.",
                         "native": "Since v1.0.1 a program acts on about 0.93 of the steps.",
                         "compute": "Each duel runs on its own 48-vCPU machine, fixed CPUs per seat."},
                 "trust": {"valid": "A match whose platform fell behind real time is played again on the same seed.",
                           "same-result": "A separate Judge replays the sealed record; judging again gives the same verdict."}}
        items = []
        for k, x in enumerate(subs):
            sid, title = x[0], x[1]
            t = lines.get(title) or short.get(pid, {}).get(sid, "")
            ic = "" if noicon else f'<span class="pk-ic" aria-hidden="true">{ICON.get(KEY_ICONS.get(sid, "step"), "")}</span>'
            items.append(f'<a class="pk-card" href="#{E(sid)}"><span class="pk-h">{ic}<b>{E(title)}</b><i class="pk-go" aria-hidden="true">→</i></span>'
                         f'<span class="pk-t">{E(t)}</span></a>')
        return f'<nav class="pk-cards pk-cards--{len(items)}{" pk-cards--noicon" if noicon else ""}" aria-label="In this part">{"".join(items)}</nav>'
    if v == "k2":
        li = "".join(f'<li>{f"<b>{E(lab)}</b> " if lab else ""}{E(t)}</li>' for lab, t in pts_)
        return f'<div class="pk-band"><p class="pk-k">In short</p><ul>{li}</ul></div>'
    if v == "k3":
        if pid == "real":
            txt = ("Every match is real in five ways: in <b>real time</b>, the world never waits for a program; with <b>realistic robot "
                   "limits</b>, bodies keep their hardware limits; with <b>low-level control</b>, programs send the commands the "
                   "real robot accepts; with <b>realistic sensors</b>, a program sees only "
                   "through the robot&rsquo;s cameras and onboard sensors, slightly delayed, and never the simulator&rsquo;s "
                   "ground-truth state; and under <b>real sport rules</b>, each sport follows its official "
                   "rule book, adapted to the robots where needed.")
        else:
            txt = " ".join(E(t) for _, t in pts_)
        return f'<p class="pk-lead">{txt}</p><hr class="pk-rule">'
    lines = {k: t for k, t in pts_} if pid == "real" else {}
    short = {"run": {"framework": "One framework runs every match: each sport a plugin, each harness a player, every result judged again.",
                     "native": "Since release v1.0.1 a program acts on about 0.93 of the steps in Wheeled Soccer.",
                     "compute": "Each duel runs on its own 48-vCPU machine, with fixed CPUs for the world and for each seat."},
             "trust": {"valid": "Every match is checked for keeping real time; if the platform fell behind, it is replayed on the same seed.",
                       "same-result": "A separate Judge replays the sealed record; judging again gives the same verdict, on any machine."}}
    rows = "".join(f'<li><a class="pk-lab" href="#{E(x[0])}">{E(x[1])}</a><strong>{E(lines.get(x[1]) or short.get(pid, {}).get(x[0], ""))}</strong></li>'
                   for x in subs)
    return f'<div class="fd-box fd-box--big pt-keys pt-keys2"><p class="kicker">Key points</p><ul>{rows}</ul></div>'


# earlier ids of renamed sub-sections, kept as anchors so old links (home tiles, README, shared URLs) still land
# (Chi 12-03: the five features renamed Realistic robot limits / Realistic sensors / Real sport rules)
SUB_ALIASES = {"framework": ("seven-concepts",), "realistic-robot-limits": ("limits",), "realistic-sensors": ("sees",),
               "real-sport-rules": ("rules",)}


def _psub(sid: str, title: str, line: str, inner: str) -> str:
    alias = "".join(f'<span class="pt-subanchor" id="{a}" aria-hidden="true"></span>' for a in SUB_ALIASES.get(sid, ()))
    return (f'{alias}<section class="pt-psub" id="{sid}"><h3 class="pt-h3">{E(title)}</h3>'
            + (f'<p class="pt-one pt-one--s">{line}</p>' if line else "") + f'{inner}</section>')


def three_parts(site: Site, head: str, s1, s2, s3, s3c, s4, s5, cb, s6a, s6b, s6d, sport_parts):
    """The Platform page in three parts (Chi 12-03): each part opens with its key points (the Findings takeaway box), then
    its sub-sections; Take part closes the page as a small pointer. Content as on the flat page, re-sorted."""
    import findings  # noqa: PLC0415
    u = site.url
    # the native path and compute blocks carry their own heading and line: strip their wrapper heading for _psub
    import re  # noqa: PLC0415
    def unwrap(block, sid):
        m = re.match(r'<div class="pt-sub[^"]*" id="' + sid + r'"><h3 class="pt-h3">(.*?)</h3><p class="pt-one pt-one--s">(.*?)</p>(.*)</div>$', block, re.S)
        return (m.group(1), m.group(2), m.group(3)) if m else ("", "", block)
    nt, nl, nb = unwrap(s5, "native")
    ct, cl_, cbody = unwrap(cb, "compute") if cb else ("", "", "")
    rules = ('<p class="pt-def">Rules come from the real sport: each sport follows its official rule book, adapted to the robots '
             f'where needed. <a class="link" href="{u("sports/")}">Each sport page states its rules and their source →</a></p>')
    subs = {
        "real": [("realtime", "Real time", "The world runs on the wall clock and never waits; a late program acts less often.", s1),
                 ("realistic-robot-limits", "Realistic robot limits", PARTS[0][3][1][1], s3),
                 ("realistic-sensors", "Realistic sensors", SEES_LINE, s2),
                 ("real-sport-rules", "Real sport rules", "", rules),
                 ("control", "Low-level control", PARTS[0][3][4][1], s3c),   # last of the five (Chi 12-03)
                 ("feasibility", feas_title(site), FEAS_LINE, feas_block())],   # closing block, no key row (Chi 12-03)
        "run": [("framework", "The framework", FW_LEAD,
                 fw_concepts(s4, site), "The framework")]
               + [("native", "Fast enough for real time", "In the Host and the sport plugins. " + nl, nb, "Fast enough for real time")]
               + ([("compute", "Compute", f"{ct}, given by the Backend to every match. " + cl_, cbody, "Compute")] if cb else []),
        "trust": [("valid", "A match that fell behind is void", VOID_LINE, s6a + s6d, "Void matches"),
                  ("same-result", "The same result on any machine", "Judging again gives the same verdict, on any machine.", s6b, "Same result")],
    }
    nav, out = [], []
    for pid, kick, q, pts_ in PARTS:
        box = "".join(f'<li>{f"<em>{E(k)}</em>" if k else ""}<strong>{E(t)}</strong></li>' for k, t in pts_)
        body = "".join(_psub(*x[:4]) for x in subs[pid])
        nav.append((pid, kick, q, [(x[0], x[4] if len(x) > 4 else x[1]) for x in subs[pid]]))
        out.append(f'<section class="fd-sec pt-part" id="{pid}" data-fd-sec><h2 class="h2 fd-h"><span class="fd-n">{E(kick)}</span>{E(q)}</h2>'
                   f'{keys_block(site, pid, pts_, [x for x in subs[pid] if x[0] != "feasibility"], box)}{body}</section>')
    from homelayout import _fw_btn  # noqa: PLC0415
    _ = _fw_btn
    links = "".join(x for x in (
        f'<a class="link" href="{u("leaderboard/#open-soccer_ssl")}">Enter a model on the open board →</a>',
        (f'<a class="link" href="{E(site.cfg["links"]["code"])}" target="_blank" rel="noopener">Code ↗</a>'
         if site.cfg.get("links", {}).get("code") and "code" not in (site.cfg.get("links_pending") or {}) else "")) if x)
    close = ''   # Take part removed (Chi 12-03)
    body = (head + f'<div class="fd-layout pt-layout">{findings.side_nav(nav, "Parts of the page")}<div class="fd-main">{"".join(out)}{close}</div></div>'
            + findings.side_js())
    return PATH, page(site, path=PATH, title="Real-Time Robot Competition Platform", body=body, description=HEAD_DESC,
                      css=("css/platform.css",) + (("css/cl.css",) if take_part_on(site) else ()))


# Feasibility (Chi 12-03): a closing block after the five features; facts from the paper (sec/3_benchmark.tex, sec/9_app_sports.tex
# "Venues scaled to the robot" and tab:app-rulebooks at f41ee56) and the sport cards ("Differences from the real sport").
def feas_title(site: Site) -> str:
    """site.json platform_feasibility_title: "Feasibility" (default) or another heading, e.g. "Scaled so the robot can play"."""
    return str(site.cfg.get("platform_feasibility_title") or "Feasibility").strip()


FEAS_LINE = "Each venue is scaled so that the robot can perform the basic actions of the sport within these limits."
# (sport, scaled to the robot (sport card), feasibility test: requirement; recorded value (paper tab:app-rulebooks))
FEAS_SCALED = [
    ("Badminton", "Court lines at 0.4 of their BWF length; net at the BWF height (1.524 m)",
     "A receiver with the true state returns at least 90% of legal serves; 95.1%, and 91.7% of clears and lifts"),
    ("Tennis", "Court 11.0 × 5.5 m (ITF red-court range), net 0.80 m", "At least 90% of good serves returned; 80 of 80"),
    ("Beach Volleyball", "Court 8.4 × 4.2 m and net 1.56 m", "Receivers with the true state receive some legal services (no 90% threshold); 56 of 100"),
    ("110 m Hurdles", "Hurdles 0.08 m high (official 1.067 m)",
     "A reference program finishes over ten hurdles from the camera in under 60 s; 20 of 20 seeds, 46.6–47.6 s"),
    ("American Football", "Every distance scaled to 1/3",
     "A standing throw of at least 5.7 m/s at 15–60° without a fumble or a fall; pass or fail"),
    ("Baseball", "Little League Majors field: bases 18.3 m apart", "At least 50% strikes and 75% fair hits; 66% strikes, 75–88% fair hits"),
    ("Javelin", "500 g javelin (the under-18 women's)", "A standing technique gives a valid mark in at least 90% of match conditions; no recorded rate"),
]
FEAS_TESTS = [
    ("100 m Sprint", "A reference runner finishes 100 m in under 30 s with no command refused; 20 of 20 seeds finish"),
    ("110 m Hurdles", FEAS_SCALED[3][2]), ("Javelin", FEAS_SCALED[6][2]),
    ("Stunt Car", "A reference program passes the success line of sample events; 8 of 10 seeds at each of three levels"),
    ("Badminton", FEAS_SCALED[0][2]),
    ("Table Tennis", "At least 90% of legal serves returned; 157 of 168 (93.5%) and 219 of 241 (90.9%) on two serve sets"),
    ("Curling", "At least 90% of 60 legal shots delivered within 0.10 m of the ideal release; no recorded rate"),
    ("Billiards", "At least 90% of turns offer a playable legal stroke; 7,826 of 8,267 turns (94.7%) over 200 racks"),
    ("Tennis", FEAS_SCALED[1][2]),
    ("Humanoid Soccer", "A robot that knows the ball's position walks to it and moves it toward the goal without a fall; pass or fail"),
    ("Humanoid Soccer · Team", "As humanoid soccer"),
    ("Wheeled Soccer", "One pass received and held for 0.5 s, then a shot that scores; pass or fail"),
    ("3×3 Basketball", "A basket from at least 15 of 16 court spots; 16 of 16"),
    ("American Football", FEAS_SCALED[4][2]), ("Baseball", FEAS_SCALED[5][2]), ("Beach Volleyball", FEAS_SCALED[2][2]),
    ("Drone Racing", "Each of at least 50 flight requests met within tolerance without contact; pass or fail"),
    ("Full-size Racing", "None declared"),
]


def feas_block() -> str:
    """The scaled sports as a compact table, one line on badminton, every sport's test in a fold."""
    rows = "".join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in FEAS_SCALED)
    tab = ('<div class="pt-tw"><table class="pt-tab pt-tab--feas"><caption class="sr-only">Venues scaled to the robot and their feasibility tests</caption>'
           '<thead><tr><th scope="col">Sport</th><th scope="col">Scaled to the robot</th><th scope="col">Feasibility test: requirement; recorded</th></tr></thead>'
           f'<tbody>{rows}</tbody></table></div>')
    line = ('<p class="pt-cap">On the badminton court at 0.4, a receiver that knows the true state returns 95.1% of legal serves, '
            'so a missed shuttle is the program&rsquo;s miss.</p>')
    tests = "".join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td></tr>' for a, b in FEAS_TESTS)
    fold = det('<p>The feasibility tests are run by reference programs under the realistic robot limits. The three '
               'racket sports, curling, billiards and javelin require a rate of at least 90%, and baseball requires lower rates. '
               'Beach volleyball records its rate without a threshold, full-size racing declares no feasibility test, and the other '
               'nine sports require a fixed drill to succeed. Heights follow the robot&rsquo;s stature, lengths its mobility and '
               'reach; each sport page lists its scaling under Differences from the real sport.</p>'
               '<div class="pt-tw"><table class="pt-tab pt-tab--feas2"><thead><tr><th scope="col">Sport</th><th scope="col">Feasibility test: '
               f'requirement; recorded</th></tr></thead><tbody>{tests}</tbody></table></div>', "Details: every sport's feasibility test")
    return tab + line + fold


SEES_LINE = ("A program sees only through the robot&rsquo;s cameras and onboard sensors, slightly delayed: its camera "
             "images and its own readings. It never gets the simulator&rsquo;s ground-truth state of ball or opponents.")


def compute_block(site: Site) -> str:
    """The compute behind real time (sub-block of Real time): filled in once its sources are checked."""
    return COMPUTE_HTML


# Sources (release repo, branch fix/r2-docs at 525a0f064): README.md:110-117 (48 / 96 / 192 vCPU, GPU per sport),
# core/machine.py:9, 22-28, 41-51 (seat 16, world 12 = physics and referee 2 + render 10 on the Engineer track, system 2),
# defaults.toml:87-95, 113-141 (cpusets, MIG class), compose.py:395-404 (cpusets per container), workers.py:64-89
# (render workers inside the world's cpuset), framework/task/spec.py:384-389 (one seat_resources block per task),
# sports/amfootball/sport.toml:465-468 (seats 12, world 20), CONTRIBUTING.md:481-500.
COMPUTE_PARTS = [("Seat A", 16, "pt-cu-a"), ("World", 12, "pt-cu-w"), ("Seat B", 16, "pt-cu-b"), ("System", 2, "pt-cu-s")]
COMPUTE_HTML = (
    '<div class="pt-sub pt-compute" id="compute"><h3 class="pt-h3">Dedicated CPUs for the world and for each program</h3>'
    '<p class="pt-one pt-one--s">Every duel runs on one machine of 48 vCPUs, split into fixed sets that no other part can use.</p>'
    '<div class="pt-cu" role="img" aria-label="48 vCPUs: seat A 16, world 12 (physics and referee 2, camera rendering 10), seat B 16, system 2">'
    + "".join(f'<span class="pt-cu-p {c}" style="flex:{n}"><b>{E(t)}</b><i>{n} vCPUs</i></span>' for t, n, c in COMPUTE_PARTS)
    + '</div>'
    '<ul class="pt-pts pt-pts--4 pt-cu-pts">'
    '<li><span class="pt-tx"><b>World: 12 vCPUs</b><span>Physics and referee on 2, rendering the robots&rsquo; cameras on 10, all on CPU.</span></span></li>'
    '<li><span class="pt-tx"><b>Each seat: 16 vCPUs</b><span>The agent&rsquo;s harness and its programs share them; the model runs remotely.</span></span></li>'
    '<li><span class="pt-tx"><b>GPU in 12 sports</b><span>Half an RTX PRO 6000 per seat; the other 6 sports run on CPU only.</span></span></li>'
    '<li><span class="pt-tx"><b>Both seats identical</b><span>Same CPUs, memory, GPU share and preparation time.</span></span></li></ul>'
    '<p class="pt-cap">Larger formats get larger machines: 96 vCPUs for drone heats and finals and full-size racing races, '
    '192 for Humanoid Soccer Team. American Football gives each seat 12 vCPUs and the world 20. '
    'If the machine still falls behind real time, the match is void: <a class="link" href="#valid">When a match is void</a>.</p></div>')


def time_fig(site: Site) -> str:
    """site.json platform_time_fig (EO_PLATFORM_TIME_FIG): "" = the figure as reviewed 12-03 (live until Chi chooses),
    "v1" = the same with one legend for every mark and solid state arrows, "v2" = the three-beat loop + two timelines."""
    v = os.environ.get("EO_PLATFORM_TIME_FIG", str(site.cfg.get("platform_time_fig") or "")).strip().lower()
    note = ('<p class="pt-cap pt-cap--note">Camera frames arrive about 2 steps late; the delay varies by sport '
            '(Details below).</p>')
    if v == "v2":
        return two(time_svg_v2(), time_svg_v2(phone=True), "pt-fig--time")
    if v == "v1":
        return two(time_svg(v=1), time_svg(phone=True, v=1), "pt-fig--time")
    return two(time_svg(), time_svg(phone=True), "pt-fig--time")


def sees_timing_svg(phone: bool = False) -> str:
    """The camera as a stream (Chi 12-03; core/realtime.py: a frame is snapshotted after every step, or at the camera's
    period, and an observe at step k is answered with the frame of step k-L, L = 2 in most sports): frames are produced
    step after step, each travels the same fixed delay, and the program at step k holds the newest one that has arrived
    (taken after step k-2); one step later it gets the next. The robot state reaches the program with no delay."""
    p = f"s{'p' if phone else 'w'}"
    o = []
    if phone:
        W, x0, dx, n = 360, 30, 75, 5
        yk, yf, yp, ys = 16, 70, 136, 186
    else:
        W, x0, dx, n = 1000, 210, 170, 5
        yk, yf, yp, ys = 20, 66, 140, 196
    tk = [x0 + i * dx for i in range(n)]          # steps k-3 .. k+1
    names = ["k−3", "k−2", "k−1", "k", "k+1"]

    def lab(x, y, t, cls="t-lab t-lab--s", a="start", st=""):
        o.append(f'<text x="{x}" y="{y}" text-anchor="{a}" class="{cls}"{st}>{E(t)}</text>')
    for i in range(n):
        o.append(f'<rect x="{tk[i] - dx / 2 + 2}" y="{yk - 14}" width="{dx - 4}" height="{ys + 18 - (yk - 14)}" rx="6" class="t-col{" t-col--alt" if i % 2 else ""}"/>')
        lab(tk[i], yk + 2, ("step " if not phone else "") + names[i], "t-k", "middle")
    if phone:
        lab(2, yf - 20, "Camera: one frame per step"); lab(2, yp + 30, "Program"); lab(2, ys + 4, "State")
    else:
        lab(0, yf + 5, "Camera", "t-lab"); lab(0, yf + 25, "a frame every step", "t-sub")
        lab(0, yp + 5, "Program", "t-lab", st=' style="fill:var(--accent)"')
        lab(0, ys + 5, "Robot state", "t-lab")
    # the stream: a frame after every step, each delivered two steps later
    for i in range(n):
        on = i == 1                          # the frame the program holds at step k
        o.append(f'<rect x="{tk[i] - 9}" y="{yf - 9}" width="18" height="18" rx="3" class="t-frame{" t-frame--on" if on or i == 2 else ""}"'
                 f'{"" if on or i == 2 else " style=\"opacity:.55\""}/>')
        if i + 2 < n:
            o.append(f'<path d="M{tk[i] + 6} {yf + 11} L{tk[i + 2] - 6} {yp - 13}" class="{"t-car" if on or i == 2 else "s-delay"}" '
                     f'marker-end="url(#{p}{"a" if on or i == 2 else "g"})"/>')
    # the program asks at step k and at step k+1
    for i, src in ((3, "k−2"), (4, "k−1")):
        o.append(f'<circle cx="{tk[i]}" cy="{yp}" r="9" class="s-prog"/>')
        if not phone:
            lab(tk[i] + 14, yp + 30, f"step {names[i]}: frame of {src}", "t-amb", "middle")
    if not phone:
        lab(0, yp + 25, "each frame arrives 2 steps after it is taken", "t-sub")
    # the state: no delay
    o.append(f'<circle cx="{tk[3]}" cy="{ys}" r="7" class="s-state"/><circle cx="{tk[4]}" cy="{ys}" r="7" class="s-state"/>')
    if not phone:
        lab(tk[3] - 14, ys + 5, "of the step just completed, no delay", "t-leg", "end")
    H = ys + (24 if phone else 22)
    if phone:
        lab(2, H + 10, "At k the program holds the frame of k−2; at k+1, that of k−1.", "t-leg")
        lab(2, H + 30, "The robot state is that of the step just completed.", "t-leg")
        H += 40
    defs = f'<defs>{mk(p + "a", "var(--pf-amber)")}{mk(p + "g", "var(--fg-3)")}</defs>'
    aria = ("The camera as a stream: a frame is taken after every step and reaches the program two steps later. At step k the "
            "program holds the frame taken after step k minus 2; at step k plus 1, the one taken after step k minus 1. The robot "
            "state reaches the program without delay.")
    return f'<svg class="pt-svg pt-seet" viewBox="0 0 {W} {H}" role="img" aria-label="{E(aria)}">{defs}{"".join(o)}</svg>'



# ---------------------------------------------------------------- the framework's seven concepts (Chi 12-03, -plat3 Part 2)
# Names and one-liners from the release repo (release/v1.0.1): docs/ARCHITECTURE.md section 2 (the parts table: Players,
# Sports, Core (Host); the framework packages table: task, run, backends, judge, competition) and section 3 (a task's
# life); the three contracts: ARCHITECTURE.md section 2 "The parts meet at three contracts" (seat protocol, World plugin
# contract eo-world/1, match record). The paper's appendix names the same seven abstractions (9_app_platform.tex:23-31).
CONCEPTS = [
    ("Task", "What is played: sport, format, timing, seats, scoring and resources, generated from the sport's declaration."),
    ("Player", "Who plays: a model with its harness and configuration, or a built-in program; it works in its own seat container."),
    ("Competition", "Fills a task's seats with players, plans the fixtures and ranks the verdicts."),
    ("Run", "Plays one fixture once, seals the evidence, asks the Judge; a void run is played again."),
    ("Backend", "Starts a run's containers, one per seat and one for the world: Docker Compose by default, Apptainer on clusters, or a multi-seat Harbor fork."),
    ("Host", "The common core for every sport: keeps the clock, the phases and the match record."),
    ("World", "The sport's plugin: physics, actions, referee, observations and cameras."),
    ("Judge", "Replays the sealed record in a new process and writes the verdict; judging again gives the same verdict."),
]


def concepts_svg(phone: bool = False) -> str:
    """The seven concepts as an architecture: the Competition fills a Task's seats with Entries and plans a fixture; a Run
    plays it in containers from the Backend: the seats reach the Host through the seat protocol (contract 1), the Host
    calls the sport's World plugin through the World plugin contract (2) and writes the match record (3), which the Judge
    reads; its verdict returns to the Competition. Small grey numbers: the order a match goes through them."""
    ns = "cp" if phone else "cw"
    o = []

    def box(x, y, w, h, name, sub="", cls="c-box"):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="{cls}"/>'
                 f'<text x="{x + w / 2:.0f}" y="{y + (h / 2 + 6 if not sub else h / 2 - 2):.0f}" text-anchor="middle" class="c-t">{E(name)}</text>'
                 + (f'<text x="{x + w / 2:.0f}" y="{y + h / 2 + 17:.0f}" text-anchor="middle" class="c-s">{E(sub)}</text>' if sub else ""))

    def arrow(d, cls="c-ar", m="k"):
        o.append(f'<path d="{d}" class="{cls}" marker-end="url(#{ns}{m})"/>')

    def lab(x, y, t, cls="c-n", a="middle"):
        o.append(f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{a}" class="{cls}">{E(t)}</text>')

    def step(x, y, n):
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" class="cc-step"/><text x="{x:.0f}" y="{y + 4:.0f}" text-anchor="middle" class="cc-stept">{n}</text>')

    def contract(x, y, n, t, a="middle"):
        o.append(f'<rect x="{x - 9:.0f}" y="{y - 13:.0f}" width="18" height="18" rx="4" class="cc-ct"/>'
                 f'<text x="{x:.0f}" y="{y + 1:.0f}" text-anchor="middle" class="cc-ctn">{n}</text>')
        lab(x + (14 if a == "start" else 0), y + (1 if a == "start" else 22), t, "c-n cc-ctl", a)

    if phone:
        W, x, w = 360, 40, 280
        box(0, 0, 165, 52, "Task", "what is played"); box(195, 0, 165, 52, "Entry", "who plays")
        arrow("M82 54 L150 84"); arrow("M278 54 L210 84")
        box(x, 88, w, 52, "Competition", "seats, fixtures, ranking"); step(x - 14, 114, 1)
        arrow(f"M180 142 V168"); box(x, 172, w, 52, "Run", "one fixture, played once"); step(x - 14, 198, 2)
        arrow(f"M180 226 V252"); box(x, 256, w, 46, "Backend", "provides the containers"); step(x - 14, 279, 3)
        o.append(f'<rect x="0" y="322" width="{W}" height="214" rx="12" class="cc-match"/>')
        lab(12, 342, "one match", "c-n", "start")
        box(12, 356, 104, 44, "Seats", "entries"); box(128, 356, 104, 44, "Host", "clock, record", "c-box c-box--p"); box(244, 356, 104, 44, "World", "sport plugin")
        o.append('<path d="M116 378 H128" class="cc-if"/><path d="M232 378 H244" class="cc-if"/>')
        contract(122, 424, "1", "seat protocol"); contract(238, 424, "2", "World plugin")
        step(180, 470, 4); lab(196, 474, "the match", "c-n", "start")
        arrow("M180 402 V498", "c-ar"); contract(196, 512, "3", "match record", "start")
        arrow("M180 538 V566"); box(x, 570, w, 50, "Judge", "rules from the sealed record"); step(x - 14, 595, 5)
        o.append(f'<path d="M{x + w + 4} 595 H352 V114 H{x + w + 6}" class="c-ret" marker-end="url(#{ns}b)"/>')
        lab(352, 640, "verdict back to the Competition", "c-n", "end")
        H = 652
    else:
        W = 1000
        box(0, 10, 200, 60, "Task", "what is played"); box(0, 100, 200, 60, "Entry", "who plays")
        arrow("M202 40 L282 72"); arrow("M202 130 L282 98")
        box(288, 52, 220, 62, "Competition", "fills seats, plans, ranks"); step(296, 46, 1)
        arrow("M510 83 H572"); lab(541, 75, "fixture")
        box(578, 52, 180, 62, "Run", "plays it once"); step(586, 46, 2)
        arrow("M760 83 H822"); box(828, 52, 172, 62, "Backend", "the containers"); step(836, 46, 3)
        o.append('<rect x="250" y="168" width="750" height="150" rx="14" class="cc-match"/>')
        lab(266, 190, "one match, in the Backend's containers", "c-n", "start")
        arrow("M914 116 V164")
        box(270, 204, 170, 64, "Seats", "entries: agent + programs"); box(530, 204, 170, 64, "Host", "clock and record", "c-box c-box--p")
        box(790, 204, 190, 64, "World", "the sport's plugin")
        o.append('<path d="M442 236 H528" class="cc-if"/><path d="M702 236 H788" class="cc-if"/>')
        contract(485, 242, "1", ""); contract(745, 242, "2", "")
        lab(485, 296, "seat protocol"); lab(745, 296, "World plugin contract")
        step(598, 300, 4)
        arrow("M615 270 V350"); contract(631, 340, "3", "match record", "start")
        box(530, 360, 170, 60, "Judge", "the verdict"); step(538, 354, 5)
        arrow("M528 390 H220 V150 H330 V118", "c-ret", "b")
        lab(230, 410, "verdict back to the Competition", "c-n", "start")
        H = 430
    defs = f'<defs>{mk(ns + "k", "var(--fg-2)")}{mk(ns + "b", "var(--pf-blue)")}</defs>'
    aria = ("The framework's seven concepts: the Competition fills a Task's seats with Entries and plans a fixture; a Run plays "
            "it in containers from the Backend; in the match the seats reach the Host through the seat protocol, the Host calls "
            "the sport's World plugin through the World plugin contract and writes the match record, which the Judge reads; "
            "the verdict returns to the Competition.")
    return f'<svg class="pt-svg pt-concepts" viewBox="0 0 {W} {H}" role="img" aria-label="{E(aria)}">{defs}{"".join(o)}</svg>'



# ---------------------------------------------------------------- figure 3: the control chain with its limits
CHAIN = [  # title, inside line, limit notes
    ("Program", "yours, or the agent", []),
    ("Command", "every 10 or 20 ms", ["clipped to joint ranges", "and speeds"]),
    ("Actuators", "the vendor's chain", ["PD loop, 1 ms on the G1", "action delay: G1 0, T1 20 ms", "torque–speed curve", "torque limit"]),
    ("Body", "the vendor's model", ["masses, joint ranges", "rotor inertia", "self-collision"]),
    ("Sensors", "the robot's own", ["joints: noise in 5 sports", "IMU readings", "cameras: 2 steps late"]),
]


def chain_svg(phone: bool = False) -> str:
    p = "cp" if phone else "cw"
    o = []
    if phone:
        W, bw, bh, gap, x0 = 360, 150, 58, 34, 26
        ys = [10 + i * (bh + gap) for i in range(5)]
        for i, (t, sub, notes) in enumerate(CHAIN):
            y = ys[i]
            o.append(f'<rect x="{x0}" y="{y}" width="{bw}" height="{bh}" rx="10" class="c-box{" c-box--p" if i == 0 else ""}"/>'
                     f'<text x="{x0 + bw / 2}" y="{y + 25}" text-anchor="middle" class="c-t">{E(t)}</text>'
                     f'<text x="{x0 + bw / 2}" y="{y + 45}" text-anchor="middle" class="c-s">{E(sub)}</text>')
            for j, nline in enumerate(notes):
                o.append(f'<text x="{x0 + bw + 14}" y="{y + 12 + j * 17}" class="c-n">{E(nline)}</text>')
            if i < 4:
                o.append(f'<path d="M{x0 + bw / 2} {y + bh + 2} V{y + bh + gap - 4}" class="c-ar" marker-end="url(#{p}k)"/>')
        yb = ys[4] + bh / 2
        o.append(f'<path d="M{x0} {yb} H18 V{ys[0] + bh / 2} H{x0 - 4}" class="c-ret" marker-end="url(#{p}b)"/>')
        o.append(f'<text x="7" y="{(ys[0] + yb) / 2}" text-anchor="middle" class="c-rl" transform="rotate(-90 7 {(ys[0] + yb) / 2})">observations</text>')
        H = ys[4] + bh + 8
    else:
        W, bw, bh, x0, gap, y0 = 1100, 180, 64, 0, 44, 24
        xs = [x0 + i * (bw + gap) for i in range(5)]
        for i, (t, sub, notes) in enumerate(CHAIN):
            x = xs[i]
            o.append(f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="11" class="c-box{" c-box--p" if i == 0 else ""}"/>'
                     f'<text x="{x + bw / 2}" y="{y0 + 28}" text-anchor="middle" class="c-t">{E(t)}</text>'
                     f'<text x="{x + bw / 2}" y="{y0 + 49}" text-anchor="middle" class="c-s">{E(sub)}</text>')
            if notes:
                o.append(f'<path d="M{x + 14} {y0 + bh + 16} V{y0 + bh + 18 + 21 * len(notes) - 10}" class="c-tick"/>')
            for j, nline in enumerate(notes):
                o.append(f'<text x="{x + 24}" y="{y0 + bh + 30 + j * 21}" class="c-n">{E(nline)}</text>')
            if i < 4:
                o.append(f'<path d="M{x + bw + 3} {y0 + bh / 2} H{xs[i + 1] - 5}" class="c-ar" marker-end="url(#{p}k)"/>')
        yr = y0 + bh + 30 + 4 * 21 + 14
        o.append(f'<path d="M{xs[4] + bw + 2} {y0 + bh / 2} H{W - 4} V{yr} H{xs[0] + bw / 2} V{y0 + bh + 6}" class="c-ret" marker-end="url(#{p}b)"/>')
        o.append(f'<rect x="{(xs[2] + bw / 2) - 62}" y="{yr - 11}" width="124" height="22" class="c-rlbg"/>'
                 f'<text x="{xs[2] + bw / 2}" y="{yr + 5}" text-anchor="middle" class="c-rl">observations</text>')
        H = yr + 8
    defs = f'<defs>{mk(p + "k", "var(--fg-2)")}{mk(p + "b", "var(--pf-blue)")}</defs>'
    aria = ("The control chain. The program sends a command once per control step, every 10 or 20 ms, clipped to the joint "
            "ranges and speeds. The vendor's actuator chain executes it: a PD loop every 1 ms on the G1, an action delay of "
            "0 ms on the G1 and 20 ms on the T1, the torque-speed curve and the torque limit. The body is the vendor's "
            "model with its masses, joint ranges, rotor inertia and self-collision. The sensors return joint readings (with noise "
            "in 5 of the 12 humanoid sports), IMU readings and camera frames two steps late to the program.")
    return f'<svg class="pt-svg pt-chain" viewBox="0 0 {W} {H}" role="img" aria-label="{E(aria)}">{defs}{"".join(o)}</svg>'


BODIES = [  # body, sports, one command
    ("Unitree G1", ["sprint", "hurdles", "javelin", "badminton", "tabletennis", "tennis", "curling", "billiards",
                    "basketball", "baseball", "beachvolleyball"],
     "Rows of 29 joint targets, optional gains and torques"),
    ("Booster T1", ["soccer_hsl", "soccer_hsl_team", "amfootball"], "23 joint targets every 20 ms"),
    ("SSL wheeled robot", ["soccer_ssl"], "The league's radio command: velocity, kick, dribbler"),
    ("Racing quadrotor", ["drone"], "Throttle and body rates (500 Hz rate loop)"),
    ("Race car", ["racing"], "Throttle, brake, steering, gear"),
    ("Stunt car", ["stuntcar"], "Valve openings and motor torques"),
]


def bodies_list(site: Site) -> str:
    rows = []
    for name, ids, cmd in BODIES:
        ics = "".join(f'<a href="{site.sport_url(site.sport_by_id[i])}" title="{E(site.sport_by_id[i]["name"])}">'
                      f'{icon(i, "pt-sic")}<span class="sr-only">{E(site.sport_by_id[i]["name"])}</span></a>'
                      for i in ids if i in site.sport_by_id)
        rows.append(f'<li><b>{E(name)}</b><span class="pt-icons">{ics}</span><span class="pt-cmd">{E(cmd)}</span></li>')
    return f'<ul class="pt-bodies" aria-label="What one command is, per robot">{"".join(rows)}</ul>'


# ---------------------------------------------------------------- figure 4: the seven pieces in the flow of a match
PIECES = [  # number, name, one line (Host and World as two concepts: Chi 12-03; docs/ARCHITECTURE.md parts table)
    (1, "Task", "Specification, instruction and a lock of every dependency, fixed."),
    (2, "Player", "A model with its harness (the agent program around it, such as Claude Code), in its own seat."),
    (3, "Competition", "Fills the seats, fixes each match&rsquo;s inputs and ranks the results."),
    (4, "Run", "One playing of a match; a void run is played again."),
    (5, "Backend", "Checks what the run needs, then starts the world, the seats and the model gateway."),
    (6, "Host", "The common core for every sport: keeps the clock, the phases and the match record."),
    (7, "World", "The sport&rsquo;s plugin: physics, actions, referee, observations and cameras."),
    (8, "Judge", "A separate checker: replays the record in a new process and writes the verdict."),
]


def flow_svg(phone: bool = False) -> str:
    p = "fp" if phone else "fw"
    o = []

    def node(n, x, y, w, h=52, sub="", cls=""):
        name = dict((a, b) for a, b, _ in PIECES)[n]
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" class="f-box {cls}"/>'
                 f'<circle cx="{x + 20}" cy="{y + h / 2}" r="11" class="f-num"/>'
                 f'<text x="{x + 20}" y="{y + h / 2 + 4.5}" text-anchor="middle" class="f-nt">{n}</text>'
                 f'<text x="{x + 40}" y="{y + h / 2 + (0 if sub else 6)}" class="f-t">{E(name)}</text>')
        if sub:
            o.append(f'<text x="{x + 40}" y="{y + h / 2 + 17}" class="f-s">{E(sub)}</text>')

    def arr(d, cls="f-ar", m="k"):
        o.append(f'<path d="{d}" class="{cls}" marker-end="url(#{p}{m})"/>')

    def lab(x, y, t, anchor="middle", cls="f-l"):
        o.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{E(t)}</text>')

    def seat(x, y, w, h, t):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" class="f-seat"/>'
                 f'<text x="{x + w / 2}" y="{y + h / 2 + 5}" text-anchor="middle" class="f-st">{E(t)}</text>')

    if phone:
        W = 360
        node(1, 0, 0, 170)
        node(2, 190, 0, 170)
        node(3, 70, 92, 220)
        arr("M85 54 L150 88")
        arr("M275 54 L210 88")
        node(4, 70, 184, 220)
        arr("M180 146 V180"); lab(190, 168, "fixture", "start")
        node(5, 70, 276, 220)
        arr("M180 238 V272"); lab(190, 260, "start", "start")
        # world box
        o.append('<rect x="0" y="368" width="336" height="206" rx="12" class="f-world"/>')
        arr("M180 330 V364"); lab(190, 352, "provisions", "start")
        node(6, 10, 386, 140, 58, "the common core", "f-box--w")
        node(7, 186, 386, 140, 58, "the sport's plugin", "f-box--w")
        o.append('<path d="M156 415 H180" class="f-pr" marker-start="url(#fpb)" marker-end="url(#fpb)"/>')
        seat(10, 492, 140, 36, "Seat A · player")
        seat(186, 492, 140, 36, "Seat B · player")
        o.append('<path d="M80 486 V452" class="f-pr" marker-start="url(#fpb)" marker-end="url(#fpb)"/>'
                 '<path d="M236 486 L148 452" class="f-pr" marker-start="url(#fpb)" marker-end="url(#fpb)"/>')
        lab(168, 556, "seat protocol · World plugin contract", "middle", "f-l f-l--b")
        node(8, 58, 620, 220)
        arr("M168 578 V614"); lab(178, 600, "sealed record", "start")
        o.append('<path d="M278 646 H352 V118 H296" class="f-ret" marker-end="url(#fpb)"/>')
        lab(322, 110, "verdict", "middle", "f-l f-l--b")
        H = 680
    else:
        W = 1100
        node(1, 0, 20, 170)
        node(2, 0, 104, 170)
        node(3, 236, 62, 200)
        arr("M170 46 L230 78"); arr("M170 130 L230 98")
        node(4, 520, 62, 150)
        arr("M436 88 H514"); lab(476, 78, "fixture")
        node(5, 745, 62, 180)
        arr("M670 88 H739"); lab(706, 78, "start")
        # one match (Chi 12-03): seats on the left, each in its own container; Host between them, so both seat-protocol
        # connectors run straight; Host and World in the world container; every arrow keeps 8 units from any outline
        o.append('<rect x="520" y="190" width="580" height="200" rx="12" class="f-world"/>')
        arr("M835 114 V186"); lab(845, 156, "provisions", "start")
        o.append('<rect x="534" y="206" width="128" height="52" rx="10" class="f-cont"/>'
                 '<rect x="534" y="294" width="128" height="52" rx="10" class="f-cont"/>')
        seat(540, 212, 116, 40, "Seat A · player")
        seat(540, 300, 116, 40, "Seat B · player")
        lab(598, 368, "seat containers", "middle", "f-l f-l--c")
        o.append('<rect x="720" y="204" width="376" height="144" rx="10" class="f-cont"/>')
        lab(1088, 226, "world container", "end", "f-l f-l--c")
        node(6, 728, 214, 146, 124, "the common core", "f-box--w")
        node(7, 912, 246, 178, 60, "the sport's plugin", "f-box--w")
        o.append('<path d="M670 232 H712" class="f-pr" marker-start="url(#fwb)" marker-end="url(#fwb)"/>'
                 '<path d="M670 320 H712" class="f-pr" marker-start="url(#fwb)" marker-end="url(#fwb)"/>')
        lab(691, 271, "seat", "middle", "f-l f-l--b"); lab(691, 288, "protocol", "middle", "f-l f-l--b")
        o.append('<path d="M882 276 H904" class="f-pr" marker-start="url(#fwb)" marker-end="url(#fwb)"/>')
        lab(1001, 328, "World plugin contract", "middle", "f-l f-l--b")
        node(8, 236, 249, 200)
        arr("M512 275 H442"); lab(477, 265, "sealed record")
        arr("M336 249 V120", "f-ret", "b"); lab(346, 192, "verdict", "start", "f-l f-l--b")
        H = 396
    defs = f'<defs>{mk(p + "k", "var(--fg-2)")}{mk(p + "b", "var(--pf-blue)")}</defs>'
    aria = ("The pieces of the framework in the flow of a match: tasks (1) and players (2) enter a competition (3), "
            "which generates a fixture; a run (4) executes it; the backend (5) checks its requirements and provisions the "
            "world, with its Host and the sport plugin (6), and the seats, where the players work and which reach the world "
            "only through the seat protocol; the sealed record goes to the Judge (7), whose verdict returns to the competition.")
    return f'<svg class="pt-svg pt-flow" viewBox="0 0 {W} {H}" role="img" aria-label="{E(aria)}">{defs}{"".join(o)}</svg>'


# ---------------------------------------------------------------- figure 2: what the program sees
def sees_fig(site: Site) -> str:
    u = site.url

    dims = {"soccer_hsl-broadcast": (848, 480), "soccer_hsl-camera": (480, 360), "badminton-broadcast": (848, 480),
            "badminton-camera": (960, 360)}

    def wh(src):
        w, h = dims[src.rsplit("/", 1)[1].split(".")[0]]
        return f'width="{w}" height="{h}"'

    def pair(sport, sid, a_img, a_alt, b_img, b_alt, b_lab, note, b_cls=""):
        return (f'<div class="pt-pair{" pt-pair--43" if sid == "soccer_hsl" else ""}"><p class="pt-pk">{sp(site, sid)} <span>{E(sport)}</span></p>'
                f'<figure class="pt-shot"><span class="pt-k">Spectator view</span>'
                f'<img src="{site.vasset(a_img[len("assets/"):])}" alt="{E(a_alt)}" {wh(a_img)} loading="lazy"></figure>'
                f'<span class="pt-arw" aria-hidden="true">→</span>'
                f'<figure class="pt-shot pt-shot--p {b_cls}"><span class="pt-k pt-k--p">{E(b_lab)}</span>'
                f'<img src="{site.vasset(b_img[len("assets/"):])}" alt="{E(b_alt)}" {wh(b_img)} loading="lazy"><figcaption>{E(note)}</figcaption></figure></div>')
    return ('<div class="pt-fig pt-sees">'
            + pair("official match", "soccer_hsl", "assets/img/pov/soccer_hsl-broadcast.jpg",
                   "The broadcast view of an official Humanoid Soccer match; one robot is ringed",
                   "assets/img/pov/soccer_hsl-camera.jpg",
                   "The ringed robot's head-camera image at the same instant: the ball rolling past a defender toward the goal",
                   "Head camera", "The ringed robot’s view: 480 × 360, delivered 40 ms after capture, "
                   "with its joint and IMU readings, position and the referee’s state.", "pt-shot--wide")
            + '</div>')


# ---------------------------------------------------------------- tables in Details
def rates_table(site: Site) -> str:
    rows = [
        (["sprint", "hurdles", "javelin", "badminton", "tabletennis", "beachvolleyball", "drone", "racing"],
         "10 ms", "100 per second", "2 steps (20 ms)"),
        (["stuntcar"], "10 ms", "one on request, taken when the request arrives", "2 steps (20 ms)"),
        (["tennis"], "10 ms", "on request: four frames at 25 per second", "6 steps (60 ms)"),
        (["soccer_ssl"], "10 ms", "vision detections, 66.7 per second", "40 ms after capture"),
        (["soccer_hsl", "soccer_hsl_team"], "20 ms", "one head camera per robot, 480 × 360, 50 per second", "2 steps (40 ms)"),
        (["basketball", "baseball"], "20 ms", "50 per second", "2 steps (40 ms)"),
        (["amfootball"], "20 ms", "25 per second", "2 steps (40 ms)"),
        (["curling", "billiards"], "turn-based", "the world waits for each move; a chess clock per side (Curling 1 h, Billiards 2 h)", ""),
    ]
    tr = []
    for ids, step, cam, arr in rows:
        names = ", ".join(sp(site, i) for i in ids)
        if arr:
            cells = f'<td data-h="Camera">{E(cam)}</td><td data-h="Delivered">{E(arr)}</td>'
        else:
            cells = f'<td colspan="2" data-h="Camera">{E(cam)}</td>'
        tr.append(f'<tr><th scope="row">{names}</th><td data-h="Control step" class="pt-num">{E(step)}</td>{cells}</tr>')
    return ('<div class="pt-tw"><table class="pt-tab pt-tab--rates"><caption class="sr-only">Control step and cameras per sport</caption>'
            '<thead><tr><th scope="col">Sports</th><th scope="col">Control step</th><th scope="col">Camera</th>'
            f'<th scope="col">Delivered</th></tr></thead><tbody>{"".join(tr)}</tbody></table></div>')


def limits_table() -> str:
    rows = [("Unitree G1", "Unitree's model, rotor inertia and torque–speed curves; URDF torques and speeds; PD every 1 ms; "
             "no action delay, as in Unitree's own code; joint noise from a measured motor."),
            ("Booster T1", "Booster's model and motor curves; PD every 5 ms; a 20 ms action delay, as in Booster's training code."),
            ("SSL wheeled robot", "A champion team's published robot: 3 m/s, 4.7 m/s², flat kicks up to 8.5 m/s; vision noise, "
             "missed and false detections as in the league's simulator."),
            ("Quadrotor, cars", "Each sport brings its own machine, such as the quadrotor with its 500 Hz rate loop.")]
    tr = "".join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td></tr>' for a, b in rows)
    return (f'<div class="pt-tw"><table class="pt-tab pt-tab--lim"><caption class="sr-only">Realistic robot limits per body</caption>'
            f'<tbody>{tr}</tbody></table></div>')


def contracts_table() -> str:
    rows = [("Seat protocol", "The commands of a seat (read the specification and the rules, observe, act, wait, file a review, "
             "manage its program), the reply format and the errors. What an action contains belongs to the sport and is "
             "published in its specification.", "Players: the agent and its programs reach the world through the same service."),
            ("World plugin contract", "One call that builds a match from its configuration, and the methods of a match: "
             "advance one control step, state hash, command schema, apply a low-level command, phase, scores, tie-breaks, "
             "observation, cameras.", "The Host, which calls every sport the same way; the author of a sport; the replay."),
            ("Match record and verdict", "Every command in effect with its control step, state hashes of the world, the final "
             "result and the model calls, with a copy of every program version. The verdict: validity, result per side, "
             "ranking, faults and every version involved.", "The Judge; the competition, which ranks verdicts; viewers and reports.")]
    tr = "".join(f'<tr><th scope="row">{E(a)}</th><td data-h="What it fixes">{E(b)}</td><td data-h="Who relies on it">{E(c)}</td></tr>' for a, b, c in rows)
    return (f'<div class="pt-tw"><table class="pt-tab pt-tab--con"><caption class="sr-only">The three contracts</caption>'
            f'<thead><tr><th scope="col">Contract</th><th scope="col">What it fixes</th><th scope="col">Who relies on it</th></tr></thead>'
            f'<tbody>{tr}</tbody></table></div>')


# ---------------------------------------------------------------- shared pieces
SECTIONS = [("realtime", "Real time"), ("limits", "Realistic robot limits"), ("sees", "What a program sees"),
            ("framework", "Framework"), ("valid", "When a match is void")]   # Chi 12-03 order

GROUPS = [("10 ms", "11 sports", ["sprint", "hurdles", "javelin", "badminton", "tabletennis", "tennis", "beachvolleyball",
                                  "soccer_ssl", "drone", "racing", "stuntcar"]),
          ("20 ms", "5 sports", ["soccer_hsl", "soccer_hsl_team", "basketball", "amfootball", "baseball"]),
          ("Turn-based", "2 sports", ["curling", "billiards"])]

ICON = {  # small line icons, stroke = currentColor
    "clock": '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
    "chart": '<svg viewBox="0 0 24 24"><path d="M4 20V4M4 20h16M8 16v-5M12 16V8M16 16v-3"/></svg>',
    "step": '<svg viewBox="0 0 24 24"><path d="M4 18h5v-5h5V8h6"/><path d="M17 5l3 3-3 3"/></svg>',
    "cam": '<svg viewBox="0 0 24 24"><rect x="3" y="7" width="18" height="12" rx="2"/><circle cx="12" cy="13" r="3.2"/><path d="M8 7l1.5-2.5h5L16 7"/></svg>',
    "dots": '<svg viewBox="0 0 24 24"><circle cx="6" cy="8" r="2"/><circle cx="16" cy="6" r="2"/><circle cx="12" cy="16" r="2"/><circle cx="19" cy="17" r="1.2"/></svg>',
    "pulse": '<svg viewBox="0 0 24 24"><path d="M3 12h4l2-5 4 10 2-5h6"/></svg>',
    "c": '<svg viewBox="0 0 24 24"><path d="M16 7.5A6 6 0 1 0 16 16.5"/></svg>',
    "eq": '<svg viewBox="0 0 24 24"><path d="M5 9h14M5 15h14"/></svg>',
    "back": '<svg viewBox="0 0 24 24"><path d="M9 7L4 12l5 5"/><path d="M4 12h11a5 5 0 0 1 0 10"/></svg>',
    "rec": '<svg viewBox="0 0 24 24"><rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 8h6M9 12h6M9 16h3"/></svg>',
    "chip": '<svg viewBox="0 0 24 24"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/></svg>',
    "judge": '<svg viewBox="0 0 24 24"><path d="M12 4v16M6 20h12M5 8h14M7 8l-3 6h6zM17 8l-3 6h6z"/></svg>',
    "seed": '<svg viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>',
    "gauge": '<svg viewBox="0 0 24 24"><path d="M4 16a8 8 0 0 1 16 0"/><path d="M12 16l4-5"/><path d="M3 20h18"/></svg>',
    "plus": '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
    "robot": '<svg viewBox="0 0 24 24"><rect x="6" y="7" width="12" height="10" rx="2"/><path d="M12 4v3M9 11h.01M15 11h.01M9 20h6"/></svg>',
}


def pts(items, cols: int = 0) -> str:
    """The section's short list: tiles of icon + key + one line, content centred vertically."""
    li = "".join(f'<li><span class="pt-ic" aria-hidden="true">{ICON[ic]}</span><span class="pt-tx"><b>{E(k)}</b>'
                 f'<span>{t}</span></span></li>' for ic, k, t in items)
    return f'<ul class="pt-pts pt-pts--{cols or len(items)}">{li}</ul>'


def det(inner: str, label: str = "Details") -> str:
    return f'<details class="pt-det"><summary>{E(label)}</summary><div class="pt-det-in">{inner}</div></details>'


def sec(sid: str, title: str, line: str, inner: str) -> str:
    return (f'<section class="band pt-sec" id="{sid}" data-fd-sec><div class="wrap"><h2 class="pt-h2">{E(title)}</h2>'
            f'<p class="pt-one">{line}</p>{inner}</div></section>')


def groups_strip(site: Site) -> str:
    """Which sports run on which step (visible names); the two turn-based sports, where the drawing does not apply."""
    out = []
    for step, n, ids in GROUPS:
        chips = "".join(f'<a class="pt-chip" href="{site.sport_url(site.sport_by_id[i])}">{icon(i, "pt-sic")}'
                        f'<span>{E(site.sport_by_id[i]["name"])}</span></a>' for i in ids if i in site.sport_by_id)
        head = (f'<b>Steps of {E(step)}</b> · {E(n)}' if step != "Turn-based"
                else '<b>Turn-based</b> · 2 sports: the world waits for each move, with a chess clock per side')
        out.append(f'<div class="pt-grp{" pt-grp--turn" if step == "Turn-based" else ""}"><p>{head}</p><div class="pt-chips">{chips}</div></div>')
    return f'<div class="pt-grps" aria-label="Step length per sport">{"".join(out)}</div>'


def gauges() -> str:
    """The per-match limits (the same in every real-time task: tasks/*/taskspec.json realtime limits, on_exceed
    platform_fault; checked by framework/judge/checks.py:263-292 and rules.py:35-61)."""
    rows = [("World lag", "≤ 0.5 s", "99 % of steps; never over 2 s", "how late a step starts"),
            ("Late step", "≤ 50 ms", "99 % of steps", "how late a step finishes"),
            ("Late camera frames", "≤ 1 %", "of all frames", "delivered after their step"),
            ("Late commands", "≤ 1 %", "of all commands", "applied after their step"),
            ("Model access lost", "≤ 5 min", "or 5 % of the session", "if 5 % is longer"),
            ("Fresh replay", "identical", "state, score, commands", "replayed in a new process")]
    return ('<div class="pt-fig pt-gauges">' + "".join(
        f'<div class="pt-g"><span class="pt-gn">{E(a)}</span><b>{E(b)}</b><span class="pt-gw">{E(c)}</span><span class="pt-gd">{E(d)}</span></div>'
        for a, b, c, d in rows) + '</div>')


def native_hero() -> str:
    """Actions per step before / after v1.0.1 (docs/RELEASES.md:73-75 of the release: Wheeled Soccer duels of stored
    programs on an AMD EPYC 7V13, about 0.43 before and about 0.93 after)."""
    rows = [("Before: Python path", 0.43, "about 0.43", "pt-bar--old"), ("Release v1.0.1: native C path", 0.93, "about 0.93", "pt-bar--new")]
    out = []
    for lab, v, txt, cls in rows:
        out.append(f'<div class="pt-hr"><div class="pt-hn {cls}"><b>{E(txt)}</b><span>{E(lab)}</span></div>'
                   f'<span class="pt-bt"><span class="pt-bar {cls}" style="width:{v * 100:.0f}%"><i style="left:0"></i></span></span></div>')
    return (f'<figure class="pt-fig pt-hero" role="group" aria-label="Actions per 10 ms step per program: about 0.43 before '
            f'release v1.0.1, about 0.93 with the native C path">'
            '<figcaption class="pt-cap pt-cap--top">Actions per 10 ms step, per program, in Wheeled Soccer duels between programs '
            'stored from earlier matches, on an older server CPU (AMD EPYC 7V13). 1.0 means the program acted on every step.</figcaption>'
            f'{"".join(out)}'
            '<div class="pt-hr pt-hr--ax" aria-hidden="true"><span></span><span class="pt-bt pt-ax"><i style="left:0">0</i>'
            '<i style="left:50%">0.5</i><i style="left:100%">1.0 = every step</i></span></div>'
            '</figure>')


NATIVE_LINE = ("Release v1.0.1 moved the busiest code paths to C, so a program&rsquo;s command reaches the world sooner: in Wheeled "
               "Soccer a program now acts on about 0.93 of the steps at 1/1 speed, up from about 0.43.")
NATIVE_FOLD = (
    '<p>The C modules are built into the simulation images of Wheeled Soccer and of the nine real-time sports played by the '
    'Unitree G1; the other sports run the same code in Python. A module loads only when it was built from the source next to it, '
    'and each match record states which path ran. In two recorded reference matches of Wheeled Soccer (103,227 and 116,530 steps), '
    'the world&rsquo;s state and every program&rsquo;s observation are identical at every step with C on and off, and the G1 '
    'reference cases are identical with the C joint step on and off. Matches played before are not re-scored. On the same CPU, '
    'the time from a published state to the program&rsquo;s command arriving fell from about 20 ms to about 9 ms.</p>'
    '<p>Each part can be switched off (value 0) to run the previous path:</p><ul class="pt-ul">'
    '<li><code>EO_FASTENC</code> encodes the world&rsquo;s replies in C</li>'
    '<li><code>EO_FASTDEC</code> reads them in C on the program&rsquo;s side</li>'
    '<li><code>EO_KEEPALIVE</code> keeps one open connection per thread, with no send delay</li>'
    '<li><code>EO_WIRE</code> sends only what is new in each observation</li>'
    '<li><code>EO_NATIVE_TRAJ</code>, <code>EO_NATIVE_STEP</code> run Wheeled Soccer&rsquo;s move planner and physics loop in C</li>'
    '<li><code>EO_NATIVE_PD</code> runs the G1 joint control step in one C call</li></ul>{env}')

# "When a match is void": one set of numbers, each named (taskspec realtime limits, framework/judge/checks.py, rules.py)
VOID_TITLE = "When a match is void"
VOID_LINE = ("If the platform falls behind real time, the match is void and is played again on the same seed; failures of an "
             "agent&rsquo;s own program stand as results.")


def take_part_on(site: Site) -> bool:
    v = os.environ.get("EO_PLATFORM_TAKE_PART_DRAFT", str(site.cfg.get("platform_take_part_draft") or ""))
    return v.strip().lower() in ("1", "true", "on", "yes")


# SITECL 12-02 draft (site.json platform_take_part_draft, off by default): how a new model enters Wheeled Soccer, the
# seat it gets and the Continual series, from the v1.0.1 code (dev/v1.0.1 8ee246e: docs/OPEN_RANKING_PROTOCOL.md
# sections 0, 1, 4.5, 9; tasks/soccer_ssl-duel-engineer-persistent-standard/instruction.md). Claim -> source per
# sentence: olympiad_review/handoff/relsite_1125.md "SITECL 12-02". Series length: seven matches (protocol v1.5, release PR #95,
# docs/OPEN_RANKING_PROTOCOL.md section 1 item 4 and section 5.3; v1.4 had five).


def take_part_draft() -> str:
    """The draft text with the library diagram (src/clseries.library_fig; English unless a page sets data-lang)."""
    import clseries  # noqa: PLC0415
    text = ("<p>An entrant is one pinned version: a model, its reasoning effort, a harness version and its tool settings; "
            "any change makes a new entrant. Practice on the public seeds is unofficial and never enters a board. The entrant "
            "is submitted with model access for its seat, and we play every official match on our own machines "
            "with hidden seeds: two seeding matches against frozen programs on the ladder, then matches against models on the board "
            "until its rating is confirmed, after at most 12 valid matches.</p><p>In Wheeled Soccer every seat gets the same share: "
            "16 vCPUs, 32 GB of memory, no GPU, no internet, model access only through our proxy. A confirmed entrant in the "
            "Episodic board&rsquo;s top four can play Continual series of seven matches: it keeps its workspace from match to match, receives "
            "its earlier matches of the series, and its program is saved after every match.</p>")
    return (f'<div class="pt-tp clx">{clseries.library_fig()}{text}</div>'
            '<style>.pt-tp{margin-top:22px;max-width:1000px}.pt-tp>p{color:var(--fg-2);font-size:16px;line-height:1.6;max-width:920px}</style>')


def platform_page(site: Site):
    if not on(site):
        return None
    u = site.url
    # the page head: title and one line; the side navigation (shared with Findings) replaces the old in-page link row
    head = ('<section class="phead pt-head fd-phead"><div class="wrap"><h1 class="display">Platform</h1>'
            f'<p class="lead">{E(LEDE)}</p></div></section>' + '<span class="pt-subanchor" id="join" aria-hidden="true"></span>')

    # 1 Real time
    s1 = ('<div class="pt-subanchor" id="step-loop"></div>' + time_fig(site)
          + '<p class="pt-cap pt-cap--fig">A program here is the control code an AI agent wrote for its robots. The simulation '
            'advances every 10 or 20 ms whether or not a program has answered; a slower program acts on fewer steps.</p>'
          + groups_strip(site)
          + det('<p>Every official match runs at 1/1 speed: one second of game time is one second of wall time. In 16 of the 18 '
                'sports the world steps whether or not a command has arrived. Physics advances in smaller steps inside each step; in '
                'Badminton the robot is integrated every 2 ms and the shuttle every 1 ms. Every seat (a player&rsquo;s own '
                'isolated machine, from which its agent and program work) is served the same way.</p>'
                + '<p>Preparation (30 min to 2 h) is counted from one common start for all seats, and the match world stands still '
                  'until every seat has started. Model access that a seat loses during preparation is given back, up to 10 min. '
                  'Play stops for a review window after each scoring unit of the sport: a point (Badminton, Table Tennis, Tennis), '
                  'a rally (Beach Volleyball), a goal or score (the soccer sports, American Football; in Wheeled Soccer the first '
                  'eight goals), a half-inning (Baseball), a race, trial, run or heat elsewhere. Windows: 25 s in Beach Volleyball, '
                  '120 s in the five sports with a 20 ms step, 180 s in Tennis and 300 s elsewhere, with 600 s at half time in the '
                  'soccer sports and American Football. Play resumes when every seat is ready or when the window ends; a missing '
                  f'review never loses. <a class="link" href="{u("#lifecycle")}">One match, step by step →</a></p>',
                "Details: per sport, between points"))

    # 2 What a program sees
    s2 = (sees_fig(site)
          + '<div class="pt-subanchor" id="timing"></div>' + two(sees_timing_svg(), sees_timing_svg(phone=True), "pt-fig--seet")
          + '<p class="pt-cap pt-cap--fig">Cameras are rendered after every step and each frame is delivered after the same fixed '
            'delay, so a program always gets the newest delivered frame at once; the robot state is that of the step just completed. '
            'This is the path a real robot&rsquo;s camera takes into its computer: a continuous stream, each frame slightly old.</p>'
          + det('<p>The pair shows one instant of an official Humanoid Soccer match: on the left the broadcast camera, on the '
                'right the image the ringed robot&rsquo;s program received. The robot image is drawn again from the match record through '
                'the seat&rsquo;s own camera path. In Humanoid Soccer each of a side&rsquo;s three Booster T1 robots has one '
                'head camera, which turns with the head joints the program commands; with the images come each robot&rsquo;s '
                'state and the referee&rsquo;s information. Badminton gives the G1 a stereo pair. Wheeled Soccer gives a seat no '
                'image: SSL-Vision detection packets, about 67 per second, 40 ms after capture, with noise, missed and false '
                'detections.</p>'
                '<p>The state a program receives at step <i>k</i> (joints, IMU, position, referee) is that of step <i>k</i>, the '
                'step just completed, in every sport; Wheeled Soccer&rsquo;s vision packets are 40 ms old and the stunt car&rsquo;s '
                'position estimate one step. A camera frame reaches every seat at the same step. Per sport:</p>'
                + rates_table(site)
                + '<p>What follows a real robot, and on what basis. The G1&rsquo;s head camera is modelled on the Intel RealSense D435i '
                  '(baseline and field of view from its datasheet). The 2-step delay is the platform&rsquo;s own rule, set from '
                  'measured rendering times; Badminton&rsquo;s base value of 5 steps follows the D435i&rsquo;s published latency, and its '
                  'official tasks use 2. Wheeled Soccer&rsquo;s vision delay and noise follow the league simulator&rsquo;s preset; the '
                  'drone&rsquo;s IMU noise follows its sensor&rsquo;s datasheet (ICM-42688-P); the G1&rsquo;s joint noise model was '
                  'measured on a real motor. Images carry no lens distortion, blur or image noise.</p>'
                  '<p>Joint noise per sport. It reaches the program&rsquo;s readings and the robot&rsquo;s control loop in Table Tennis, '
                  'Tennis, Beach Volleyball, 3&times;3 Basketball and Curling (Curling: after the throw); only the control loop in '
                  'Badminton and Baseball; neither in the 100 m, the 110 m hurdles, Javelin, Billiards, Humanoid Soccer and American '
                  'Football. IMU readings are exact in every humanoid sport except Curling. The drone&rsquo;s IMU and the inertial '
                  'estimates of the two cars carry noise; Wheeled Soccer&rsquo;s vision has the league simulator&rsquo;s noise.</p>'
                  '<p>Most sports use cameras on the robots themselves. Tennis and Table Tennis add two fixed venue cameras and the '
                  'robot&rsquo;s position from the venue&rsquo;s motion capture, Baseball two broadcast cameras, Curling one camera '
                  'above the far house. In Tennis and the Stunt Car an image is taken when the program asks and delivered after the '
                  'fixed delay. If a frame is not ready in time, the reply waits for it and the match record counts a late frame.</p>'
                  '<p>A seat reaches the match through one service, the seat protocol: read the specification and the rules, '
                'observe, act, wait, file a review and manage the seat&rsquo;s program. What an action contains belongs to the '
                'sport and is published in its specification. Each seat also '
                'has a practice world, a private copy of the match world that it can reset and, in most sports, query for the '
                'true state, with a black-box practice player where the sport has one.</p>'
                f'<p><a class="link" href="{u("sports/")}">Each sport page shows what its seat receives and sends →</a></p>'))

    # 3 Real robots
    s3 = (two(chain_svg(), chain_svg(phone=True), "pt-fig--chain")
          + '<p class="pt-cap">The humanoids&rsquo; chain; the other robots: Details.</p>'
          + '<p class="pt-def"><b>Realistic robot limits</b> Each body keeps the vendor&rsquo;s model and published limits, enforced by one '
            'robot library. Not modelled: motor heating, bus power, back-EMF braking, unpublished motor curves.</p>'
          + det('<p>Every command passes through the vendor&rsquo;s control loop, the published torque–speed curves and the '
                'actuation latency. Which readings carry noise in which sport: What a program sees, Details. Balls, implements and surfaces are '
                'calibrated against real measurements, and actions that scatter on real robots, such as kicks and racket strokes, '
                'carry seeded execution error. On the humanoids a program may send any non-negative stiffness and damping gains '
                'with feed-forward torques; every torque still passes the motor curve and the torque limit.</p>'
                + limits_table()
                + '<p>Each venue is scaled so that the robot can perform the basic actions of the sport: Badminton scales its court '
                  'lines to 0.4 of their official length, so that a receiver that knows the true state returns at least 90 % of '
                  'legal serves. In Curling the platform pushes robot and stone with the acceleration profile the agent sends.</p>',
                "Details: per robot, venues"))

    # 3b Low-level control (Chi 12-03: its own item; the paper's "Low-level control" paragraph, app. principles)
    s3c = ('<p class="pt-def">A command has the form the real robot accepts. The platform executes it through the robot&rsquo;s '
           'actuator chain, such as the PD loop within the motor curves or the drone&rsquo;s 500 Hz rate loop, and adds nothing: '
           'no player&rsquo;s robot has a walking, balance or get-up controller.</p>' + bodies_list(site)
           + '<p class="pt-def">Seats provide simulators and general-purpose libraries, and no motor skill, reward function, '
             'curriculum or example policy.</p>')
    if not parts_on(site):
        s3 = s3 + f'<div class="pt-sub" id="control"><p class="pt-def"><b>Low-level control</b></p>{s3c}</div>'

    # 4 Framework
    lst = "".join(f'<li><span class="pt-n">{n}</span><b>{E(name)}</b><span>{E(line)}</span></li>' for n, name, line in PIECES)
    s4 = (two(flow_svg(), flow_svg(phone=True), "pt-fig--flow")
          + f'<ol class="pt-seven">{lst}</ol>'
          + det('<p>The pieces meet at three contracts, each versioned and checked by machine. The Host is the same for every '
                'sport; a sport is a plugin that supplies the physics, the referee, the observations and the cameras. A match&rsquo;s '
                'inputs (the fixture) are the task, the player in each seat, the seed, the side that goes first and, in the '
                'Continual format, the state each seat carries in; they never change, and a rerun uses the same inputs. A duel runs on one machine '
                'with 48 virtual CPUs: 16 per seat and 12 for the world. Every model call passes the gateway, the seat&rsquo;s only '
                'route to its model, which records its times, model and tokens.</p>' + contracts_table()
                + '<p>The harness adapters are written against Harbor&rsquo;s agent interface, and every task is also built as a '
                  'package in Harbor&rsquo;s task format.</p>', "Details: the three contracts"))

    # 5 Native C path: a sub-block of Real time (Chi 12-03): the speed-up that lets programs keep up with 1/1 time
    env = doc_link(site, "docs/ENV.md", "Switches and defaults")
    s5 = ('<div class="pt-sub pt-native" id="native"><h3 class="pt-h3">Programs can act on almost every step</h3>'
          f'<p class="pt-one pt-one--s">{NATIVE_LINE}</p>'
          + native_hero()
          + '<p class="pt-cap">Each match record states how often every program acted (actions per step) and the CPU model of the machine.</p>'
          + pts([("c", "In C", "Reply encoding and reading, Wheeled Soccer&rsquo;s physics loop and move planner, the G1 joint PD step."),
                 ("eq", "Same results", "The world&rsquo;s state at every step is identical to the Python path&rsquo;s in two recorded reference matches."),
                 ("back", "Automatic fallback", "If a C module is missing, out of date or switched off, the Python path runs.")])
          + det(NATIVE_FOLD.format(env=env), "Details: what runs in C, how it was checked") + '</div>')

    # 6 When a match is void (limits: tasks/*/taskspec.json realtime limits; framework/judge/checks.py:38-64, 263-292;
    # rules.py:35-61; release test: docs/STANDARDS.md:327-329)
    s6a = ('<p class="pt-cap pt-cap--top">Limits for every real-time match; one breach makes it void</p>' + gauges()
          + '<p class="pt-def"><b>World lag</b> how late a step starts against the wall clock. A late frame or command counts as a '
            'breach only from the third. Curling and Billiards take turns, so only the model-access limit applies there.</p>')
    s6h = '<h3 class="pt-h3 pt-h3--s" id="same-result">Same result on any machine</h3>'
    s6b = (pts([("judge", "Judge", "Replays the sealed record in a new process; the replay must agree with the live match."),
                 ("chip", "Portable arithmetic", "Official matches replay bit for bit on any x86-64 CPU with AVX2 and FMA."),
                 ("seed", "Hidden seeds", "Fixed and committed in public before the first match.")]))
    s6d = (det('<p>A breach is a platform fault: the match ends, is void and is played again on the same seed. Platform faults '
                'are recorded apart from the agent&rsquo;s own failures, such as a crash or a timeout of its program, which stand as '
                'results. When an agent&rsquo;s session ends, its program keeps playing. A missing review never loses.</p>'
                '<p>Release test of a sport (a check of the sport before it is released; it never voids a match): one full '
                'real-time match must show late frames of at most 0.05 %, a world lag under 10 ms for 99 % of steps, no late '
                'commands and a bit-identical replay.</p>'
                '<p>The Judge reads the sealed record and runs no simulator of its own; judging again gives the same verdict. '
                'Random numbers come only from the core, by name, and the state hash covers everything that affects the score. '
                'Official matches use the portable arithmetic mode (AMD Zen and Intel Haswell or newer); the faster native mode '
                'replays bit for bit only on the same CPU model.</p>'
                '<p>A task is identified by a content hash over its specification, its instruction and a lock file that pins every '
                'dependency, container images included. Results with different versions are not ranked together, and played '
                'matches are never re-scored. All players in a sport receive the same seat, compute, preparation time and review '
                'windows. A sport&rsquo;s hidden seeds are revealed after its current board version closes to new entrants.</p>',
                "Details: faults, the release test, reproducibility"))

    s6 = s6a + s6h + s6b + s6d

    # 7 Take part
    from homelayout import _fw_btn  # noqa: PLC0415
    parts = ("A declaration: rule book and deviations, formats, timing, observation fields, tie-breaks, known exploits.",
             "The plugin, with the body from the shared robot library.",
             "A reference player that plays every format from the cameras alone.",
             "The fixed opponents and the practice player.",
             "Tests for each declared exploit; recorded matches replay bit for bit.")
    s7 = (f'<div class="fw-links"><a class="btn btn--light" href="{u("leaderboard/#open-soccer_ssl")}">Enter a model on the open board →</a>'
          + _fw_btn(site, "docs", "Add a sport · docs") + _fw_btn(site, "code", "Code") + '</div>'
          + pts([("robot", "New model", "Plays through the same seat as every agent."),
                 ("plus", "New sport", "One directory with five parts and one check command.")], 2)
          + det('<p>A sport is one directory with five parts:</p>'
                f'<ol class="pt-ol">{"".join(f"<li>{E(x)}</li>" for x in parts)}</ol>'
                '<p>A new sport starts as a copy of a minimal example sport of about 200 lines. One check command verifies the '
                'declaration, runs a generic test suite (determinism, mirror symmetry, the observation list, malformed actions), '
                'replays the recorded matches, measures the first-move and seat advantage and plays the generated tasks: a player '
                'that does nothing must score zero, and the reference player must finish every format.</p>', "Details: what a sport needs"))

    import findings  # noqa: PLC0415  (the side navigation component)
    cb = compute_block(site)
    if parts_on(site):
        return three_parts(site, head, s1, s2, s3, s3c, s4, s5, cb, s6a, s6b, s6d, parts)
    nav = [("realtime", "", "Real time", [("step-loop", "Step loop"), ("native", "Native path")] + ([("compute", "Compute")] if cb else [])),
           ("limits", "", "Robot limits", []), ("sees", "", "What programs see", []), ("framework", "", "Framework", []),
           ("valid", "", "Void matches", [("same-result", "Same result")])]
    secs = "".join([
        sec("realtime", "Real time", "The world runs on the wall clock and never waits; a late program acts less often.", s1 + s5 + cb),
        sec("limits", "Realistic robot limits", PARTS[0][3][1][1], s3),
        sec("sees", "What a program sees", SEES_LINE, s2),
        sec("framework", "Framework", "The pieces that run every match, in this order.", s4),
        sec("valid", VOID_TITLE, VOID_LINE, s6),
    ])
    body = (head + f'<div class="fd-layout pt-layout">{findings.side_nav(nav, "Sections of the page")}<div class="fd-main">{secs}</div></div>'
            + findings.side_js())
    desc = HEAD_DESC
    return PATH, page(site, path=PATH, title="Real-Time Robot Competition Platform", body=body, description=desc,
                      css=("css/platform.css",) + (("css/cl.css",) if take_part_on(site) else ()))
