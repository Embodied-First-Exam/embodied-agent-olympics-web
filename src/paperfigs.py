"""Site versions of the paper's figures, drawn from the paper's own data files (copied unchanged to data/paper/):

overall()  paper Fig. "Overall" (F2g, variant with intervals): medals per format + Bradley-Terry strength on the Elo
           scale with its 95 % interval (dot = official matches, tick = match replays). data/paper/overall_F2g.json
season()   paper Fig. "Adaptive" (a): level of each Continual agent's program after each match of the season.
           data/paper/adaptive.json

No per-model colours (Chi 11-25): one neutral ink, names next to the marks, a single accent only for emphasis."""
from __future__ import annotations

import json

from layout import ROOT, E, Site

NAMES = {"fable52-cc322": "Claude Fable 5.2", "astra-sub": "GPT-6 Astra", "opus": "Claude Opus 5.5", "gemini": "Gemini 4 Argon",
         "kimi": "Kimi 3.1 Pro", "deepseek-flash-sh": "DeepSeek V4.1 Flash", "glm-flash-sh": "GLM 5.3 Flash"}
SHORT = {"fable52-cc322": "Fable", "astra-sub": "Astra", "opus": "Opus", "gemini": "Gemini", "kimi": "Kimi",
         "deepseek-flash-sh": "DeepSeek", "glm-flash-sh": "GLM"}


CSSKEY = {"fable52-cc322": "fable52", "astra-sub": "astra", "opus": "opus", "gemini": "gemini", "kimi": "kimi",
          "deepseek-flash-sh": "deepseek", "glm-flash-sh": "glm"}  # = layout.Site css_key (entry id prefix)


def _lc(e: str) -> str:
    """A model's line colour (the site's model colour set, as CSS variables)."""
    k = CSSKEY.get(e, e)
    return f"var(--m-{k});--ol:var(--m-{k}-ol)"


def _load(name: str) -> dict:
    f = ROOT / "data" / "paper" / name
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def medal_counts(mode: str) -> dict:
    """Gold / silver / bronze per entrant over the paper's medal boards of one format (exhibitions give no medals)."""
    d = _load("overall_F2g.json")
    out = {}
    for k, v in (d.get("medal_rows") or {}).items():
        sport, m = k.split("|")
        if m != mode or v.get("exhibition") or v.get("status") != "final":
            continue
        pod = v.get("podium_corrected") or v.get("podium") or {}
        for place, e in pod.items():
            out.setdefault(e, [0, 0, 0])[int(place) - 1] += 1
    return out


def overall(site: Site) -> str:
    d = _load("overall_F2g.json")
    if not d:
        return ""
    LO, HI, W = 300.0, 1850.0, 260
    sx = lambda v: (v - LO) / (HI - LO) * W  # noqa: E731
    ticks = [400, 700, 1000, 1300, 1600]
    blocks = []
    for mode, title in (("episodic", "Episodic Learning"), ("continual", "Continual Learning")):
        st = d["strength_elo"][mode]
        off, rep = st["official"]["models"], st["replay"]["cell"]["models"]
        med = medal_counts(mode)
        ents = list(off)
        ents.sort(key=lambda e: (-med.get(e, [0, 0, 0])[0], -med.get(e, [0, 0, 0])[1], -med.get(e, [0, 0, 0])[2], -off[e]["elo"]))
        axis = "".join(f'<span style="left:{sx(t) / W * 100:.2f}%">{t}</span>' for t in ticks)
        rows = []
        both = strength_ci(site) == "both"   # Chi 12-03: the replay fit with its 95 % interval too, as in the paper's figure
        for i, e in enumerate(ents):
            o, r = off[e], rep[e]
            g, s_, b = med.get(e, [0, 0, 0])
            if both:
                a_, b_ = sx(r["elo_ci"][0]), sx(r["elo_ci"][1])
                bar = (f'<svg class="of-bar of-bar--both" viewBox="0 0 {W} 30" preserveAspectRatio="none" aria-hidden="true">'
                       + "".join(f'<line x1="{sx(t):.1f}" x2="{sx(t):.1f}" y1="0" y2="30" class="of-g{" of-g--ref" if t == 1000 else ""}"/>' for t in ticks)
                       + f'<rect x="{sx(o["elo_ci"][0]):.1f}" y="5" width="{sx(o["elo_ci"][1]) - sx(o["elo_ci"][0]):.1f}" height="9" rx="4.5" class="of-ci"/>'
                       + f'<line x1="{a_:.1f}" x2="{b_:.1f}" y1="23" y2="23" class="of-rci"/>'
                       + f'<line x1="{a_:.1f}" x2="{a_:.1f}" y1="20" y2="26" class="of-rci"/><line x1="{b_:.1f}" x2="{b_:.1f}" y1="20" y2="26" class="of-rci"/>'
                       + f'<line x1="{sx(r["elo"]):.1f}" x2="{sx(r["elo"]):.1f}" y1="17.5" y2="28.5" class="of-rep"/>'
                       + f'<line x1="{sx(o["elo"]):.1f}" x2="{sx(o["elo"]):.1f}" y1="9.5" y2="9.5" class="of-dot"/></svg>')
            else:
                bar = (f'<svg class="of-bar" viewBox="0 0 {W} 22" preserveAspectRatio="none" aria-hidden="true">'
                       + "".join(f'<line x1="{sx(t):.1f}" x2="{sx(t):.1f}" y1="0" y2="22" class="of-g{" of-g--ref" if t == 1000 else ""}"/>' for t in ticks)
                       + f'<rect x="{sx(o["elo_ci"][0]):.1f}" y="7" width="{sx(o["elo_ci"][1]) - sx(o["elo_ci"][0]):.1f}" height="8" rx="4" class="of-ci"/>'
                       + f'<line x1="{sx(r["elo"]):.1f}" x2="{sx(r["elo"]):.1f}" y1="3" y2="19" class="of-rep"/>'
                       + f'<line x1="{sx(o["elo"]):.1f}" x2="{sx(o["elo"]):.1f}" y1="11" y2="11" class="of-dot"/></svg>')
            rows.append(f'<tr><td class="of-r">{i + 1}</td><td class="of-n">{E(NAMES.get(e, e))}</td>'
                        f'<td class="of-m">{g}</td><td class="of-m">{s_}</td><td class="of-m">{b}</td>'
                        f'<td class="of-s">{bar}</td><td class="of-e">{int(o["elo"] + 0.5)}</td></tr>')
        k = st["official_matches"]
        blocks.append(
            f'<div class="of-blk"><h3>{title}</h3><table class="of"><thead><tr><th></th><th>AI agent</th>'
            f'<th class="of-m"><i class="medal medal--g"></i></th><th class="of-m"><i class="medal medal--s"></i></th><th class="of-m"><i class="medal medal--b"></i></th>'
            f'<th class="of-s"><span class="of-ax">{axis}</span></th><th>Elo</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table><p class="of-k">{len(ents)} agents · 16 medal sports · strength fitted on {k} official duel and team matches</p></div>')
    rkey = ('<span class="k-ph"><i class="of-key-ci"></i>95 % interval</span> <span class="k-ph"><i class="of-key-tick"></i>match replays</span> '
            '<span class="k-ph"><i class="of-key-rci"></i>replay 95 % interval</span>') if both else (
            '<span class="k-ph"><i class="of-key-tick"></i>match replays</span> <span class="k-ph"><i class="of-key-ci"></i>95 % interval</span>')
    rtxt = ("Dot and bar: the fit on official duel and team matches with its 95 % interval; tick and thin line: the same fit on "
            "match replays with its 95 % interval. " if both else "")
    return (f'<figure class="ofig"><div class="of-grid">{"".join(blocks)}</div>'
            f'<figcaption><span class="of-key"><span><i class="of-key-dot"></i>official matches</span> {rkey}</span> Medals on the 16 medal boards of each format, from the final official standings; '
            f'Bradley–Terry strength on an Elo scale (1000 = average entrant). {rtxt}Match replays: the two final programs of each official '
            'match play it again on new seeds, without model access (Checkpoint Evaluation). Claude Fable 5.2 entered Episodic Learning only. Rows: golds, then silvers, '
            'then bronzes, then strength. From the paper\'s overall-results figure.</figcaption></figure>')


def season(site: Site, compact: bool = False, full: bool = False) -> str:
    """Level of each Continual agent's program after each match of its season (paper Fig. Adaptive a)."""
    d = (_load("adaptive.json").get("a_level") or {})
    lines = d.get("lines") or {}
    if not lines:
        return ""
    W, H, L, R, T, B = (470, 215, 38, 150, 8, 32) if compact else ((640, 300, 44, 150, 14, 40) if full else (640, 300, 44, 118, 14, 40))
    n = max(len(v["level_pct"]) for v in lines.values())
    ymax = 60.0
    X = lambda i: L + i / (n - 1) * (W - L - R)  # noqa: E731
    Y = lambda v: T + (1 - v / ymax) * (H - T - B)  # noqa: E731
    g = "".join(f'<line x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" class="cg"/><text x="{L - 8}" y="{Y(t) + 4:.1f}" class="ct" text-anchor="end">{t}%</text>'
                for t in range(0, 61, 10))
    g += "".join(f'<text x="{X(i):.1f}" y="{H - 18}" class="ct" text-anchor="middle">{"Start" if i == 0 else i}</text>' for i in range(n))
    ser, ends = [], []
    for e, v in lines.items():
        pts = v["level_pct"]
        path = "M" + " L".join(f"{X(i):.1f},{Y(p):.1f}" for i, p in enumerate(pts))
        cls = "ss-l ss-l--up" if v.get("measurable") and pts[-1] > pts[0] else "ss-l"
        cls += " ss-l--kimi" if e == "kimi" else ""
        dots = "".join(f'<circle cx="{X(i):.1f}" cy="{Y(p):.1f}" r="3"><title>{E(NAMES.get(e, e))} · {"start" if i == 0 else "after match " + str(i)} · {p:.1f}%</title></circle>'
                       for i, p in enumerate(pts))
        ser.append(f'<g class="{cls}" style="--c:{_lc(e)}"><path class="ss-case" d="{path}"/><path d="{path}"/>{dots}</g>')
        ends.append([Y(pts[-1]), (NAMES.get(e, e) if full else (f'{NAMES.get(e, e)} {pts[-1] - pts[0]:+.0f}' if v.get("measurable") else NAMES.get(e, e))), cls, _lc(e)])
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 13)
    labs = "".join(f'<text x="{W - R + 8}" y="{y + 4:.1f}" class="ct ss-lab{" ss-lab--up" if "up" in c else ""}" style="--c:{lc}">{E(t)}</text>' for y, t, c, lc in ends)
    par = ' preserveAspectRatio="xMidYMid meet"' if compact else ""
    svg = (f'<svg class="chart ss" viewBox="0 0 {W} {H}"{par} role="img" aria-label="Level over the season">{g}{"".join(ser)}{labs}'
           f'<text x="{(L + W - R) / 2:.0f}" y="{H - 5}" class="ct" text-anchor="middle">Program after match n of the season</text></svg>')
    cap = ("Level of each Continual agent's program after each match of its season: the share of points it wins against the same "
           "fixed opponents (scripted levels L1 to L3 and the practice player), averaged over the agent's season sports. "
           "Thicker lines: the three agents whose gain is measurable (95 % interval above zero): Gemini +19 [12, 27], Astra +14 [9, 19], "
           "Kimi +7 [5, 9] points. Checkpoint Evaluation: frozen programs replayed with no model calls. From the paper's Adaptive figure.")
    if compact:
        return f'<div class="g2-measured">{svg}</div>'
    return f'<figure class="ssfig">{svg}<figcaption>{E(cap)}</figcaption></figure>'


def improve(site: Site) -> str:
    """Paper Fig. 'Self-improvement over a season and against the champion software' (fig/F_improve.pdf): (a) the
    season level (data/paper/adaptive.json), (b) the champion-software series (data/paper/improve_b.json)."""
    a = season(site, full=True)
    a = a.replace('<figure class="ssfig">', '<div class="imp-a"><h4>a · Over a season: level against fixed opponents</h4>', 1)
    a = a[:a.rfind('<figcaption>')] + '</div>'
    d = _load("improve_b.json")
    W, H, L, R, T, B = (480, 300, 40, 176, 14, 40)
    X = lambda i: L + (i - 1) / 6 * (W - L - R)  # noqa: E731
    Y = lambda v: T + (1 - v) * (H - T - B)  # noqa: E731
    g = "".join(f'<line x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" class="cg"/><text x="{L - 8}" y="{Y(t) + 4:.1f}" '
                f'class="ct" text-anchor="end">{t:g}</text>' for t in (0, 0.25, 0.5, 0.75, 1))
    g += "".join(f'<text x="{X(i):.1f}" y="{H - 18}" class="ct" text-anchor="middle">{i}</text>' for i in range(1, 8))
    ser, ends = [], []
    for q, ag in enumerate(d.get("agents") or []):
        v = ag["v"]
        path = "M" + " L".join(f"{X(i + 1):.1f},{Y(m[0]):.1f}" for i, m in enumerate(v))
        dots = "".join(f'<circle cx="{X(i + 1):.1f}" cy="{Y(m[0]):.1f}" r="3.2"><title>{E(ag["name"])} · version {i + 1} · '
                       f'{m[0]:.2f} [{m[1]:.2f}, {m[2]:.2f}]</title></circle>' for i, m in enumerate(v))
        bx = X(7) + 10 + 6 * q
        bar = f'<line x1="{bx:.1f}" x2="{bx:.1f}" y1="{Y(v[-1][1]):.1f}" y2="{Y(v[-1][2]):.1f}" class="imp-ci"/>'
        ser.append(f'<g class="imp-l imp-{E(ag["key"])}"><path d="{path}"/>{dots}{bar}</g>')
        ends.append([Y(v[-1][0]), f'{ag["name"]} {v[-1][0]:.2f}', ag["key"]])
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 14)
    labs = "".join(f'<text x="{X(7) + 30:.1f}" y="{y + 4:.1f}" class="ct imp-lab imp-{k}">{E(t)}</text>' for y, t, k in ends)
    b = (f'<div class="imp-b"><h4>b · Series agents v champion software</h4><svg class="chart ss imp" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Score of each saved version against the champion software">{g}{"".join(ser)}{labs}'
         f'<text x="{(L + W - R) / 2:.0f}" y="{H - 5}" class="ct" text-anchor="middle">Version saved after match n</text></svg></div>')
    cap = ("(a) Level of each Continual agent's program after each match of its season: the share of points it wins against the "
           "same fixed opponents. Gemini 4 Argon gains +19 [12, 27] points, GPT-6 Astra +14 [9, 19] and Kimi 3.1 Pro +7 [5, 9] "
           "(thicker lines); the other three show no measurable change. (b) Score against the champion software of the version "
           "each series agent saves after each match: eight offline games, bars on the right the 95 % interval of version 7. "
           "GPT-6.2 Astra rises from 0.06 to 0.50 (+0.44 [0.06, 0.75]); Claude Fable 5.2 and Gemini 4 Carbon gain +0.06 [0, 0.19]. "
           "From the paper's figure.")
    return (f'<figure class="ssfig impfig"><p class="pf-hint">Swipe the season chart sideways →</p><div class="imp-row">{a}{b}</div>'
            f'<figcaption>{E(cap)}</figcaption></figure>')


def season_mini() -> str:
    """The season curve alone, for the home page's One season panel."""
    return season(None, compact=True)


# ---------------------------------------------------------------- strength tab (leaderboards): one format's Bradley-Terry Elo


def strength_ci(site: Site | None) -> str:
    """Which intervals the Strength view draws (site.json strength_ci, EO_STRENGTH_CI for preview builds): "official"
    (default: the official fit's 95 % interval; the replay fit as a tick) or "both" (the replay fit also with its own
    95 % interval, a thin capped line under the official bar, as the paper's figure draws it)."""
    import os  # noqa: PLC0415
    v = os.environ.get("EO_STRENGTH_CI") or ((site.cfg.get("strength_ci") if site else None) or "official")
    return "both" if str(v).strip().lower() == "both" else "official"


def replay_coverage(mode: str) -> dict:
    """Counted match-replay games of the replay fit (data/paper/replay_coverage.json, from tools/replay_coverage.py)."""
    return (_load("replay_coverage.json").get("episodic" if mode == "episodic" else "continual")) or {}


def strength(site: Site, mode: str) -> str:
    """The Strength tab of one leaderboard (paper Fig. Overall b): Bradley-Terry Elo; dot + bar = the official fit and its
    95 % interval, accent tick = the replay fit's rating (with strength_ci "both" also the replay fit's 95 % interval as a
    thin capped line). Rows by strength. Same row system as the medal board (src/boards.py: rank, vendor logo + name,
    values in the medal-count style; Chi 11-26). The Elo and 95 % columns are the official fit's."""
    from layout import model_logo, model_name  # noqa: PLC0415
    d = _load("overall_F2g.json")
    if not d:
        return ""
    both = strength_ci(site) == "both"
    LO, HI, W = 300.0, 1850.0, 260
    sx = lambda v: (v - LO) / (HI - LO) * W  # noqa: E731
    ticks = [400, 700, 1000, 1300, 1600]
    st = d["strength_elo"][mode]
    off, rep = st["official"]["models"], st["replay"]["cell"]["models"]
    ents = sorted(off, key=lambda e: -off[e]["elo"])
    by = {m["name"]: m for m in site.models}
    axis = "".join(f'<span style="left:{sx(t) / W * 100:.2f}%">{t}</span>' for t in ticks)
    rnd = lambda v: int(v + 0.5)  # noqa: E731  (half up, as the paper)
    rows = []
    for i, e in enumerate(ents):
        o, r = off[e], rep[e]
        name = NAMES.get(e, e)
        m = by.get(name)
        who = (f'{model_logo(site, m)}<strong>{E(model_name(m))}</strong>' if m else f'<strong>{E(name)}</strong>')
        grid = "".join(f'<line x1="{sx(t):.1f}" x2="{sx(t):.1f}" y1="0" y2="30" class="of-g{" of-g--ref" if t == 1000 else ""}"/>' for t in ticks)
        if both:  # official bar + dot above, replay line (caps) + tick below
            a, b = sx(r["elo_ci"][0]), sx(r["elo_ci"][1])
            marks = (f'<rect x="{sx(o["elo_ci"][0]):.1f}" y="5" width="{sx(o["elo_ci"][1]) - sx(o["elo_ci"][0]):.1f}" height="9" rx="4.5" class="of-ci"/>'
                     f'<line x1="{a:.1f}" x2="{b:.1f}" y1="23" y2="23" class="of-rci"/>'
                     f'<line x1="{a:.1f}" x2="{a:.1f}" y1="20" y2="26" class="of-rci"/><line x1="{b:.1f}" x2="{b:.1f}" y1="20" y2="26" class="of-rci"/>'
                     f'<line x1="{sx(r["elo"]):.1f}" x2="{sx(r["elo"]):.1f}" y1="17.5" y2="28.5" class="of-rep"/>'
                     f'<line x1="{sx(o["elo"]):.1f}" x2="{sx(o["elo"]):.1f}" y1="9.5" y2="9.5" class="of-dot"/>')
        else:
            marks = (f'<rect x="{sx(o["elo_ci"][0]):.1f}" y="10" width="{sx(o["elo_ci"][1]) - sx(o["elo_ci"][0]):.1f}" height="10" rx="5" class="of-ci"/>'
                     f'<line x1="{sx(r["elo"]):.1f}" x2="{sx(r["elo"]):.1f}" y1="4" y2="26" class="of-rep"/>'
                     f'<line x1="{sx(o["elo"]):.1f}" x2="{sx(o["elo"]):.1f}" y1="15" y2="15" class="of-dot"/>')
        bar = f'<svg class="of-bar sdb-bar{" sdb-bar--both" if both else ""}" viewBox="0 0 {W} 30" preserveAspectRatio="none" aria-hidden="true">{grid}{marks}</svg>'
        ci = f'{rnd(o["elo_ci"][0])}–{rnd(o["elo_ci"][1])}'
        lab = f'official 95 % interval {ci}; Checkpoint Evaluation {rnd(r["elo"])}' + (f', 95 % interval {rnd(r["elo_ci"][0])}–{rnd(r["elo_ci"][1])}' if both else "")
        rows.append(f'<div class="mdb-row sdb-row{" is-1" if i == 0 else ""}" role="row">'
                    f'<span class="mdb-rank" role="cell">{i + 1}</span><span class="mdb-who" role="rowheader">{who}</span>'
                    f'<span class="sdb-chart" role="cell" aria-label="{lab}">{bar}</span>'
                    f'<span class="mdb-n sdb-elo" role="cell">{rnd(o["elo"])}</span><span class="sdb-ci" role="cell">{ci}</span></div>')
    head = (f'<div class="mdb-row mdb-head sdb-row sdb-head" role="row"><span role="columnheader"><span class="sr">Rank</span></span>'
            f'<span role="columnheader"><span class="sr">AI agent</span></span><span class="sdb-chart" aria-hidden="true"><span class="of-ax">{axis}</span></span>'
            f'<span class="sdb-h sdb-h--n" role="columnheader">Elo</span><span class="sdb-h sdb-h--n" role="columnheader">95 %</span></div>')
    cov = replay_coverage(mode)
    games = f' on {cov["replay_games"]:,} replay games' if cov.get("replay_games") else ""
    if both:
        key = ('<i class="of-key-dot"></i>official <i class="of-key-ci"></i>95 % <i class="of-key-tick"></i>Checkpoint Evaluation '
               '<i class="of-key-rci"></i>95 %')
        rep_s = (f'Tick and thin line: Checkpoint Evaluation, the same fit{games}, with its 95 % interval; the two Final programs '
                 'of each match play it again on new seeds, without model access.')
    else:
        key = '<i class="of-key-dot"></i>official <i class="of-key-ci"></i>95 % interval <i class="of-key-tick"></i>Checkpoint Evaluation'
        rep_s = (f'Tick: Checkpoint Evaluation, the same fit{games}, when the two Final programs of each match play it again '
                 'on new seeds, without model access.')
    return (f'<div class="mdb sdb" role="table" aria-label="Strength: Bradley–Terry Elo">{head}{"".join(rows)}</div>'
            f'<p class="of-k sdb-k"><span class="of-key">{key}</span>'
            f'Bradley–Terry strength on an Elo scale (1000 = average entrant), fitted on the {st["official_matches"]} official duel and team '
            f'matches: dot, bar (95 % interval) and the numbers. {rep_s}</p>')


# ---------------------------------------------------------------- Physical (paper Fig. Physical a-d, data/paper/physical.json)


PNAME = {"fable": "Claude Fable 5.2", "astra-sub": "GPT-6 Astra", "opus": "Claude Opus 5.5", "gemini": "Gemini 4 Argon",
         "kimi": "Kimi 3.1 Pro", "deepseek-flash-sh": "DeepSeek V4.1 Flash", "glm-flash-sh": "GLM 5.3 Flash"}  # full names (SITECL 12-02)


def physical(site: Site) -> str:
    d = _load("physical.json")
    if not d:
        return ""
    W = 160
    ms = d["models"]
    head = "".join(f'<th class="pf-h">{E(p["title"].replace("State est.", "State estimation"))}<small>{p["n_sports"]} sports · 0 to 100</small></th>' for p in d["panels"])
    rows = []
    for m in ms:
        cells = []
        for p in d["panels"]:
            a = p["agents"].get(m["id"])
            if not a:
                cells.append('<td></td>')
                continue
            x = lambda v: v / 100 * W  # noqa: E731
            dots = "".join(f'<line x1="{x(t["score"]):.1f}" x2="{x(t["score"]):.1f}" y1="11" y2="11" class="pf-sd"/>' for t in a["dots"])
            svg = (f'<svg class="pf-bar" viewBox="-6 0 {W + 12} 22" preserveAspectRatio="none" aria-hidden="true">'
                   f'<line x1="0" x2="{W}" y1="11" y2="11" class="of-g"/>{dots}'
                   f'<line x1="{x(a["ci95"][0]):.1f}" x2="{x(a["ci95"][1]):.1f}" y1="11" y2="11" class="pf-ci"/>'
                   f'<line x1="{x(a["mean"]):.1f}" x2="{x(a["mean"]):.1f}" y1="11" y2="11" class="of-dot"/></svg>')
            cells.append(f'<td class="pf-c">{svg}<b>{a["mean"]:.0f}</b></td>')
        rows.append(f'<tr><td class="of-n">{E(PNAME.get(m["id"], m["short"]))}</td>{"".join(cells)}</tr>')
    return (f'<figure class="pfig"><p class="pf-hint">Swipe the table for Execution and Outcome →</p><div class="pf-wrap"><table class="pf"><thead><tr><th></th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
            '<figcaption>Four aspects of physical skill in real-time play, one score per sport and aspect (small dots), their mean '
            '(large dot and number) and its 95 % interval over sports. 0 = no better than the program\'s own control, 100 = ideal '
            '(for speeds, our reference program); outcome = whether the action succeeds. From the paper\'s Physical figure (a)–(d).</figcaption></figure>')


# ---------------------------------------------------------------- Competitive (paper Fig. Competitive a-b, data/paper/competitive.json)


CNAME = {"Fable 5.2": "Claude Fable 5.2", "Astra": "GPT-6 Astra", "Opus 5.5": "Claude Opus 5.5", "Gemini": "Gemini 4 Argon",
         "Kimi": "Kimi 3.1 Pro", "DeepSeek": "DeepSeek V4.1 Flash", "GLM": "GLM 5.3 Flash"}


def competitive(site: Site) -> str:
    d = _load("competitive.json")
    if not d:
        return ""
    f = d["funnel"]
    bars = "".join(f'<div class="cf-r"><span class="cf-l">{E(r[0].upper() + r[1:])}</span><span class="cf-b"><i style="width:{100 * k / f["n"]:.1f}%"></i></span>'
                   f'<b>{100 * k / f["n"]:.0f} %</b><small>{k} of {f["n"]}</small></div>' for r, k in zip(f["rungs"], f["k"]))
    asg = []
    for r in d["rows"]:
        c = r["cells"]["collab"]
        val = f'{100 * c["k"] / c["n"]:.0f} %' if c["n"] >= 10 else "too few"
        w = 100 * c["k"] / c["n"] if c["n"] >= 10 else 0
        asg.append(f'<div class="cf-r"><span class="cf-l">{E(CNAME.get(r["model"], r["model"]))}</span><span class="cf-b cf-b--s"><i style="width:{w:.1f}%"></i></span>'
                   f'<b>{val}</b><small>{c["k"]} of {c["n"]} goals</small></div>')
    return (f'<figure class="cfig2"><div class="cf-grid"><div><h4>Opponent modeling · {f["n"]} Episodic seat-matches</h4>{bars}</div>'
            f'<div><h4>Wheeled-soccer goals after an assist</h4>{"".join(asg)}</div></div>'
            '<figcaption>Opponent modeling: Episodic seat-matches in which the agent notices how the opponent plays, analyzes it correctly, fields a changed '
            'program, and fields one that wins more points (each step counts only when the previous one holds). Goals after an assist: share of each agent\'s '
            'wheeled-soccer goals that follow an assist. From the paper\'s Competitive figure (a)–(b).</figcaption></figure>')


# ---------------------------------------------------------------- Engineering (paper Fig. Engineering a-b, data/paper/engineering.json = the
# figure build inputs from the paper repo, arxiv/figure_scripts/F_engineering_v2/kit/data.js + sport.js)

ENAME = CNAME  # full model names on the labels (SITECL 12-02; were Fable, Astra, Opus ...)
EPLACE = {"Fable 5.2": (-9, 4, "end"), "Opus 5.5": (-9, 4, "end"), "Gemini": (-9, 4, "end"), "Astra": (9, 4, "start"),
          "Kimi": (9, 4, "start"), "DeepSeek": (-4, -12, "start"), "GLM": (9, 16, "start")}
EGROUP = {"loco": "Locomotion", "throw": "Throwing", "ball": "Ball skills"}


def engineering(site: Site) -> str:
    import math
    d = _load("engineering.json")
    if not d:
        return ""
    # (a) Final level against cost per seat-match, log x; vertical line = 95 % interval of the level
    W, H, L, R, T, B = 560, 360, 52, 96, 16, 52
    lx = lambda c: L + (math.log10(c) - math.log10(0.25)) / (math.log10(100) - math.log10(0.25)) * (W - L - R)  # noqa: E731
    ly = lambda v: T + (1 - v / 70) * (H - T - B)  # noqa: E731
    g = "".join(f'<line x1="{L}" x2="{W - R}" y1="{ly(v):.1f}" y2="{ly(v):.1f}" class="eg-g"/><text x="{L - 8}" y="{ly(v) + 4:.1f}" class="eg-t" text-anchor="end">{v}%</text>'
                for v in (0, 20, 40, 60))
    g += "".join(f'<line x1="{lx(c):.1f}" x2="{lx(c):.1f}" y1="{T}" y2="{H - B}" class="eg-g"/><text x="{lx(c):.1f}" y="{H - B + 18}" class="eg-t" text-anchor="middle">${c:g}</text>'
                 for c in (1, 10, 100))
    g += f'<text x="{(L + W - R) / 2:.0f}" y="{H - 10}" class="eg-t" text-anchor="middle">Cost per seat-match (US$, log scale)</text>'
    g += f'<text x="14" y="{(T + H - B) / 2:.0f}" class="eg-t" text-anchor="middle" transform="rotate(-90 14 {(T + H - B) / 2:.0f})">Final level</text>'
    pts = ""
    for r in d["a"]:
        x, y = lx(r["cost"]), ly(r["final"])
        lo, hi = ly(r["final_ci"][0]), ly(r["final_ci"][1])
        dx, dy, anc = EPLACE.get(r["name"], (9, 4, "start"))
        cost = f'{r["cost"]:.2f}' if r["cost"] < 2 else f'{r["cost"]:.0f}'
        pts += (f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{lo:.1f}" y2="{hi:.1f}" class="eg-ci"/><circle cx="{x:.1f}" cy="{y:.1f}" r="5" class="eg-d"/>'
                f'<text x="{x + dx:.1f}" y="{y + dy:.1f}" class="eg-l" text-anchor="{anc}">{E(ENAME.get(r["name"], r["name"]))} · ${cost} · {r["final"]:.0f}%</text>')
    sva = f'<svg class="eg-svg" viewBox="0 0 {W} {H}" width="{W}" role="img" aria-label="Final level against cost">{g}{pts}</svg>'
    # (b) share of preparation time with the seat's GPU busy, by sport, grouped
    rows, grp = [], None
    order = ["loco", "throw", "ball"]
    sp = sorted(({**x, "group": "throw" if x["id"].startswith("javelin") else x["group"]} for x in d["b"]),
                key=lambda x: (order.index(x["group"]), -x["pct"]))
    for x in sp:
        if x["group"] != grp:
            grp = x["group"]
            rows.append(f'<div class="eb-h">{EGROUP[grp]}</div>')
        rows.append(f'<div class="cf-r eb-r"><span class="cf-l">{E(x["name"])}</span><span class="cf-b"><i class="{"is-loco" if grp != "ball" else ""}" style="width:{x["pct"] / 80 * 100:.1f}%"></i></span>'
                    f'<b>{x["pct"]:.0f} %</b></div>')
    _ = rows  # panel (b) of the older figure version is no longer in the paper (SITECL 12-02): panel (a) only
    return (f'<figure class="cfig2 efig2 efig2--a"><div><h4>Final level against cost per Episodic seat-match</h4>{sva}</div>'
            '<figcaption>Level of the Final program: share of points against the fixed opponents, pooled over seven real-time '
            'Episodic duel and team sports, with its 95 % interval; cost: median list-price cost of one Episodic seat-match. '
            'Redrawn from the inputs of the paper\'s Engineering figure, panel (a).</figcaption></figure>')


# ---------------------------------------------------------------- Adaptive (b): self-assessments v replay


def adaptive_b(site: Site) -> str:
    b = (_load("adaptive.json").get("b") or {}).get("rows", {}).get("improved")
    if not b:
        return ""
    n = b["n"]
    seg = "".join(f'<i class="ab-{k}" style="width:{100 * b[k] / n:.1f}%"></i>' for k in ("better", "none", "worse"))
    return (f'<figure class="abfig"><h4>{n} self-assessments that claim an improvement, by the change replay measures</h4>'
            f'<div class="ab-bar">{seg}</div><p class="ab-leg"><span><i class="ab-better"></i>measured gain {b["better"]}</span>'
            f'<span><i class="ab-none"></i>no measurable change {b["none"]}</span><span><i class="ab-worse"></i>measured loss {b["worse"]}</span></p>'
            '<figcaption>From the paper\'s Adaptive figure (b).</figcaption></figure>')


# ---------------------------------------------------------------- small thumbnails for the home row


def thumb_season() -> str:
    d = (_load("adaptive.json").get("a_level") or {}).get("lines") or {}
    W, H = 200, 90
    out = []
    for e, v in d.items():
        pts = v["level_pct"]
        n = len(pts)
        path = "M" + " L".join(f"{6 + i / (n - 1) * (W - 12):.1f},{H - 6 - p / 60 * (H - 12):.1f}" for i, p in enumerate(pts))
        up = v.get("measurable") and pts[-1] > pts[0]
        out.append(f'<path d="{path}" class="th-l{" th-l--up" if up else ""}"/>')
    return f'<svg class="th" viewBox="0 0 {W} {H}" aria-hidden="true">{"".join(out)}</svg>'


def thumb_funnel() -> str:
    f = _load("competitive.json").get("funnel") or {}
    if not f:
        return ""
    W, H = 200, 90
    bw = (W - 30) / len(f["k"])
    out = "".join(f'<rect x="{10 + i * (bw + 3.3):.1f}" y="{H - 6 - k / f["n"] * (H - 14):.1f}" width="{bw:.1f}" height="{k / f["n"] * (H - 14):.1f}" class="th-b{" th-b--a" if i == len(f["k"]) - 1 else ""}"/>'
                  for i, k in enumerate(f["k"]))
    return f'<svg class="th" viewBox="0 0 {W} {H}" aria-hidden="true">{out}</svg>'


def thumb_strength() -> str:
    d = _load("overall_F2g.json")
    if not d:
        return ""
    off = d["strength_elo"]["episodic"]["official"]["models"]
    W, H = 200, 90
    ents = sorted(off, key=lambda e: -off[e]["elo"])
    out = "".join(f'<line x1="{6 + (off[e]["elo_ci"][0] - 400) / 1300 * (W - 12):.1f}" x2="{6 + (off[e]["elo_ci"][1] - 400) / 1300 * (W - 12):.1f}" '
                  f'y1="{10 + i * 11}" y2="{10 + i * 11}" class="th-ci"/><circle cx="{6 + (off[e]["elo"] - 400) / 1300 * (W - 12):.1f}" cy="{10 + i * 11}" r="3.2" class="th-d"/>'
                  for i, e in enumerate(ents))
    return f'<svg class="th" viewBox="0 0 {W} {H}" aria-hidden="true">{out}</svg>'


# ---------------------------------------------------------------- home Findings section: the three figures, drawn at 1:1 for a
# ~400 px column (viewBox 400 wide), so text stays >= 12 px at 1440


def home_strength() -> str:
    """Bradley-Terry Elo of both formats per agent: filled dot = Episodic, ring = Continual; line = 95 % interval."""
    d = _load("overall_F2g.json")
    if not d:
        return ""
    ep, co = (d["strength_elo"][m]["official"]["models"] for m in ("episodic", "continual"))
    W, H, L, R, T = 400, 330, 78, 14, 34
    LO, HI = 350, 1700
    x = lambda v: L + (v - LO) / (HI - LO) * (W - L - R)  # noqa: E731
    ents = sorted(ep, key=lambda e: -ep[e]["elo"])
    rh = (H - T - 30) / len(ents)
    out = [f'<text x="{L}" y="14" class="hfx-t">● Episodic</text><text x="{L + 92}" y="14" class="hfx-t">○ Continual</text>'
           f'<text x="{W - R}" y="14" class="hfx-t" text-anchor="end">Elo</text>']
    for t in (400, 1000, 1600):
        out.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{T - 8}" y2="{H - 28}" class="hfx-g{" hfx-g--r" if t == 1000 else ""}"/>'
                   f'<text x="{x(t):.1f}" y="{H - 10}" class="hfx-t" text-anchor="middle">{t}</text>')
    for i, e in enumerate(ents):
        y = T + rh * i + rh / 2
        out.append(f'<text x="{L - 10}" y="{y + 4.5:.1f}" class="hfx-l" text-anchor="end">{E(SHORT.get(e, e))}</text>')
        for src, cls, dy in ((ep, "hfx-d", -4), (co, "hfx-o", 4)):
            if e in src:
                v = src[e]
                out.append(f'<line x1="{x(v["elo_ci"][0]):.1f}" x2="{x(v["elo_ci"][1]):.1f}" y1="{y + dy:.1f}" y2="{y + dy:.1f}" class="hfx-ci"/>'
                           f'<circle cx="{x(v["elo"]):.1f}" cy="{y + dy:.1f}" r="5" class="{cls}"/>')
    return f'<svg class="hfx" viewBox="0 0 {W} {H}" role="img" aria-label="Strength in both formats">{"".join(out)}</svg>'


def home_funnel() -> str:
    """Opponent modeling: the four steps, share of the 515 Episodic seat-matches."""
    f = _load("competitive.json").get("funnel") or {}
    if not f:
        return ""
    W, H, T, B = 400, 330, 34, 46
    labs = ["Notice", "Analyze", "Change", "Wins more"]
    bw = 70
    gap = (W - 4 * bw) / 5
    out = [f'<text x="0" y="14" class="hfx-t">Share of {f["n"]} Episodic seat-matches</text>',
           f'<line x1="0" x2="{W}" y1="{H - B}" y2="{H - B}" class="hfx-g"/>']
    for i, k in enumerate(f["k"]):
        pct = 100 * k / f["n"]
        h = pct / 100 * (H - T - B - 24)
        x0 = gap + i * (bw + gap)
        out.append(f'<rect x="{x0:.1f}" y="{H - B - h:.1f}" width="{bw}" height="{h:.1f}" class="hfx-b{" hfx-b--a" if i == 3 else ""}"/>'
                   f'<text x="{x0 + bw / 2:.1f}" y="{H - B - h - 8:.1f}" class="hfx-v" text-anchor="middle">{pct:.0f} %</text>'
                   f'<text x="{x0 + bw / 2:.1f}" y="{H - B + 20:.1f}" class="hfx-l" text-anchor="middle">{labs[i]}</text>')
    return f'<svg class="hfx" viewBox="0 0 {W} {H}" role="img" aria-label="Opponent modeling steps">{"".join(out)}</svg>'


def home_season() -> str:
    """Level over the Continual season per agent; the three measurable gains in the accent, names at the line ends."""
    lines = (_load("adaptive.json").get("a_level") or {}).get("lines") or {}
    if not lines:
        return ""
    W, H, L, R, T, B = 400, 330, 34, 104, 20, 30
    n = max(len(v["level_pct"]) for v in lines.values())
    X = lambda i: L + i / (n - 1) * (W - L - R)  # noqa: E731
    Y = lambda v: T + (1 - v / 60) * (H - T - B)  # noqa: E731
    out = [f'<line x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" class="hfx-g"/><text x="{L - 6}" y="{Y(t) + 4:.1f}" class="hfx-t" text-anchor="end">{t}</text>'
           for t in (0, 20, 40, 60)]
    out.append(f'<text x="{L}" y="{H - 8}" class="hfx-t">start</text><text x="{W - R}" y="{H - 8}" class="hfx-t" text-anchor="end">match 7</text>'
               f'<text x="{L}" y="10" class="hfx-t">% of points v fixed opponents</text>')
    ends = []
    for e, v in lines.items():
        pts = v["level_pct"]
        up = v.get("measurable") and pts[-1] > pts[0]
        d_ = "M" + " L".join(f"{X(i):.1f},{Y(p):.1f}" for i, p in enumerate(pts))
        out.append(f'<path d="{d_}" class="hfx-case{" hfx-case--on" if e == "kimi" else ""}"/>'
                   f'<path d="{d_}" class="hfx-ln{" hfx-ln--a" if up else ""}" style="--c:{_lc(e)}"/>')
        ends.append([Y(pts[-1]), SHORT.get(e, e), up, _lc(e)])
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 14)
    out += [f'<text x="{W - R + 6}" y="{y + 4:.1f}" class="hfx-l hfx-l--c{" hfx-l--a" if up else ""}" style="--c:{lc}">{E(nm)}</text>' for y, nm, up, lc in ends]
    return f'<svg class="hfx" viewBox="0 0 {W} {H}" role="img" aria-label="Level over the season">{"".join(out)}</svg>'


# ---------------------------------------------------------------- home Findings cards: one small figure per capability (Chi 12-03)
# Each draws the card's own claim from the paper's data; every number equals the paper's (sources in the docstrings).
CW, CH = 320, 190


def _svg(body: str, label: str, title: bool = False) -> str:
    t = f'<title>{E(label)}</title>' if title else ""
    return f'<svg class="hfx hfx--card" viewBox="0 0 {CW} {CH}" role="img" aria-label="{E(label)}">{t}{body}</svg>'


def card_engineering() -> str:
    """89 of 98 decisive Episodic matches whose Initial levels differ are won by the side with the higher Initial level
    (paper: abstract, intro 'Engineering', 4.2 'Almost every agent delivers a valid system')."""
    won, n = 89, 98
    cols, sz, gap = 14, 13, 3
    out = [f'<text x="0" y="12" class="hfx-t">{n} decisive matches, Initial levels differ</text>']
    for k in range(n):
        x, y = (k % cols) * (sz + gap), 26 + (k // cols) * (sz + gap)
        out.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="2.5" class="{"hfx-b--a" if k < won else "hfx-b"}"/>')
    lx = cols * (sz + gap) + 10
    out.append(f'<text x="{lx}" y="46" class="hfx-v hfx-v--a">{won}</text><text x="{lx}" y="62" class="hfx-t">higher</text>'
               f'<text x="{lx}" y="76" class="hfx-t">Initial level</text><text x="{lx}" y="90" class="hfx-t">wins</text>'
               f'<text x="{lx}" y="128" class="hfx-v">{n - won}</text><text x="{lx}" y="144" class="hfx-t">the other</text>'
               f'<text x="{lx}" y="158" class="hfx-t">side wins</text>')
    return _svg("".join(out), "89 of 98 matches won by the side with the higher Initial level")


def card_adaptive() -> str:
    """GPT-6.2 Astra against the champion software: live matches (loses five, wins 2:0 and 4:1) and the offline score of
    the version saved after each match (0.06 ... 0.50; data/paper/improve_b.json = the paper's figure values)."""
    d = _load("improve_b.json")
    g = next((a for a in d.get("agents", []) if a["key"] == "gpt62"), None)
    live = d.get("live_gpt62") or {}
    if not g or not live:
        return ""
    L, R, T, B = 30, 22, 14, 52   # 12-03 (Chi): no caption above or below the mini
    X = lambda i: L + i * (CW - L - R) / 6  # noqa: E731
    Y = lambda v: T + (1 - v / 0.55) * (CH - T - B)  # noqa: E731
    out = []
    for t in (0, 0.5):
        out.append(f'<line x1="{L}" x2="{CW - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" class="hfx-g"/><text x="{L - 6}" y="{Y(t) + 4:.1f}" class="hfx-l" text-anchor="end">{t:g}</text>')
    v = [m[0] for m in g["v"]]
    out.append('<path d="M' + " L".join(f"{X(i):.1f},{Y(x):.1f}" for i, x in enumerate(v)) + '" class="hfx-ln hfx-ln--a" style="--c:var(--accent)"/>')
    out += [f'<circle cx="{X(i):.1f}" cy="{Y(x):.1f}" r="3.5" class="hfx-d"/>' for i, x in enumerate(v)]
    out.append(f'<text x="{X(6) - 8:.1f}" y="{Y(v[-1]) + 4:.1f}" class="hfx-v hfx-v--a" text-anchor="end">{v[-1]:.2f}</text>')
    out.append(f'<text x="{L + 4}" y="{Y(0.5) + 20:.1f}" class="hfx-l">score of each saved version</text>')
    yb = CH - 30
    for i, (sc, r) in enumerate(zip(live["scores"], live["results"])):
        out.append(f'<rect x="{X(i) - 17:.1f}" y="{yb}" width="34" height="22" rx="4" class="{"hfx-w" if r == "W" else "hfx-lo"}"/>'
                   f'<text x="{X(i):.1f}" y="{yb + 15}" class="hfx-s" text-anchor="middle">{sc}</text>')
    return _svg("".join(out), "GPT-6.2 Astra v champion software, live matches 1 to 7: loses five, then wins 2:0 and 4:1; the "
                "offline score of each saved version rises to 0.50", title=True)


def card_physical() -> str:
    """Per agent: perception (state estimation), prediction and outcome scores, 0 to 100 (paper Fig. Physical a, b, d;
    data/paper/physical.json means). Outcome is the lowest for every agent."""
    d = _load("physical.json")
    if not d:
        return ""
    pan = {p["dim"]: p["agents"] for p in d["panels"]}
    ms = d["models"]
    L, R, T, B = 132, 16, 24, 22   # room for the longest name and the '100' tick inside the viewBox (Chi 12-03)
    X = lambda v: L + v / 100 * (CW - L - R)  # noqa: E731
    rh = (CH - T - B) / len(ms)
    out = [f'<circle cx="6" cy="8" r="4" class="hfx-o"/><text x="14" y="12" class="hfx-t">perceive</text>'
           f'<rect x="74" y="4" width="7" height="7" transform="rotate(45 77.5 7.5)" class="hfx-d"/><text x="86" y="12" class="hfx-t">predict</text>'
           f'<circle cx="141" cy="8" r="4.5" class="hfx-b--a"/><text x="149" y="12" class="hfx-t">outcome</text>']
    for t in (0, 50, 100):
        out.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T}" y2="{CH - B + 2}" class="hfx-g"/>'
                   f'<text x="{X(t):.1f}" y="{CH - 6}" class="hfx-t" text-anchor="middle">{t}</text>')
    for i, m in enumerate(ms):
        y = T + rh * i + rh / 2
        a = {k: pan[k][m["id"]]["mean"] for k in ("state_estimation", "prediction", "outcome")}
        lo, hi = min(a.values()), max(a.values())
        out.append(f'<text x="{L - 8}" y="{y + 4:.1f}" class="hfx-l" text-anchor="end">{E(PNAME.get(m["id"], m["short"]))}</text>'
                   f'<line x1="{X(lo):.1f}" x2="{X(hi):.1f}" y1="{y:.1f}" y2="{y:.1f}" class="hfx-ci"/>'
                   f'<circle cx="{X(a["state_estimation"]):.1f}" cy="{y:.1f}" r="4" class="hfx-o"/>'
                   f'<rect x="{X(a["prediction"]) - 3.5:.1f}" y="{y - 3.5:.1f}" width="7" height="7" transform="rotate(45 {X(a["prediction"]):.1f} {y:.1f})" class="hfx-d"/>'
                   f'<circle cx="{X(a["outcome"]):.1f}" cy="{y:.1f}" r="4.5" class="hfx-b--a"/>')
    return _svg("".join(out), "Per agent: perception, prediction and outcome scores; outcome is lowest for every agent")


def card_competitive() -> str:
    """Opponent modeling, 515 Episodic seat-matches: notice 75 %, analyse correctly 66 %, change the program 26 %, field
    one that wins more points 4 % (paper 4.1 'Agents notice the opponent but rarely act on it', Fig. Competitive a)."""
    f = _load("competitive.json").get("funnel") or {}
    if not f:
        return ""
    labs = ["Notice", "Analyze", "Change", "Wins more"]
    T, B = 4, 30   # 12-03 (Chi): no caption above the mini (the card sentence names the 515 seat-matches)
    bw = 60
    gap = (CW - 4 * bw) / 5
    out = [f'<line x1="0" x2="{CW}" y1="{CH - B}" y2="{CH - B}" class="hfx-g"/>']
    for i, k in enumerate(f["k"]):
        pct = 100 * k / f["n"]
        h = pct / 100 * (CH - T - B - 22)
        x0 = gap + i * (bw + gap)
        out.append(f'<rect x="{x0:.1f}" y="{CH - B - h:.1f}" width="{bw}" height="{h:.1f}" class="hfx-b{" hfx-b--a" if i == 3 else ""}"/>'
                   f'<text x="{x0 + bw / 2:.1f}" y="{CH - B - h - 6:.1f}" class="hfx-v" text-anchor="middle">{pct:.0f} %</text>'
                   f'<text x="{x0 + bw / 2:.1f}" y="{CH - B + 17:.1f}" class="hfx-l" text-anchor="middle">{labs[i]}</text>')
    return _svg("".join(out), f"Share of {f['n']} Episodic seat-matches: notice 75 %, analyze 66 %, change 26 %, wins more points 4 %", title=True)


CARD_FIGS = {"engineering": card_engineering, "adaptive": card_adaptive, "physical": card_physical, "competitive": card_competitive}


# ---------------------------------------------------------------- home Findings card minis, v2 (Chi 12-03): one simple
# graphic per card showing only the card's number sentence, text >= 16 units (about 13 px at 1440)
def _bar(x, y, w, h, frac, cls):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" class="hfy-track"/>'
            f'<rect x="{x}" y="{y}" width="{max(h, w * frac):.1f}" height="{h}" rx="{h / 2}" class="{cls}"/>')


def mini_physical() -> str:
    """Badminton: Fable 5.2 and GPT-6 Astra score 92 on the steps before the outcome, 62 and 52 on the outcome (the 4.1
    takeaway, Physical)."""
    rows = [("Fable 5.2", 92, 62), ("GPT-6 Astra", 92, 52)]
    out = ['<text x="0" y="16" class="hfy-t">Badminton, score out of 100</text>']
    y = 38
    for name, pre, outc in rows:
        out.append(f'<text x="0" y="{y + 12}" class="hfy-l">{E(name)}</text>')
        out.append(_bar(0, y + 20, 250, 14, pre / 100, "hfy-b") + f'<text x="{258}" y="{y + 32}" class="hfy-v">{pre}</text>')
        out.append(_bar(0, y + 40, 250, 14, outc / 100, "hfy-b hfy-b--a") + f'<text x="{258}" y="{y + 52}" class="hfy-v hfy-v--a">{outc}</text>')
        y += 72
    out.append('<rect x="0" y="182" width="12" height="8" rx="4" class="hfy-b"/><text x="17" y="190" class="hfy-k">before the outcome</text>'
               '<rect x="186" y="182" width="12" height="8" rx="4" class="hfy-b hfy-b--a"/><text x="203" y="190" class="hfy-k">outcome</text>')
    return f'<svg class="hfy" viewBox="0 0 320 196" role="img" aria-label="Badminton: Fable 5.2 92 before the outcome, 62 on the outcome; GPT-6 Astra 92 and 52">{"".join(out)}</svg>'


def mini_competitive() -> str:
    """515 Episodic seat-matches: 66 % analyze the opponent correctly, 4 % field a program that wins more points."""
    out = ['<text x="0" y="16" class="hfy-t">Of 515 Episodic seat-matches</text>']
    for i, (lab, pct, cls) in enumerate((("analyze the opponent correctly", 66, "hfy-b"), ("field a program that wins more", 4, "hfy-b hfy-b--a"))):
        y = 40 + i * 74
        out.append(f'<text x="0" y="{y + 12}" class="hfy-l">{E(lab)}</text>' + _bar(0, y + 22, 236, 22, pct / 100, cls)
                   + f'<text x="246" y="{y + 40}" class="hfy-big{" hfy-v--a" if i else ""}">{pct}%</text>')
    return f'<svg class="hfy" viewBox="0 0 320 196" role="img" aria-label="66 percent analyze the opponent correctly; 4 percent field a program that wins more points">{"".join(out)}</svg>'


def mini_engineering() -> str:
    """89 of 98 decisive Episodic matches whose levels differ are won by the side with the higher Initial level."""
    won, n, cols, sz, gap = 89, 98, 14, 12, 3   # 12-03 (Chi): no caption above the mini; the card sentence says 98
    out = [f'<title>{n} decisive Episodic matches whose levels differ: {won} won by the side with the higher Initial level</title>']
    for k in range(n):
        x, y = (k % cols) * (sz + gap), 2 + (k // cols) * (sz + gap)
        out.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" rx="2" class="{"hfy-b hfy-b--a" if k < won else "hfy-track"}"/>')
    lx = cols * (sz + gap) + 14
    out.append(f'<text x="{lx}" y="36" class="hfy-big hfy-v--a">89</text><text x="{lx}" y="60" class="hfy-l">won by the</text>'
               f'<text x="{lx}" y="78" class="hfy-l">higher Initial</text><text x="{lx}" y="96" class="hfy-l">level</text>')
    return f'<svg class="hfy" viewBox="0 0 320 108" role="img" aria-label="89 of 98 decisive matches won by the side with the higher Initial level">{"".join(out)}</svg>'


def mini_adaptive() -> str:
    """GPT-6.2 Astra's seven live matches against the RoboCup champions' software: five losses, then two wins
    (data/paper/improve_b.json live_gpt62)."""
    live = _load("improve_b.json").get("live_gpt62") or {}
    if not live:
        return ""
    out = ['<text x="0" y="16" class="hfy-t">GPT-6.2 Astra v the champions, matches 1 to 7</text>']
    w, g = 40, 5
    for i, (sc, r) in enumerate(zip(live["scores"], live["results"])):
        x = i * (w + g)
        out.append(f'<rect x="{x}" y="44" width="{w}" height="64" rx="6" class="{"hfy-win" if r == "W" else "hfy-loss"}"/>'
                   f'<text x="{x + w / 2}" y="70" text-anchor="middle" class="hfy-r">{"W" if r == "W" else "L"}</text>'
                   f'<text x="{x + w / 2}" y="94" text-anchor="middle" class="hfy-sc">{sc}</text>')
    out.append('<text x="0" y="140" class="hfy-l">five losses,</text><text x="0" y="160" class="hfy-l hfy-l--w">then two wins</text>')
    return f'<svg class="hfy" viewBox="0 0 320 196" role="img" aria-label="Five losses, then two wins against the champion software">{"".join(out)}</svg>'


HOME_MINIS = {"Physical": mini_physical, "Competitive": mini_competitive, "Engineering": mini_engineering, "Adaptive": mini_adaptive}


def card_physical_bars() -> str:
    """Home Physical card (Chi 12-03): Claude Fable 5.2's four Physical scores as four bars, in the style of the
    Competitive card: state estimation, prediction, execution, outcome; each a 0-100 score, the mean over the sports that
    step applies to (10, 9, 14 and 9 sports; data/paper/physical.json = the paper's Figure F_physical, panels a-d)."""
    d = _load("physical.json")
    if not d:
        return ""
    pan = {p["dim"]: p for p in d["panels"]}
    keys = [("state_estimation", ["State", "estimation"]), ("prediction", ["Prediction"]), ("execution", ["Execution"]), ("outcome", ["Outcome"])]
    T, B = 4, 40   # 12-03 (Chi): no caption above the mini; the card sentence says it, the full caption is the SVG's name
    bw = 60
    gap = (CW - 4 * bw) / 5
    out = [f'<line x1="0" x2="{CW}" y1="{CH - B}" y2="{CH - B}" class="hfx-g"/>']
    for i, (k, lab) in enumerate(keys):
        v = pan[k]["agents"]["fable"]["mean"]
        h = v / 100 * (CH - T - B - 22)
        x0 = gap + i * (bw + gap)
        out.append(f'<rect x="{x0:.1f}" y="{CH - B - h:.1f}" width="{bw}" height="{h:.1f}" class="hfx-b{" hfx-b--a" if i == 3 else ""}"/>'
                   f'<text x="{x0 + bw / 2:.1f}" y="{CH - B - h - 6:.1f}" class="hfx-v" text-anchor="middle">{v:.0f}</text>')
        for j, line in enumerate(lab):
            out.append(f'<text x="{x0 + bw / 2:.1f}" y="{CH - B + 17 + j * 14:.1f}" class="hfx-l" text-anchor="middle">{line}</text>')
    return _svg("".join(out), "Claude Fable 5.2, score out of 100, mean over sports (10, 9, 14 and 9 sports): state estimation "
                "81, prediction 88, execution 81, outcome 67", title=True)
