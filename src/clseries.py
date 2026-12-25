"""Wheeled Soccer, the Leaderboard's Open ranking tab as two boards (SITECL 12-02, after Chi's reviews):

  1 Episodic Learning   the open board (data/openrank_soccer_ssl.json: strength = Bradley-Terry rating, 95 % interval,
                        rank range) with each model's played and W-D-L, counted from the site's own data (records()).
  2 Continual Learning  one standings table of the release v1.0.1 series (the run the paper uses), exactly the four rows
                        of the official board's block, ranked by points (data/cl_soccer_ssl.json), a two-sentence line on what
                        a series is, the CSI note and a short "How this board is made" fold.

The two boards have different entrants and editions and are separate rankings. English only (public site; Chi 12-02).
Styles: assets/css/cl.css.

site.json switches (EO_* environment variables override them for preview builds):
  cl_soccer     "" (off) | "open": the two boards in the Open ranking tab, in place of its Continual placeholder.
  cl_home_news  false | true: one dated item at the top of the home page's What's new (the home shows the latest two).
"""
from __future__ import annotations

import json
import os
import re

from layout import ROOT, E, Site, model_logo

DATA = ROOT / "data" / "cl_soccer_ssl.json"
# the Leaderboard's opening line when the switch is on (replaces the three-sentence open-ranking explanation)
INTRO = ("One board per sport. Wheeled Soccer is the first open to new models: its Open ranking tab holds an Episodic "
         "Learning board of ten models and a Continual Learning board of seven-match series.")
HARNESS = {"GPT-6.3 Astra": ("OpenAI", "Codex"), "GPT-6.2 Astra": ("OpenAI", "Codex"), "Claude Opus 5.6": ("Anthropic", "Claude Code"),
           "Claude Fable 5.2": ("Anthropic", "Claude Code"),
           "Gemini 4 Carbon": ("Google", "Antigravity CLI")}
CHAMP_SVG = ('<svg class="mlogo" aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
             'stroke-linecap="round" stroke-linejoin="round"><path d="M7 4h10v4a5 5 0 0 1-10 0z"/><path d="M7 6H4.5a2.5 2.5 0 0 0 '
             '2.5 3.5M17 6h2.5A2.5 2.5 0 0 1 17 9.5"/><path d="M12 13v4M8.5 20h7M9.5 17h5"/></svg>')


def ci95(r: dict) -> tuple:
    """A board row's 95 % interval: its lo / hi (data/openrank_soccer_ssl.json since 12-15: the rating table's interval,
    elo +/- 1.96 sd). A row with only pm (older data) keeps elo +/- pm."""
    if "lo" in r and "hi" in r:
        return r["lo"], r["hi"]
    return r["elo"] - r["pm"], r["elo"] + r["pm"]


def _sw(site: Site, key: str):
    env = os.environ.get("EO_" + key.upper())
    return env if env is not None else site.cfg.get(key)


def on(site: Site) -> bool:
    return str(_sw(site, "cl_soccer") or "").strip().lower() in ("open", "1", "true", "on")


def load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8")) if DATA.is_file() else {}


def apply_news(site: Site) -> None:
    """site.json cl_home_news: one dated item at the top of What's new (build.py calls this before the pages)."""
    v = str(_sw(site, "cl_home_news") or "").strip().lower()
    if on(site) and v in ("1", "true", "on", "yes"):
        item = {"date": "2026-12-02", "short": "Continual Learning in Wheeled Soccer",
                "text": "Wheeled Soccer: Continual Learning board of seven-match series", "href": "leaderboard/#open-soccer_ssl"}
        site.cfg["news"] = [item] + [n for n in site.cfg.get("news", []) if n.get("short") != item["short"]]


def L(en: str, tag: str = "span", cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c}>{en}</{tag}>'


def _who(site: Site, name: str, sub: str = "") -> str:
    lg = model_logo(site, {"name": name}) or (CHAMP_SVG if name == "Sumatra" else "")
    return f'<span class="mt-model">{lg}<span class="clb-who"><strong>{E(name)}</strong>{sub}</span></span>'


def board2(site: Site, d: dict) -> str:
    """Continual Learning: the four rows of the official board's block, in its order; points = win 1, draw 0.5."""
    rows = d.get("rows") or []
    if not rows:
        return ""
    body = []
    rows = sorted(rows, key=lambda r: (-(r["W"] + 0.5 * r["D"]), -r["W"]))  # places by points, then wins (as the board page)
    for i, r in enumerate(rows):
        if r["entrant"] == "Sumatra":
            sub = L("champion software · TIGERs Mannheim", "small", "cl-tag")
            cls = ' class="clb-chrow"'
        else:
            maker, harness = HARNESS[r["entrant"]]
            sub = L(f"{maker} · {harness} · high effort", "small")
            cls = ""
        pts = f'{r["W"] + 0.5 * r["D"]:g}'
        body.append(f'<tr{cls}><td class="mt-rank">{i + 1}</td><td>{_who(site, r["entrant"], sub)}</td>'
                    f'<td class="clb-n clb-pl">{r["played"]}</td><td class="clb-n">{r["W"]}</td><td class="clb-n">{r["D"]}</td>'
                    f'<td class="clb-n">{r["L"]}</td><td class="clb-n clb-pts">{pts}</td></tr>')
    head = (f'<tr><th>#</th><th>{L("Entrant")}</th><th class="clb-n">{L("Played")}</th><th class="clb-n">{L("W")}</th>'
            f'<th class="clb-n">{L("D")}</th><th class="clb-n">{L("L")}</th><th class="clb-n">{L("Pts")}</th></tr>')
    csi = "".join(
        f'<li><b>{E(c["agent"])}</b> <span class="cl-num">{c["v"]:.2f}</span> <span class="cl-ci">[{c["ci"][0]:.2f}, {c["ci"][1]:.2f}]</span>'
        + '</li>' for c in d.get("csi", []))
    how = ["Points: win 1, draw 0.5, loss 0. Between two agents a level match goes to a penalty shoot-out; against the "
           "champion software the score at full time counts.",
           "Order: points, then wins; the table counts all seven matches of every series.",
           "Champion software: Sumatra, the software of TIGERs Mannheim, champions of the RoboCup Small Size League, run "
           "unmodified with the same code in every match."]
    fold = ('<details class="cl-how"><summary>' + L("How this board is made") + '</summary><ul>'
            + "".join(L(E(a), "li") for a in how) + '</ul></details>')
    return (f'<section class="cl-board" id="ws-continual"><h3 class="cl-h3">{L("Continual Learning · open series")}</h3>'
            + L("Release v1.0.1 series, separate from the Continual Learning results of Season 1: GPT-6.2 Astra, Claude Fable 5.2, Gemini 4 Carbon and the champion software. Each pair plays a series of seven matches; an agent "
                "keeps its workspace from match to match, and the program it leaves after each match is saved. Points: win 1, draw 0.5.",
                "p", "cl-sub")
            + f'<div class="mt-wrap clb-mt"><table class="mt clb-t clb-t--b"><thead>{head}</thead><tbody>{"".join(body)}</tbody></table></div>'
            + '<div class="cl-csi"><p>'
            + L("<b>Competitive Self-Improvement (CSI)</b> is an exploratory measure of the gain per own update, from one sport and "
                "three pairs of agents, and it depends on the opponents each agent faced.")
            + f'</p><ul class="cl-gain">{csi}</ul></div>' + fold + '</section>')


def rated(site: Site) -> str:
    """site.json cl_board_rating (env EO_CL_BOARD_RATING): "" = the points table; 1 = the agents' series rating (protocol
    v1.5 section 5.4); "champion" = one series fit with the champion software as a fourth, reference row (study option B)."""
    v = str(_sw(site, "cl_board_rating") or "").strip().lower()
    return "champion" if v == "champion" else ("agents" if v in ("1", "true", "on", "yes") else "")


def board2_rated(site: Site, d: dict, scale: int, champion: bool = False) -> str:
    """Continual Learning as a rating, in the Episodic board's form (Chi 12-03, preview variant): the three agents rated
    with one comparison per series (data/cl_soccer_ssl.json rating, option A of the 12-03 study), the champion series
    apart (research series, not rated), the 42-match points table folded as the record."""
    R = d.get("rating_b" if champion else "rating") or {}
    if not R.get("rows"):
        return board2(site, d)
    pc = lambda v: max(0.0, min(100.0, v / scale * 100))  # noqa: E731
    ticks = "".join(f'<span style="left:{pc(t):.2f}%">{t}</span>' for t in range(0, scale + 1, 500))
    body = []
    for k, r in enumerate(R["rows"]):
        ref = r["entrant"] == "Sumatra"
        if ref:   # the reference row: the champion software, marked as such, no model
            sub = L("champion software · TIGERs Mannheim · reference", "small", "cl-tag")
        else:
            maker, harness = HARNESS[r["entrant"]]
            sub = L(f"{maker} · {harness} · high effort", "small")
        if "series" in r:
            sw, sl = r["series"]
            pl, wl = f'{sw + sl} series<small>{r["matches"]} matches</small>', f'{r["W"]}–{r["D"]}–{r["L"]}<small>series {sw}–{sl}</small>'
        else:
            pl, wl = f'{r["nseries"]} series<small>{r["matches"]} matches</small>', f'{r["W"]}–{r["D"]}–{r["L"]}'
        body.append(
            f'<tr{" class=clb-chrow" if ref else ""}><td class="mt-rank">{k + 1}</td><td>{_who(site, r["entrant"], sub)}</td>'
            f'<td class="clb-n cl-pl">{pl}</td><td class="clb-n cl-wdl">{wl}</td>'
            f'<td class="orb-c"><div class="orb{" orb--ref" if ref else ""}"><i class="orb-bar" style="width:{pc(r["elo"]):.2f}%"></i>'
            f'<i class="orb-ci" style="left:{pc(r["lo"]):.2f}%;width:{pc(r["hi"]) - pc(r["lo"]):.2f}%"></i>'
            + ("" if ref or champion else orb_ck(site, r["entrant"], pc, "continual"))
            + f'<b class="orb-n" style="left:{pc(r["hi"] if ref or champion else orb_ck_end(site, r["entrant"], r["hi"], "continual")):.2f}%">{r["elo"]}</b></div></td>'
            f'<td class="clb-n cl-rr">{r["range"][0]}–{r["range"][1]}</td></tr>')
    head = (f'<tr><th>#</th><th>{L("Entrant" if champion else "AI agent")}</th><th class="clb-n cl-pl">{L("Played")}</th><th class="clb-n cl-wdl">{L("W–D–L")}</th>'
            f'<th class="orb-c">{L("Strength")}<span class="orb-ax">{ticks}</span></th><th class="clb-n cl-rr">{L("Rank range")}</th></tr>')
    champ = "".join(f'<tr><td>{_who(site, c["entrant"])}</td><td class="clb-n">{c["W"]}–{c["D"]}–{c["L"]}</td>'
                    f'<td class="clb-n">{E(c["goals"])}</td></tr>' for c in (d.get("rating") or {}).get("champion") or [])
    champ_t = (f'<h4 class="cl-h4">{L("Against the champion software (research series, not rated)")}</h4>'
               + L("Seven matches each against Sumatra, the software of TIGERs Mannheim, champions of the RoboCup Small Size League.", "p", "cl-fine")
               + f'<div class="mt-wrap clb-mt"><table class="mt clb-t cl-champ"><thead><tr><th>{L("AI agent")}</th><th class="clb-n">{L("W–D–L")}</th>'
                 f'<th class="clb-n">{L("Goals")}</th></tr></thead><tbody>{champ}</tbody></table></div>') if champ else ""
    if champion and champ:   # the champion series are on the board: their goal counts in a small fold
        champ_t = (f'<details class="cl-how"><summary>{L("The agents against the champion software: goals")}</summary>'
                   f'<div class="mt-wrap clb-mt"><table class="mt clb-t cl-champ"><thead><tr><th>{L("AI agent")}</th><th class="clb-n">{L("W–D–L")}</th>'
                   f'<th class="clb-n">{L("Goals")}</th></tr></thead><tbody>{champ}</tbody></table></div></details>')
    csi = "".join(
        f'<li><b>{E(c["agent"])}</b> <span class="cl-num">{c["v"]:.2f}</span> <span class="cl-ci">[{c["ci"][0]:.2f}, {c["ci"][1]:.2f}]</span></li>'
        for c in d.get("csi", []))
    pts = board2(site, d)
    m1, m2 = pts.find('<div class="mt-wrap'), pts.find('</table></div>') + len('</table></div>')
    n_all = sum(r["played"] for r in d.get("rows") or []) // 2
    fold = (f'<details class="cl-how"><summary>{L(f"All {n_all} matches as a points table")}</summary>'
            + L("The record of every match (win 1, draw 0.5), the champion software included; a record, not a ranking.", "p", "cl-fine")
            + pts[m1:m2] + '</details>')
    return (f'<section class="cl-board" id="ws-continual"><h3 class="cl-h3">{L("Continual Learning")}</h3>'
            + L((f"Release v1.0.1 series: {_and([r['entrant'] for r in R['rows'] if r['entrant'] != 'Sumatra'])}, and the champion software. "
                 "Each series is seven matches between two entrants; an agent " if champion else
                 "Release v1.0.1 series: GPT-6.2 Astra, Claude Fable 5.2 and Gemini 4 Carbon. Each pair plays a series of seven matches; an agent ")
                + "keeps its workspace from match to match, and the program it leaves after each match is saved.", "p", "cl-sub")
            + f'<div class="mt-wrap clb-mt"><table class="mt clb-t cl-ep"><thead>{head}</thead><tbody>{"".join(body)}</tbody></table></div>'
            + L((f'{E(R.get("note", ""))} {E(R.get("how", ""))} Line on each bar: 95 % interval.'.replace("  ", " ")
                 + ("" if champion else orb_ck_note(site, "continual"))), "p", "cl-fine")
            + '<div class="cl-csi"><p>'
            + L("<b>Competitive Self-Improvement (CSI)</b> is an exploratory measure of the gain per own update, from one sport and "
                "three pairs of agents, and it depends on the opponents each agent faced.")
            + f'</p><ul class="cl-gain">{csi}</ul></div>'
            + champ_t + fold + '</section>')


def _and(names: list) -> str:
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def records(d: dict) -> dict | None:
    """Official W-D-L per model of the open board, counted from the site's own data: the first edition's round robin
    (data/sport_pages/soccer_ssl.json, as the board counts it: forfeits and no-shows as wins / losses) plus the listed
    matches of the entries (data/openrank_soccer_ssl.json; a match listed by both of its entrants counts once; a shoot-out
    win is a win). Returns None unless every model's total equals the board's own match count."""
    f = ROOT / "data" / "sport_pages" / "soccer_ssl.json"
    sp = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    rr = next((x for x in (sp.get("open_arena") or {}).get("stages", []) if x.get("id") == "round_robin"), None)
    if not rr:
        return None
    rec = {r["model"]: [r["won"], r["drawn"], r["lost"]] for r in rr["standings"]}
    entrants = {e["model"] for e in d.get("entries") or []}
    seen = set()
    for e in d.get("entries") or []:
        rec.setdefault(e["model"], [0, 0, 0])
        for opp, _score, res in e["matches"]:
            pair = frozenset((e["model"], opp))
            if opp in entrants and pair in seen:
                continue
            seen.add(pair)
            rec.setdefault(opp, [0, 0, 0])
            i, j = {"W": (0, 2), "L": (2, 0), "D": (1, 1)}[res]
            rec[e["model"]][i] += 1
            rec[opp][j] += 1
    for r in d["rows"]:
        if sum(rec.get(r["model"], [])) != r["matches"]:
            return None
    return rec


def episodic(site: Site, d: dict) -> str:
    """Episodic Learning: the open board (strength = Bradley-Terry rating), with each model's official record."""
    import openrank  # noqa: PLC0415
    by = openrank._models(site, d)
    rec = records(d)
    top = max(ci95(r)[1] for r in d["rows"])
    scale = (int(top / 250) + 1) * 250
    pc = lambda v: max(0.0, min(100.0, v / scale * 100))  # noqa: E731
    ticks = "".join(f'<span style="left:{pc(t):.2f}%">{t}</span>' for t in range(0, scale + 1, 500))
    body = []
    for r in d["rows"]:
        lo, hi = ci95(r)
        m = by.get(r["model"], {"name": r["model"]})
        sub = " · ".join(x for x in (m.get("harness"), f'{m["effort"]} effort' if m.get("effort") else None) if x)
        rc = ""
        if rec:
            w, dr, lo_ = rec[r["model"]]
            rc = f'<td class="clb-n cl-pl">{r["matches"]}</td><td class="clb-n cl-wdl">{w}–{dr}–{lo_}</td>'
        body.append(
            f'<tr><td class="mt-rank">{r["rank"]}</td><td><span class="mt-model">{model_logo(site, m)}<span class="clb-who">'
            f'<strong>{E(r["model"])}</strong><small>{E(sub)}</small></span></span></td>{rc}'
            f'<td class="orb-c"><div class="orb"><i class="orb-bar" style="width:{pc(r["elo"]):.2f}%"></i>'
            f'<i class="orb-ci" style="left:{pc(lo):.2f}%;width:{pc(hi) - pc(lo):.2f}%"></i>{orb_ck(site, r["model"], pc)}'
            f'<b class="orb-n" style="left:{pc(orb_ck_end(site, r["model"], hi)):.2f}%">{r["elo"]}</b></div></td>'
            f'<td class="clb-n cl-rr">{r["range"][0]}–{r["range"][1]}</td></tr>')
    rh = (f'<th class="clb-n cl-pl">{L("Played")}</th><th class="clb-n cl-wdl">{L("W–D–L")}</th>' if rec else "")
    head = (f'<tr><th>#</th><th>{L("AI agent")}</th>{rh}<th class="orb-c">{L("Strength")}<span class="orb-ax">{ticks}</span></th>'
            f'<th class="clb-n cl-rr">{L("Rank range")}</th></tr>')
    return (f'<section class="cl-board" id="ws-episodic"><div class="cl-top"><h3 class="cl-h3">{L("Episodic Learning · open board")}</h3></div>'
            + L("Every match starts from a fresh workspace. Strength is a rating fitted from the official Episodic matches that takes each opponent's strength into account "
                "(Bradley–Terry on the Elo scale, an average player at 1000); higher is stronger.", "p", "cl-sub")
            + f'<div class="mt-wrap clb-mt"><table class="mt clb-t cl-ep{"" if rec else " cl-ep--norec"}"><thead>{head}</thead>'
              f'<tbody>{"".join(body)}</tbody></table></div>'
            + L(f"Line on each bar: 95 % interval. Rank range: the places the matches cannot yet rule out. W–D–L counts official "
                f"matches; a shoot-out win is a win. {E(d.get('protocol', ''))}, updated {E(d.get('updated', ''))}.{orb_ck_note(site)}", "p", "cl-fine")
            + enters_fold(site, d) + '</section>')


PTS_MAX = 21   # the Continual points axis: three series of seven matches, a win 1 each


def plain(site: Site) -> str:
    v = str(_sw(site, "open_plain") or "").strip().lower()
    return "nobar" if v == "nobar" else ("bar" if v in ("1", "true", "on", "yes", "bar") else "")


# the open boards in the Strength view's component (paperfigs.strength: .mdb.sdb rows, of-bar SVG, of-ax ticks; Chi 12-03).
# Checkpoint Evaluation of the open board (Chi 12-04): data/open_ckpt_strength.json from the replay batch of the Episodic
# board's official matches (schema eo-open-checkpoint-strength/1, agreed with the replay agent): a tick + thin capped line
# under the official bar, as the Season 1 Strength view draws its replay fit; no number column (Chi 12-04), the value is in
# the row's accessible text. A board without any tick keeps the plain look and no Checkpoint Evaluation legend.
CK_FILE = ROOT / "data" / "open_ckpt_strength.json"
CK_FILE_C = ROOT / "data" / "open_ckpt_strength_continual.json"   # the Continual series' cross-play (Chi 12-04)


def ckpt(site: Site) -> dict | None:
    """The Checkpoint Evaluation file, or None. A provisional file (final false) shows only in preview builds
    (EO_PREVIEW_MAXQ set by the preview tool), so production never ships partial replay data."""
    if not CK_FILE.is_file() or str(_sw(site, "open_ckpt") or "on").strip().lower() in ("0", "off", "false", "no"):
        return None
    d = json.loads(CK_FILE.read_text(encoding="utf-8"))
    if not d.get("final") and not os.environ.get("EO_PREVIEW_MAXQ"):
        print("open boards: Checkpoint Evaluation file is provisional; left out of this build")
        return None
    d.setdefault("boards", {})
    if CK_FILE_C.is_file():   # the Continual board's file: its rows and its own final flag
        c = json.loads(CK_FILE_C.read_text(encoding="utf-8"))
        if c.get("final") or os.environ.get("EO_PREVIEW_MAXQ"):
            d["boards"]["continual"] = (c.get("boards") or {}).get("continual") or []
            d["continual_meta"] = c
    return d


def ck_rows(d: dict | None, board: str) -> dict | None:
    """name -> row with enough games (others: no tick); None when the feature is off or the board has no tick at all."""
    if d is None:
        return None
    mg = int(d.get("min_games") or 0)
    rows = {r["entrant"]: r for r in (d.get("boards") or {}).get(board) or [] if (r.get("games") or 0) >= mg}
    return rows or None


CK_TERM = "Checkpoint Evaluation"
SDB_KEY_CK = ('<span class="of-key"><i class="of-key-dot"></i>official <i class="of-key-ci"></i>95 % '
              f'<i class="of-key-tick"></i>{CK_TERM} <i class="of-key-rci"></i>95 %</span>')


CK_HOW = {"episodic": "the two programs saved at the end of each official match play each other again, six games on new seeds",
          "continual": "the two programs saved at the end of each official match play each other again, eight games on new seeds"}


def ck_line(d: dict, board: str = "episodic") -> str:
    """The board's line on Checkpoint Evaluation (two plain statements, the same form on both boards; Chi 12-04); the
    minimum-games note only when a model of the board lacks a tick."""
    rows = (d.get("boards") or {}).get(board) or []
    short = any((r.get("games") or 0) < int(d.get("min_games") or 0) for r in rows)
    return (f"{CK_TERM}: {CK_HOW[board]}, without the models. It is a separate estimate; the board rating comes from "
            "official matches only." + (f" A model with fewer than {d.get('min_games')} replay games has no tick." if short else ""))


def orb_ck(site: Site, name: str, pc, board: str = "episodic") -> str:
    """The Checkpoint Evaluation tick on the bar boards (the open board's other views: the Wheeled Soccer page and the
    Leaderboard's fold), on the bar's own scale."""
    c = (ck_rows(ckpt(site), board) or {}).get(name)
    return (f'<i class="orb-ck" style="left:{pc(c["elo"]):.2f}%" title="{CK_TERM} {round(c["elo"])}" aria-label="{CK_TERM} {round(c["elo"])}"></i>'
            if c else "")


def orb_ck_end(site: Site, name: str, hi: float, board: str = "episodic") -> float:
    """Where the bar's number goes: after the interval, or after the tick when the tick lies further right."""
    c = (ck_rows(ckpt(site), board) or {}).get(name)
    return max(hi, c["elo"] + 25) if c else hi


def orb_ck_note(site: Site, board: str = "episodic") -> str:
    d = ckpt(site)
    return (f' Accent tick, {E(ck_line(d, board))}' if ck_rows(d, board) else "")


def ck_flag(d: dict, board: str = "episodic") -> str:
    m = d.get("continual_meta") if board == "continual" else d
    if not m or m.get("final"):
        return ""
    d = m
    return (f'<span class="op-prov">{CK_TERM} provisional, {int(d.get("games_done") or 0)} of '
            f'{int(d.get("games_planned") or 0)} games</span>')
SDB_LO, SDB_HI, SDB_W, SDB_TICKS = 100.0, 1850.0, 260, [400, 700, 1000, 1300, 1600]
SDB_KEY = '<span class="of-key"><i class="of-key-dot"></i>rating <i class="of-key-ci"></i>95 % interval</span>'


def _num(v: float) -> str:
    """A rounded rating for the text column; a negative value gets a minus sign (DeepSeek's interval starts below 0)."""
    n = round(v)
    return f"−{-n}" if n < 0 else str(n)


def sdb_domain(*boards) -> tuple:
    """The open boards' common axis (12-15): the default 100-1850 with its five ticks, widened in steps of 250 until every
    95 % interval (official and Checkpoint Evaluation) fits, ticks then every 500. boards: (rows, ck) pairs."""
    vals = [v for rows, ck in boards for (_r, m, elo, lo, hi) in rows
            for v in (lo, hi, *((ck or {}).get(m["name"], {}).get(k) for k in ("lo", "hi"))) if v is not None]
    lo_d = min([SDB_LO] + [(v // 250) * 250 for v in vals])
    hi_d = max([SDB_HI] + [-(-v // 250) * 250 for v in vals])
    if (lo_d, hi_d) == (SDB_LO, SDB_HI):
        return SDB_LO, SDB_HI, SDB_TICKS
    return lo_d, hi_d, [t for t in range(int(-(-lo_d // 500) * 500), int(hi_d) + 1, 500) if lo_d < t < hi_d]


def sdb_board(site: Site, rows: list, label: str, mark: tuple = (), mark_label: str = "", ck: dict | None = None,
              dom: tuple | None = None) -> str:
    """rows: (rank, model dict, elo, lo, hi). Same markup and axis ticks as the Strength view (domain from 100 so the
    lowest open interval fits; dom = (lo, hi, ticks) from sdb_domain when an interval reaches past it)."""
    d_lo, d_hi, d_ticks = dom or (SDB_LO, SDB_HI, SDB_TICKS)
    sx = lambda v: max(0.0, min(SDB_W, (v - d_lo) / (d_hi - d_lo) * SDB_W))  # noqa: E731
    axis = "".join(f'<span style="left:{sx(t) / SDB_W * 100:.2f}%">{t}</span>' for t in d_ticks)
    out = []
    for i, (rank, m, elo, lo, hi) in enumerate(rows):
        grid = "".join(f'<line x1="{sx(t):.1f}" x2="{sx(t):.1f}" y1="0" y2="30" class="of-g{" of-g--ref" if t == 1000 else ""}"/>' for t in d_ticks)
        c = ck.get(m["name"]) if ck is not None else None
        if ck is None:
            marks = (f'<rect x="{sx(lo):.1f}" y="10" width="{sx(hi) - sx(lo):.1f}" height="10" rx="5" class="of-ci"/>'
                     f'<line x1="{sx(elo):.1f}" x2="{sx(elo):.1f}" y1="15" y2="15" class="of-dot"/>')
        else:   # as the Season 1 Strength view with both intervals: official bar + dot above, replay line (caps) + tick below
            marks = f'<rect x="{sx(lo):.1f}" y="5" width="{sx(hi) - sx(lo):.1f}" height="9" rx="4.5" class="of-ci"/>'
            if c:
                a, b2 = sx(c["lo"]), sx(c["hi"])
                marks += (f'<line x1="{a:.1f}" x2="{b2:.1f}" y1="23" y2="23" class="of-rci"/>'
                          f'<line x1="{a:.1f}" x2="{a:.1f}" y1="20" y2="26" class="of-rci"/><line x1="{b2:.1f}" x2="{b2:.1f}" y1="20" y2="26" class="of-rci"/>'
                          f'<line x1="{sx(c["elo"]):.1f}" x2="{sx(c["elo"]):.1f}" y1="17.5" y2="28.5" class="of-rep"/>')
            marks += f'<line x1="{sx(elo):.1f}" x2="{sx(elo):.1f}" y1="9.5" y2="9.5" class="of-dot"/>'
        bar = (f'<svg class="of-bar sdb-bar{" sdb-bar--both" if ck is not None else ""}" viewBox="0 0 {SDB_W} 30" '
               f'preserveAspectRatio="none" aria-hidden="true">{grid}{marks}</svg>')
        ci = f'{_num(lo)}–{_num(hi)}'
        lab = f"official 95 % interval {ci}" + ((f"; {CK_TERM} {_num(c['elo'])}, 95 % interval {_num(c['lo'])}–{_num(c['hi'])}"
                                                   if c else f"; {CK_TERM}: too few games") if ck is not None else "")
        out.append(f'<div class="mdb-row sdb-row{" is-1" if i == 0 else ""}" role="row">'
                   f'<span class="mdb-rank" role="cell">{rank}</span><span class="mdb-who" role="rowheader">{model_logo(site, m) or (CHAMP_SVG if m["name"] == "Sumatra" else "")}<strong>{E(m["name"])}</strong>{f' <a class="sdb-tag" href="{E(m["url"])}" target="_blank" rel="noopener">{E(m["tag"])} <span aria-hidden="true">↗</span></a>' if m.get("tag") and m.get("url") else ""}</span>'
                   f'<span class="sdb-chart" role="cell" aria-label="{lab}">{bar}</span>'
                   f'<span class="mdb-n sdb-elo" role="cell">{round(elo)}</span><span class="sdb-ci" role="cell">{ci}</span></div>')
        if mark and i + 1 < len(rows) and m["name"] in mark and rows[i + 1][1]["name"] not in mark:
            # a cut under the last of them, drawn by the row itself (an extra element would shift the row stripes)
            out[-1] = out[-1].replace('class="mdb-row sdb-row', 'class="mdb-row sdb-row sdb-row--cut', 1).replace(
                '</div>', f'<span class="sdb-cutl" aria-hidden="true">{E(mark_label)} ↑</span></div>', 1)[::1]
    head = (f'<div class="mdb-row mdb-head sdb-row sdb-head" role="row"><span role="columnheader"><span class="sr">Rank</span></span>'
            f'<span role="columnheader"><span class="sr">AI agent</span></span><span class="sdb-chart" aria-hidden="true"><span class="of-ax">{axis}</span></span>'
            f'<span class="sdb-h sdb-h--n" role="columnheader">Elo</span><span class="sdb-h sdb-h--n" role="columnheader">95 %</span></div>')
    return f'<div class="mdb sdb op-sdb" role="table" aria-label="{E(label)}: strength">{head}{"".join(out)}</div>'


# Open Ranking Protocol v1.5 (release/v1.0.1): 5.1 eligibility (confirmed on the Episodic board, Episodic rank within the
# top 4, ladder level at or above the L1 rung), 5.5 founding (the Episodic top 3 play a triangle of seven-match series;
# a later model joins from the top 4 with one series against each of its 2 nearest Continual models, 5.2), 5.3 K = 7;
# the champion-software series count for the rating (5.1 rule 5 of the 12-15 protocol change; before it 5.8, 5.10 kept them apart).
CONT_LINE = ("The top three of the Episodic board play a seven-match series against each other; a later model joins once "
             "it reaches the Episodic top four.")
CONT_NEXT = "The top of this board goes on to Continual Learning"


def cont_on(site: Site) -> bool:
    return os.environ.get("EO_OPEN_CONT", str(_sw(site, "open_continual") or "")).strip().lower() in ("1", "true", "on", "yes")


def e4_details(site: Site) -> str:
    """With the second-round E4 (side previews): "How the ranking works" opens with the comparison chart, the protocol's
    parameters and the two explanations that left the tab's top."""
    import entryfig2  # noqa: PLC0415
    if entryfig2.choice(site) not in ("e4", "e4a"):
        return ""
    import entryfig4  # noqa: PLC0415
    import medals  # noqa: PLC0415
    return entryfig4.details(medals.OPEN_LINE, medals.OPEN_RELATION, site)


def open_panel_plain(site: Site, d: dict, bar: bool) -> str:
    """The plain Open ranking tab (Chi 12-03, preview): like a public arena leaderboard."""
    import openrank  # noqa: PLC0415
    by = openrank._models(site, d)
    rec = records(d) or {}
    cl = load()
    champ = str(_sw(site, "cl_board_champion") or "").strip().lower() in ("1", "true", "on", "yes")   # Chi 12-14 (preview)
    crate = (cl.get("rating_b") if champ else None) or cl.get("rating") or {}
    n_ep = sum(r["matches"] for r in d["rows"]) // 2
    n_cl = sum(r["matches"] for r in crate.get("rows", [])) // 2   # the rated series
    counters = "".join(f'<div><b>{E(v)}</b><span>{E(k)}</span></div>' for k, v in (
        ("Sport", "Wheeled Soccer"), ("Models on the board", str(len(d["rows"]))),
        ("Official matches counted", f"{n_ep} Episodic · {n_cl} Continual"), ("Last updated", d.get("updated", ""))))
    top = max(ci95(r)[1] for r in d["rows"])
    scale = (int(top / 250) + 1) * 250   # the fold's boards keep their own axis
    ep = [(r["rank"], by.get(r["model"], {"name": r["model"]}), r["elo"], *ci95(r)) for r in d["rows"]]
    cr = [(k + 1, by.get(r["entrant"], {"name": r["entrant"]}), r["elo"], r["lo"], r["hi"])
          for k, r in enumerate(crate.get("rows", []))]
    cont = cont_on(site)   # Chi 12-03 (side preview first): the Continual board's entry rule, stated where it applies
    cnames = tuple(x[1]["name"] for x in cr) if cont else ()
    ckd = ckpt(site)   # Checkpoint Evaluation of the open board (Chi 12-04): ticks only, on boards that have them
    ck_e, ck_c = ck_rows(ckd, "episodic"), ck_rows(ckd, "continual")
    dom = sdb_domain((ep, ck_e), (cr, ck_c))   # one axis for both boards (12-15: GPT-6.3 Astra's interval reaches 2164)
    ep_t = sdb_board(site, ep, "Episodic Learning open board", ck=ck_e, dom=dom)
    cl_t = sdb_board(site, cr, "Continual Learning open series", ck=ck_c, dom=dom)
    key_e, key_c = (SDB_KEY_CK if ck_e else SDB_KEY), (SDB_KEY_CK if ck_c else SDB_KEY)
    flag_e, flag_c = (ck_flag(ckd, "episodic") if ck_e else ""), (ck_flag(ckd, "continual") if ck_c else "")
    ck_ep = f" {E(ck_line(ckd, 'episodic'))}" if ck_e else ""
    ck_cl = f" {E(ck_line(ckd, 'continual'))}" if ck_c else ""
    about = "".join(f'<p class="of-k sdb-k sdb-about"><strong>{E(m["name"])}</strong>: {E(m["about"])} <a href="{E(m["url"])}" target="_blank" rel="noopener">{E(m["url"].split("//")[-1].strip("/"))} ↗</a></p>'
                    for m in d.get("new_models") or [] if m.get("about") and any(r["model"] == m["name"] for r in d["rows"]))
    import entryfig2  # noqa: PLC0415  (the term for the program pool, site.json entry_term)
    def lib(h):   # the page says "program library" when entry_term is "library" (Chi 12-03)
        if entryfig2.term(site) != "library":
            return h
        h = re.sub(r"\bthe ladder\b", "the program library", h)
        return re.sub(r"\b(?<!program )ladder\b(?! v\d)", "program library", h)
    import entryfig4  # noqa: PLC0415
    # Chi 12-03: the protocol's details sit in their own fold under the protocol block; this fold keeps the boards only
    proto = e4_details(site)
    proto_fold = (f'<details class="lbx-how op-fold op-proto" id="protocol-details"><summary>{L("Details")}</summary>'
                  f'<div class="op-more-in">{proto}</div></details>') if proto else ""
    more = (f'<details class="lbx-how op-fold" id="ranking-how"><summary>{L("How these boards are made" if proto else "How the ranking works")}</summary>'
            f'<div class="op-more-in">{lib(episodic(site, d))}{board2_rated(site, cl, scale, champ)}</div></details>')
    return (f'<div class="clx op" id="ws-boards">'
            f'<div class="op-entry" id="how-a-model-enters">{entry_diagram(site)}</div>'
            + (f'<p class="op-next"><a href="#ws-cont">{E(entryfig4.CONT_NOTE)} <span aria-hidden="true">↓</span></a></p>'
               if entryfig2.choice(site) in ("e4", "e4a") else "")
            + proto_fold
            + f'<section class="cl-board op-first"><h3 class="cl-h3">Episodic Learning · open board</h3>'
            f'<p class="op-meta">Wheeled Soccer · {len(d["rows"])} entrants · {n_ep} official matches · updated {E(d.get("updated", ""))}{flag_e}</p>{ep_t}'
            f'<p class="of-k sdb-k">{key_e}Bradley–Terry strength on an Elo scale, fitted on the official matches; higher is stronger.{ck_ep}</p>{about}</section>'
            f'<section class="cl-board" id="ws-cont"><h3 class="cl-h3">Continual Learning · open series</h3>'
            f'<p class="op-meta">Wheeled Soccer · {len(crate.get("rows", []))} {"entrants" if champ else "models"} · {n_cl} official matches · updated {E(cl.get("updated", ""))}{flag_c}</p>'
            f'{cl_t}'
            f'<p class="of-k sdb-k">{key_c}Bradley–Terry strength fitted on the seven-match series'
            + (", the series against Sumatra included, on the " if champ else " between the agents, on the ")
            + f'Episodic board\'s scale.{ck_cl}</p></section>'
            f'{more}</div>')


def open_panel(site: Site, d: dict) -> str:
    """The whole Open ranking tab of Wheeled Soccer when the switch is on: Episodic Learning (the open board) and
    Continual Learning (the series table, CSI, fold; or, with cl_board_rating, the rating in the Episodic board's form)."""
    if plain(site):
        return open_panel_plain(site, d, plain(site) == "bar")
    if rated(site):
        top = max(ci95(r)[1] for r in d["rows"])
        cont = board2_rated(site, load(), (int(top / 250) + 1) * 250, rated(site) == "champion")   # the Episodic board's axis
    else:
        cont = board2(site, load())
    return f'<div class="clx" id="ws-boards">{episodic(site, d)}{cont}</div>'


# ---------------------------------------------------------------- how a new model enters: the library diagram
# Facts (dev/v1.0.1 8ee246e, docs/OPEN_RANKING_PROTOCOL.md v1.4; unchanged in v1.5, which only sets K = 7): the library = the ladder (program pool): frozen
# programs of the board models, 3 each, plus L1, L2, L3 and the practice player (l.40, 59-61; first edition: 25, l.212);
# seeding = 2 live matches against its programs (l.33, 98-99); official opponents = live board models chosen by expected
# information, a neighbour first (l.44, 128-148); confirmed at most after 12 valid matches (l.166-177); after
# confirmation the entrant's programs join the ladder (l.37, 42; tools/openrank/pool.py:28-33). Counts: site data
# (data/openrank_soccer_ssl.json: 4 + 5 + 5 official matches, one shared, 2 seeding each).
STEPS = [("New model", ""),
         ("Practice", "public seeds"),
         ("Submit", "one pinned entry"),
         ("Seeding", "2 v the library"),
         ("Official matches", "v board models · ≤ 12"),
         ("On the board", "rating confirmed")]


def _t(x, y, en: str, cls: str, anchor: str = "middle") -> str:
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x:.0f}" y="{y:.0f}"{a} class="{cls}">{E(en)}</text>'


def _layers() -> list:
    return [("Season 1: 7 models, 25 programs", "lib-l1"),
            ("+ GPT-6.2 Astra, Gemini 4 Neon, Gemini 4 Carbon", "lib-l2"),
            ("+ the next model", "lib-l3")]


COUNT = "Three entrants: 19 matches in all (13 official + 6 seeding) · playing every earlier model: 24 · round robin of all ten: 45"


def _marker(mid: str) -> str:
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M1.5 1 L8.6 5 L1.5 9" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round"/></marker></defs>')


def _wide() -> str:
    W, H, bw, st, y0, bh = 1000, 350, 140, 169.6, 14, 70
    out = [_marker("lb-ar")]
    for k, (en, sen) in enumerate(STEPS):
        x = 6 + k * st
        cls = "lib-b lib-b--on" if k == 5 else ("lib-b lib-b--soft" if k == 1 else "lib-b")
        out.append(f'<rect x="{x:.0f}" y="{y0}" width="{bw}" height="{bh}" rx="12" class="{cls}"/>'
                   + _t(x + bw / 2, y0 + (32 if sen else 41), en, "lib-t") + (_t(x + bw / 2, y0 + 53, sen, "lib-s") if sen else ""))
        if k < 5:
            out.append(f'<line x1="{x + bw + 3:.0f}" y1="{y0 + bh / 2}" x2="{x + st - 5:.0f}" y2="{y0 + bh / 2}" class="lib-a" marker-end="url(#lb-ar)"/>')
    # library: a growing stack
    lx, ly, lw, step = 300, 160, 360, 100
    out.append(_t(lx - 16, ly + 20, "Library", "lib-h", "end"))
    for i, (en, cls) in enumerate(_layers()):
        w = lw + i * step
        out.append(f'<rect x="{lx}" y="{ly + i * 44}" width="{w}" height="36" rx="9" class="lib-l {cls}"/>'
                   + _t(lx + 16, ly + i * 44 + 23, en, "lib-lt", "start"))
    sx = 6 + 3 * st + bw / 2   # Seeding
    ox = 6 + 5 * st + bw / 2   # On the board
    out.append(f'<path d="M{sx:.0f} {ly - 2} V{y0 + bh + 4}" class="lib-a lib-a--d" marker-end="url(#lb-ar)"/>'
               + _t(sx + 10, ly - 30, "plays the library", "lib-s", "start")
               + f'<path d="M{ox:.0f} {y0 + bh + 4} V{ly + 2 * 44 + 18} H{lx + lw + 2 * step + 3}" class="lib-a" marker-end="url(#lb-ar)"/>'
               + _t(ox - 10, ly - 30, "its programs join", "lib-s", "end"))
    out.append(_t(W / 2, H - 8, COUNT, "lib-c"))
    return (f'<svg class="lib-wide" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="How a new model enters: practice, submit, two '
            f'seeding matches against the library, official matches until confirmed, on the board; its programs then join the '
            f'library">{"".join(out)}</svg>')


def _tall() -> str:
    W, bw, bh, gap = 360, 300, 56, 26
    x = (W - bw) / 2
    out = [_marker("lb-ar2")]
    y = 4
    centres = []
    for k, (en, sen) in enumerate(STEPS):
        cls = "lib-b lib-b--on" if k == 5 else ("lib-b lib-b--soft" if k == 1 else "lib-b")
        out.append(f'<rect x="{x:.0f}" y="{y}" width="{bw}" height="{bh}" rx="12" class="{cls}"/>'
                   + _t(W / 2, y + (24 if sen else 34), en, "lib-t") + (_t(W / 2, y + 44, sen, "lib-s") if sen else ""))
        centres.append(y)
        if k < 5:
            out.append(f'<line x1="{W / 2:.0f}" y1="{y + bh + 3}" x2="{W / 2:.0f}" y2="{y + bh + gap - 4}" class="lib-a" marker-end="url(#lb-ar2)"/>')
        y += bh + gap
    ly = y + 26
    out.append(_t(x, ly - 8, "Library", "lib-h", "start"))
    for i, (en, cls) in enumerate(_layers()):
        w = 262 + i * 19
        out.append(f'<rect x="{x:.0f}" y="{ly + i * 52}" width="{w}" height="44" rx="9" class="lib-l {cls}"/>')
        words = en.split(", ") if i == 1 else [en]
        if i == 1:
            out.append(_t(x + 12, ly + i * 52 + 19, "+ GPT-6.2 Astra, Gemini 4 Neon,", "lib-lt", "start")
                       + _t(x + 12, ly + i * 52 + 36, "Gemini 4 Carbon", "lib-lt", "start"))
        else:
            out.append(_t(x + 12, ly + i * 52 + 27, words[0], "lib-lt", "start"))
    # side arrows: seeding <-> library (left), on the board -> library (right)
    sy, oy = centres[3] + bh / 2, centres[5] + bh / 2
    out.append(f'<path d="M{x - 4:.0f} {ly + 22} H10 V{sy:.0f} H{x - 2:.0f}" class="lib-a lib-a--d" marker-end="url(#lb-ar2)"/>'
               f'<path d="M{x + bw + 2:.0f} {oy:.0f} H{W - 8} V{ly + 2 * 52 + 22} H{x + 262 + 2 * 19 + 3:.0f}" class="lib-a" marker-end="url(#lb-ar2)"/>')
    my = (sy + ly + 22) / 2
    out.append(f'<text x="22" y="{my:.0f}" transform="rotate(-90 22 {my:.0f})" text-anchor="middle" class="lib-s">plays the library</text>')
    my2 = (oy + ly + 2 * 52 + 22) / 2
    out.append(f'<text x="{W - 16}" y="{my2:.0f}" transform="rotate(90 {W - 16} {my2:.0f})" text-anchor="middle" class="lib-s">its programs join</text>')
    cy = ly + 3 * 52 + 22
    out.append(_t(W / 2, cy, "Three entrants: 19 matches in all", "lib-c")
               + _t(W / 2, cy + 20, "(13 official + 6 seeding)", "lib-s")
               + _t(W / 2, cy + 40, "every earlier model: 24 · round robin of ten: 45", "lib-c"))
    H = cy + 50
    return (f'<svg class="lib-tall" width="{W}" height="{H:.0f}" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="How a new model enters, step by step, and '
            f'the library it is measured against">{"".join(out)}</svg>')


def library_fig(site: Site | None = None) -> str:
    """How a new model enters: the loop of the 11-21 meeting figure (src/entryfig.py); the companion chart of live
    matches behind site.json entry_cost_chart (env EO_ENTRY_COST), Chi's call."""
    import entryfig  # noqa: PLC0415
    import entryfig2  # noqa: PLC0415  (the 12-03 redraws E1 / E2, site.json entry_fig)
    fig = entryfig2.entry_fig(site) if entryfig2.choice(site) else entryfig.entry_loop()
    return fig + entry_cost(site)


def entry_cost(site: Site | None = None) -> str:
    import entryfig  # noqa: PLC0415
    cost = site is not None and str(_sw(site, "entry_cost_chart") or "").strip().lower() in ("1", "true", "on", "yes")
    return entryfig.entry_cost() if cost else ""


def entry_diagram(site: Site | None = None) -> str:
    """The entry diagram alone (Chi 12-03: visible on the Open ranking tab, outside every fold)."""
    import entryfig  # noqa: PLC0415
    import entryfig2  # noqa: PLC0415
    return entryfig2.entry_fig(site) if entryfig2.choice(site) else entryfig.entry_loop()


def enters_fold(site: Site, d: dict) -> str:
    """The open ranking's 'How a new model enters' fold, headed by the library diagram."""
    import re as _re  # noqa: PLC0415
    import openrank  # noqa: PLC0415
    inner = _re.sub(r'^<details class="or-how"><summary>.*?</summary>', "", openrank.entries(site, d), flags=_re.S)
    return ('<details class="or-how cl-enters"><summary>' + L(f"How a new model enters, and the {openrank.n_entries(d)} entries")
            + '</summary>' + (entry_cost(site) if plain(site) else library_fig(site)) + inner)
