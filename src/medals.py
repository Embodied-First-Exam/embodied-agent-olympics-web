"""Medal data from data/results.json (written by /data/guichi/eao-hq/tools/web/medals_sync.py from the official run):
the provisional line, shared ranks, per-sport podium cells and the dagger notes. Before results exist every helper
falls back to the placeholder look (dashes, "fills in at release")."""
from __future__ import annotations

from layout import ROOT, E, Site, model_name


def paper(site: Site) -> dict:
    """data/paper_edition.json: the paper edition's labels and the Episodic boards the paper counts beyond the synced
    results (complete HSL Team board, drone final, seven-car race)."""
    if "_paper" not in site.cfg:
        import json  # noqa: PLC0415
        f = ROOT / "data" / "paper_edition.json"
        site.cfg["_paper"] = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    return site.cfg["_paper"]


def paper_board(site: Site, sid: str) -> dict | None:
    return (paper(site).get("episodic_boards") or {}).get(sid)


def paper_tag(site: Site, key: str) -> str:
    """One line naming the edition, model count and sport versions above a paper leaderboard."""
    line = paper(site).get("episodic_line" if key == "episodic" else "continual_line")
    return f'<p class="lb-ed">{E(line)}</p>' if line else ""


def _pct(r: dict) -> int:
    """Whole-number win % from the counts, as the head-to-head matrix rounds it (68.5 % -> 69 % on both)."""
    return round(100 * r["won"] / r["played"]) if r.get("played") else round(r["pct"])


def status_line(site: Site, default: str) -> str:
    return (site.results.get("status") or {}).get("line") or default


def rank_of(site: Site, name: str, fallback: int):
    """The model's rank in the medal table (equal records share a rank)."""
    for r in site.results.get("medal_table", []):
        if r.get("model") == name and r.get("rank") is not None:
            return r["rank"]
    return fallback


def _row(site: Site, sid: str) -> dict:
    return next((r for r in site.results.get("by_sport", []) if r.get("sport") == sid), {})


def dagger(site: Site, sid: str) -> str:
    if sid in exhibition_ids(site):
        return f' <span class="tag tag--exh">{E(exhibition_label(site))}</span>'
    return '<sup class="mt-dag" title="May still change">†</sup>' if _row(site, sid).get("flag") else ""


def podium_cells(site: Site, sid: str) -> str:
    """Gold, silver, bronze cells of one sport: names for a decided sport, "In progress" otherwise."""
    r = _row(site, sid)
    if r.get("status") in ("in_progress", "excluded"):
        return f'<td colspan="3" class="bs-wait">{"In progress" if r["status"] == "in_progress" else "Under review"}</td>'
    return "".join(f'<td>{E(model_name(r[k])) if r.get(k) else "—"}</td>' for k in ("gold", "silver", "bronze"))


def flag_foot(site: Site, full: bool = False) -> str:
    """The dagger note: one short line (home, medal table) or one line per flagged sport."""
    flagged = [r for r in site.results.get("by_sport", []) if r.get("status") == "final" and r.get("flag")]
    if not flagged:
        return ""
    names = [site.sport_by_id[r["sport"]]["name"] if r["sport"] in site.sport_by_id else r["sport"] for r in flagged]
    if full:
        items = "".join(f"<li><b>{E(n)}</b> {E(r['flag'])}</li>" for n, r in zip(names, flagged))
        return f'<div class="mt-flags"><p>† Counted, but could still change:</p><ul>{items}</ul></div>'
    lb = site.url("leaderboard/")
    return (f'<p class="mt-flags">† Counted, but could still change: {E(", ".join(names))}. '
            f'<a href="{lb}#{CONTINUAL_BOARDS_ID}">Every sport&rsquo;s board →</a></p>')


ARENA_SHORT = ("Duel and team boards: round robin, win 3, draw 1; ties by score difference, then head to head; rating (Bradley-Terry) for reference. Solo boards: the first series match, higher score first, a no-show counts 0.")


def arena_panel(site: Site, fallback_boards: str) -> str:
    """The Episodic Learning tab (Open Arena boards, code id arena): one official table per board (results.json open_arena, from medals_sync.py), or the
    placeholder grid before results exist."""
    oa = site.results.get("open_arena")
    if not isinstance(oa, dict) or not oa:
        return ('<p class="rp-note">Episodic Learning: a fresh workspace every match. An always-open leaderboard, separate from '
                'the medal table; new agents can enter at any time. Top three per sport. Drone racing, full-size '
                f'racing and Humanoid Soccer · Team run only in the Olympics Championship.</p><div class="oagrid">{fallback_boards}</div>')
    import boards  # noqa: PLC0415
    exh = lambda sid: (f'<span class="bc-tag" title="{E(exhibition_label(site))}">Exhibition</span>'  # noqa: E731
                       if sid in exhibition_ids(site) else "")
    import openrank  # noqa: PLC0415
    cards = []
    for s in site.sports:
        ob = openrank.load(s["id"])
        if ob.get("rows"):  # an extended board (Open Ranking Protocol): its current entries, new models marked
            rows = [(r["rank"], r["model"], r["elo"], f'{r["elo"]} · new' if r.get("new") else None) for r in ob["rows"]]
            foot = f'<p class="bc-foot">Extended board · {len(rows)} entrants · Elo. Medals: the original seven-model round robin.</p>'
            cards.append(boards.sport_card(site, s, rows, "Elo", site.sport_url(s) + "#records", '<span class="bc-tag">Extended</span>', foot=foot))
            continue
        pb = paper_board(site, s["id"])
        if pb:
            if pb["kind"] == "points":
                rows = [(r["rank"], r["model"], r["points"], None) for r in pb["rows"]]
                cards.append(boards.sport_card(site, s, rows, "pts", site.sport_url(s) + "#records", exh(s["id"])))
            else:
                rows = [(r["rank"], r["model"], None, r.get("value") or "") for r in pb["rows"]]
                cards.append(boards.sport_card(site, s, rows, "", site.sport_url(s) + "#records", exh(s["id"])))
            continue
        b = oa.get(s["id"])
        if not b:
            continue
        rows = [(r["rank"], r["model"], r["points"], None) for r in b["rows"]]
        # an entrant that did not enter this board (Claude Fable 5.2 on Humanoid Soccer · Team): listed last, no value
        rows += [("–", n, None, "did not enter") for n in b.get("did_not_enter") or []]
        tag = exh(s["id"]) + ("" if b.get("complete") else '<span class="bc-tag">In progress</span>')
        cards.append(boards.sport_card(site, s, rows, "pts", site.sport_url(s) + "#records", tag))
    units = {"sprint": "m/s", "hurdles": "m/s", "javelin": "m", "stuntcar": "pts"}
    for sid, srows in solo_round1(site).items():
        s = site.sport_by_id[sid]
        rows = [(r["rank"], r["model"], None if r["no_show"] else r["value"], "no-show" if r["no_show"] else None) for r in srows]
        cards.append(boards.sport_card(site, s, rows, units.get(sid, ""), site.sport_url(s) + "#records", exh(sid)))
    return f'<div class="bcgrid">{"".join(cards)}</div>'


# ---------------------------------------------------------------- win rate (results.json win_rate, from medals_sync.py)


def win_rate_block(site: Site) -> str:
    """Win % per model over the Olympics Championship's head-to-head matches (duel + team duel); one value per model."""
    from layout import model_logo  # noqa: PLC0415
    w = site.results.get("win_rate")
    if not w:
        return '<p class="rp-note">Win rates at release.</p>'
    by = {m["name"]: m for m in site.continual_models}
    rows = [r for r in (w["scopes"].get("championship") or []) if r["model"] in by]
    body = "".join(
        f'<tr><td class="mt-rank">{i + 1}</td><td><span class="mt-model"><i class="flag" style="--c:{E(by[r["model"]]["colour"])}"></i>'
        f'{model_logo(site, by[r["model"]])}<span class="mt-who"><strong>{E(model_name(r["model"]))}</strong>'
        f'<small>{E(by[r["model"]].get("harness", ""))} · {E(by[r["model"]].get("effort", ""))} effort</small></span></span></td>'
        f'<td class="wr-pc"><span class="wr-cell"><span class="wr-bar"><i style="--c:{E(by[r["model"]]["colour"])};width:{r["pct"] or 0}%"></i></span>'
        f'<b>{"–" if r["pct"] is None else str(_pct(r)) + "%"}</b></span></td></tr>'
        for i, r in enumerate(rows))
    table = (f'<table class="mt mt--home wr"><thead><tr><th>#</th><th>AI agent</th><th>Win %</th></tr></thead><tbody>{body}</tbody></table>')
    lv, ff = (w.get("level_decided") or {}).get("championship", 0), [f for f in w.get("forfeits") or [] if f.get("scope") == "championship"]
    names = {s["id"]: s["name"] for s in site.sports}
    run = ", ".join(names.get(x, x) for x in w.get("running") or [])
    not_counted = ", ".join(names.get(x, x) for x in w.get("not_counted") or [])
    ex = "; ".join(f'{f["fixture"]} ({names.get(f["sport"], f["sport"])}, {f["absent"]} {"did not start" if f.get("kind") == "no-show" else "stopped mid-match"})' for f in ff)
    det = (f'<details class="wr-ex"><summary>How it is counted</summary><p>Olympics Championship matches of the {len(w.get("sports") or [])} duel and '
           f'team sports (round robin and knockout), official result; win % = wins / matches played. {lv} matches ended level and were decided '
           f'by coin toss, lot, shoot-out or the sport\'s tie-break: they count as the official winner\'s win. Left out for both sides ({len(ff)}): '
           f'{E(ex)}. Not included: {E(not_counted)}.' + (f' Provisional while it runs: {E(run)}.' if run else "") + '</p></details>')
    return (f'{table}<p class="rp-note wr-note">Championship head-to-head matches; solo and race sports not included; no-shows excluded.</p>{det}')


def view_switch(views: list) -> str:
    """A row of view buttons over one mode's boards (Leaderboard page, Chi 11-26: Medals | Strength | Win rate |
    Head-to-head); views = [(key, label, html)], the first one shown. A view without data says so in its panel."""
    btns = "".join(f'<button type="button" class="mw-b{" is-on" if i == 0 else ""}" data-mw-v="{k}" aria-pressed="{str(i == 0).lower()}">{E(l)}</button>'
                   for i, (k, l, _) in enumerate(views))
    none = '<p class="rp-note">No data for this view yet.</p>'
    panels = "".join(f'<div data-mw-p="{k}"{"" if i == 0 else " hidden"}>{h or none}</div>' for i, (k, _, h) in enumerate(views))
    return f'<div class="mw lbv" data-mw><div class="mw-sw" role="group" aria-label="View">{btns}</div><div class="mw-ps">{panels}</div></div>'


def medal_switch(site: Site, medal_html: str, win_html: str | None = None, strength_html: str = "") -> str:
    """Medals | Win rate toggle around a medal table (home medal sections, leaderboard tabs); the win-rate panel defaults
    to the Championship's."""
    return (f'<div class="mw" data-mw><div class="mw-sw" role="group" aria-label="View">'
            '<button type="button" class="mw-b is-on" data-mw-v="medals" aria-pressed="true">Medals</button>'
            '<button type="button" class="mw-b" data-mw-v="win" aria-pressed="false">Win rate</button>'
            + ('<button type="button" class="mw-b" data-mw-v="strength" aria-pressed="false">Strength</button>' if strength_html else "") + '</div>'
            f'<div data-mw-p="medals">{medal_html}</div><div data-mw-p="win" hidden>{win_rate_block(site) if win_html is None else win_html}</div>'
            + (f'<div data-mw-p="strength" hidden>{strength_html}</div>' if strength_html else "") + '</div>')


# ---------------------------------------------------------------- learning modes (display names; code ids stay championship / arena)

EPISODIC, CONTINUOUS = "Episodic Learning", "Continual Learning"
EPISODIC_DEF = "A fresh workspace every match: the agent keeps nothing between matches."
CONTINUOUS_DEF = ("One workspace kept across the season: programs, weights, notes and match videos carry into every next "
                  "match of the Olympics Championship.")
# the one line under each leaderboard heading (home and Leaderboard page): board · what the agent keeps
EPISODIC_LINE = "Every match starts from a fresh workspace. It measures the system an agent can build for one match."
CONTINUOUS_LINE = "An agent keeps its workspace across matches and improves its system from match to match."
# the Open ranking card (Chi 12-03): one point, the same two formats open to any model at any time; how a model enters
# stays in the tab's own line (OPEN_LINE) above the entry diagram
OPEN_CARD = "The same two formats, open to any model at any time."
OPEN_FOOT = "Wheeled Soccer opens first; more sports and models will follow."
OPEN_LINE = ("A new model plays k seeding matches (currently 2) against programs from the program library, then official matches "
             "against the models nearest its level, until its rating is confirmed.")
OPEN_RELATION = ("Format and rules are those of Episodic Learning and Continual Learning above. What is new is how a model "
                 "joins: it plays the models that tell the most about its level, so a few matches place it on the board. "
                 "The open Episodic board continues Wheeled Soccer's Season 1 board: its 21 matches count, and each new "
                 "model adds its own. The open Continual board is a new set of seven-match series among the board's top three "
                 "and the champion software.")
LB_INTRO = ("The leaderboards rank the systems that coding agents build to control robots, by the results of official "
            "matches. There are three boards.")
LB_CARDS = [("arena", "Episodic Learning", EPISODIC_LINE, "Season 1 · 7 agents · 18 sports · medals in 16"),
            ("medals", "Continual Learning", CONTINUOUS_LINE, "Season 1 · 6 agents · 18 sports · medals in 16"),
            ("open-soccer_ssl", "Open ranking", OPEN_CARD, OPEN_FOOT)]


def lb_top(site) -> str:
    """site.json lb_top (EO_LB_TOP): "" = intro cards + large tabs (as reviewed), "t1" = the cards are the tabs,
    "t2" = one line of normal-size tabs under the intro, the selected tab's description as its subtitle (Chi 12-03)."""
    import os  # noqa: PLC0415
    v = os.environ.get("EO_LB_TOP", str(site.cfg.get("lb_top") or "")).strip().lower()
    return v if v in ("t1", "t2") else ""


def lb_intro(variant: str = "") -> str:
    """The Leaderboard page's opening: one sentence, then the three boards as cards (each switches to its tab); with
    variant "t1" the cards are the tab buttons themselves; with "t2" no cards."""
    from layout import E  # noqa: PLC0415
    if variant == "t2":
        return f'<div class="lbi"><p class="lbi-p">{E(LB_INTRO)}</p></div>'
    if variant == "t1":
        cards = "".join(f'<button type="button" role="tab" class="tab lbi-c lbi-t{" is-on" if k == 0 else ""}" data-tab="{t}" '
                        f'aria-selected="{"true" if k == 0 else "false"}"><strong>{E(n)}</strong><span>{E(d)}</span><small>{E(f)}</small></button>'
                        for k, (t, n, d, f) in enumerate(LB_CARDS))
        return f'<div class="lbi"><p class="lbi-p">{E(LB_INTRO)}</p><div class="lbi-cs" role="tablist" aria-label="Boards">{cards}</div></div>'
    cards = "".join(f'<a class="lbi-c" href="#{t}"><strong>{E(n)}</strong><span>{E(d)}</span><small>{E(f)}</small></a>'
                    for t, n, d, f in LB_CARDS)
    return f'<div class="lbi"><p class="lbi-p">{E(LB_INTRO)}</p><div class="lbi-cs">{cards}</div></div>'


def mode_text(s: str) -> str:
    """Data texts written before the rename (sport-page notes) -> the current mode name."""
    return s.replace("Open Arena", EPISODIC) if isinstance(s, str) else s


def mode_win_table(site: Site, scope: str = "arena", played: bool = False) -> str:
    """Win % per model over one mode's head-to-head matches (results.json win_rate; scope arena = Episodic Learning, the
    Open Arena boards; championship = Continual Learning, the Olympics Championship): # · AI agent · W–L · Win %."""
    from layout import model_logo  # noqa: PLC0415
    w = site.results.get("win_rate")
    if not w:
        return '<p class="rp-note">Results at release.</p>'
    by = {m["name"]: m for m in (site.models if scope == "arena" else site.continual_models)}
    rows = [r for r in (w["scopes"].get(scope) or []) if r["model"] in by]
    body = "".join(
        f'<tr><td class="mt-rank">{i + 1}</td><td><span class="mt-model"><i class="flag" style="--c:{E(by[r["model"]]["colour"])}"></i>'
        f'{model_logo(site, by[r["model"]])}<span class="mt-who"><strong>{E(model_name(r["model"]))}</strong>'
        f'<small>{E(by[r["model"]].get("harness", ""))} · {E(by[r["model"]].get("effort", ""))} effort</small></span></span></td>'
        f'<td class="mt-n eb-wl">{r["won"]}–{r["lost"]}' + (f'–{r["drawn"]}' if r.get("drawn") else "") + '</td>'
        + (f'<td class="mt-n eb-pl">{r["played"]}</td>' if played else "")
        + f'<td class="wr-pc"><span class="wr-cell"><span class="wr-bar"><i style="--c:{E(by[r["model"]]["colour"])};width:{r["pct"] or 0}%"></i></span>'
        f'<b>{"–" if r["pct"] is None else str(_pct(r)) + "%"}</b></span></td></tr>'
        for i, r in enumerate(rows))
    head = (f'<tr><th>#</th><th>AI agent</th><th>{"W–L–D" if any(r.get("drawn") for r in rows) else "W–L"}</th>'
            + ('<th>Played</th>' if played else "") + '<th>Win %</th></tr>')
    return (f'<div class="mt-wrap"><table class="mt mt--home wr eb"><thead>{head}</thead><tbody>{body}</tbody></table></div>'
            f'<p class="rp-note wr-note">{E(h2h_line(site, scope))}</p>')


def episodic_board(site: Site) -> str:
    return mode_win_table(site, "arena")


def h2h_records(site: Site) -> dict:
    """Every counted head-to-head match of the duel and team sports, from the sport-page data (data/sport_pages):
    [sport index, mode (0 = Episodic / Open Arena board, 1 = Continual / Championship), row model, other model, winner
    (model index, -1 = draw), level (1 = decided at a level score)]. Same rule as the win-rate table: official result, a
    level match counts for the official winner; forfeits, no-shows and matches a side did not finish are left out."""
    import json  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415
    root = Path(__file__).resolve().parent.parent / "data" / "sport_pages"
    names = [m["name"] for m in site.models]
    idx = {n: i for i, n in enumerate(names)}
    w = site.results.get("win_rate") or {}
    left_out = {f["fixture"] for f in w.get("forfeits") or []}
    h2h = [x for f in site.cfg["formats"] if f["id"] in ("duel", "team") for x in f["sports"]
           if x in site.sport_by_id and x not in exhibition_ids(site)]
    sports, out = [], []
    for sid in h2h:
        f = root / f"{sid}.json"
        if not f.is_file():
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        si = len(sports)
        sports.append({"id": sid, "name": site.sport_by_id[sid]["name"]})
        for mode, key in ((0, "open_arena"), (1, "championship")):
            if mode == 0 and (pb := paper_board(site, sid)) and not pb.get("records"):  # the paper's board replaces the synced one; its matches are not in the site data
                continue
            for st in (d.get(key) or {}).get("stages") or []:
                for m in st.get("matches") or []:
                    if m.get("status") != "resolved" or m.get("decided_by") == "forfeit" or m["id"] in left_out:
                        continue
                    a, b = (s.get("model") for s in m["sides"])
                    if a not in idx or b not in idx or a == b:
                        continue
                    sc = {s["model"]: s.get("score") for s in m["sides"]}
                    win = idx.get(m.get("winner"), -1)
                    level = int(win >= 0 and sc[a] == sc[b])
                    out.append([si, mode, idx[a], idx[b], win, level])
    return {"models": names, "sports": sports, "matches": out}


# ---------------------------------------------------------------- Episodic Learning medal table (from results.json open_arena)

EPISODIC_MEDAL_RULE = ("Medals = the top 3 of each sport's Episodic Learning board (Open Arena), in the board's official order: "
                       "win 3, draw 1; ties by score difference, then head to head.")


def solo_round1(site: Site) -> dict:
    """The solo sports' Episodic boards: each model's FIRST match of the medal series, played from a fresh workspace
    (data/sport_pages/<sport>.json championship rows, match 1, from the official records). Ranked by that match's score
    with the series' own rule: higher first; a match without a valid result (no-show) counts 0. Equal scores share a
    rank (the series' later tie-breaks, best round and then lots, do not apply to a single round).
    -> {sport: [{model, value, no_show, rank}]}"""
    import json  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415
    root = Path(__file__).resolve().parent.parent / "data" / "sport_pages"
    solo = [x for f in site.cfg["formats"] if f["id"] == "solo" for x in f["sports"] if x in site.sport_by_id]
    out = {}
    for sid in solo:
        f = root / f"{sid}.json"
        if not f.is_file():
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        ch = d.get("championship") or {}
        rows = []
        for r in ch.get("rows") or []:
            m1 = next((m for m in r.get("matches") or [] if m.get("match") == 1), None)
            if m1 is None or m1.get("pending"):
                continue
            rows.append({"model": r["model"], "value": 0.0 if m1.get("no_show") else float(m1.get("value") or 0),
                         "no_show": bool(m1.get("no_show")), "fixture": m1.get("id")})
        # Episodic-only entrants (no Championship series): their first series match, from the same file's
        # episodic_extra (tools/web/episodic_extra.py, read-only on the eval state)
        for m1 in ((d.get("episodic_extra") or {}).get("rows") or []):
            if m1.get("match") == 1 and not m1.get("pending"):
                rows.append({"model": m1["model"], "value": 0.0 if m1.get("no_show") else float(m1.get("value") or 0),
                             "no_show": bool(m1.get("no_show")), "fixture": m1.get("id"), "replay": m1.get("replay")})
        rows.sort(key=lambda r: -r["value"])
        for i, r in enumerate(rows):
            r["rank"] = rows[i - 1]["rank"] if i and rows[i - 1]["value"] == r["value"] else i + 1
        if rows:
            out[sid] = rows
    return out


def episodic_medals(site: Site) -> dict:
    """Gold / silver / bronze per model over the Episodic Learning boards (one match, fresh workspace), aggregated like the
    Championship medal table. Boards: the 12 duel and team Open Arena round robins (results.json open_arena rows,
    official order: points, score difference, head to head) and the 4 solo sports' first series match (solo_round1).
    Rank 1 / 2 / 3 -> gold / silver / bronze; a shared rank shares the medal; a board with fewer than three ranked
    entrants gives fewer medals. Only complete boards count (an incomplete one is listed as in progress). Drone racing and
    full-size racing have no Episodic board."""
    oa = site.results.get("open_arena") or {}
    names = [m["name"] for m in site.models]
    tally = {n: {"gold": 0, "silver": 0, "bronze": 0} for n in names}
    counted, pending, podiums, close = [], [], {}, []
    solo = solo_round1(site)
    for s in site.sports:
        b = oa.get(s["id"])
        if s["id"] in exhibition_ids(site):  # exhibition: board shown, no medals (data/exhibition.json)
            continue
        pb = paper_board(site, s["id"])
        if pb:
            rows = sorted(pb["rows"], key=lambda r: r["rank"])
            if pb["kind"] == "points":
                for a, c in zip(rows, rows[1:]):
                    if a["points"] == c["points"] and a["rank"] <= 3:
                        close.append({"sport": s["id"], "ranks": [a["rank"], c["rank"]], "models": [a["model"], c["model"]], "points": a["points"],
                                      "diff": [a["score_for"] - a["score_against"], c["score_for"] - c["score_against"]]})
        elif s["id"] in solo:
            rows = [{"model": r["model"], "rank": r["rank"]} for r in solo[s["id"]]]
        elif isinstance(b, dict) and b.get("rows"):
            if not b.get("complete"):
                pending.append(s["id"])
                continue
            rows = sorted(b["rows"], key=lambda r: r["rank"])
            # medal places decided on a tie-break (equal points across a medal boundary): listed for review
            for a, c in zip(rows, rows[1:]):
                if a["points"] == c["points"] and a["rank"] <= 3:
                    close.append({"sport": s["id"], "ranks": [a["rank"], c["rank"]], "models": [a["model"], c["model"]], "points": a["points"],
                                  "diff": [a["score_for"] - a["score_against"], c["score_for"] - c["score_against"]]})
        else:
            continue
        counted.append(s["id"])
        pod = {}
        for r in rows:
            k = {1: "gold", 2: "silver", 3: "bronze"}.get(r["rank"])
            if k and r["model"] in tally:
                tally[r["model"]][k] += 1
                pod.setdefault(k, []).append(r["model"])
        podiums[s["id"]] = pod
    key = lambda n: (tally[n]["gold"], tally[n]["silver"], tally[n]["bronze"])  # noqa: E731
    order = sorted(names, key=lambda n: tuple(-x for x in key(n)))
    table = []
    for i, n in enumerate(order):
        rank = table[-1]["rank"] if table and key(order[i - 1]) == key(n) else i + 1
        table.append({"model": n, **tally[n], "rank": rank})
    no_board = [s["id"] for s in site.sports if s["id"] not in counted and s["id"] not in pending
                and s["id"] not in exhibition_ids(site)]
    return {"table": table, "counted": counted, "pending": pending, "no_board": no_board, "podiums": podiums, "close": close,
            "solo": solo}


def medal_rows_html(site: Site, table: list) -> str:
    """The medal board (src/boards.py) for any list of {model, gold, silver, bronze, rank}."""
    import boards  # noqa: PLC0415
    return boards.medal_board(site, table)


def episodic_medal_block(site: Site) -> str:
    """The Episodic Learning medal table (rule: medals.episodic_medals)."""
    return f'<div class="mt-home">{medal_rows_html(site, episodic_medals(site)["table"])}</div>'


def board_counts(site: Site) -> dict:
    """What each leaderboard is based on, counted from the sport-page records (data/sport_pages) and the official
    left-out list (results.json win_rate.forfeits: no-shows and matches a side did not finish):
    episodic = sports with an Open Arena round robin (its matches played) plus the solo sports (their first series match); continuous = all sports with a Championship,
    every match played (duel / team-duel round robin and knockout, the solo sports' series matches, the drone time-trial
    matches, heats and final, the full-size races); h2h = the duel and team matches behind win rate and head-to-head."""
    import json  # noqa: PLC0415
    import re  # noqa: PLC0415
    from pathlib import Path  # noqa: PLC0415
    root = Path(__file__).resolve().parent.parent / "data" / "sport_pages"
    left = {(f["scope"], f["fixture"]) for f in (site.results.get("win_rate") or {}).get("forfeits") or []}
    exh = exhibition_ids(site)
    h2h = {x for f in site.cfg["formats"] if f["id"] in ("duel", "team") for x in f["sports"] if x not in exh}

    def fixtures(o, out):
        if isinstance(o, dict):
            i = o.get("id") or o.get("fixture")
            if isinstance(i, str) and re.match(r"^[A-Z0-9]{4}-F\d+$", i):
                out.setdefault(i, o)  # the match record, not its nested replay entry (same fixture id)
            for v in o.values():
                fixtures(v, out)
        elif isinstance(o, list):
            for v in o:
                fixtures(v, out)
    c = {"ep_sports": 0, "ep_played": 0, "ep_h2h": 0, "co_sports": 0, "co_played": 0, "co_h2h": 0}
    solo1 = solo_round1(site)
    for s in site.sports:
        f = root / f"{s['id']}.json"
        if not f.is_file() or s["id"] in exh:
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        oa, ch = {}, {}
        if not (pb := paper_board(site, s["id"])) or pb.get("records"):
            fixtures(d.get("open_arena") or {}, oa)
        fixtures(d.get("championship") or {}, ch)
        played = lambda fx, scope: sum(1 for k, m in fx.items() if (scope, k) not in left and not m.get("no_show")  # noqa: E731
                                       and m.get("status") in (None, "resolved") and not m.get("pending"))
        if oa:
            c["ep_sports"] += 1
            c["ep_played"] += played(oa, "arena")
            if s["id"] in h2h:
                c["ep_h2h"] += played(oa, "arena")
        elif (pb := paper_board(site, s["id"])):  # the paper's board: a round robin, or one race
            c["ep_sports"] += 1
            n = len(pb["rows"])
            c["ep_played"] += n * (n - 1) // 2 if pb["kind"] == "points" else 1
        elif s["id"] in solo1:  # solo: the first series match, fresh workspace
            c["ep_sports"] += 1
            c["ep_played"] += sum(1 for r in solo1[s["id"]] if not r["no_show"])
        if ch:
            c["co_sports"] += 1
            n = played(ch, "championship")
            c["co_played"] += n
            if s["id"] in h2h:
                c["co_h2h"] += n
    c["h2h_sports"] = len([x for x in h2h if x in site.sport_by_id])
    return c


def count_line(site: Site, key: str) -> str:
    c = board_counts(site)
    if key == "episodic":
        return f'{c["ep_sports"]} sports · {c["ep_played"]} matches played'
    return f'{c["co_sports"]} sports · {c["co_played"]} matches and races played'


def h2h_line(site: Site, scope: str) -> str:
    """The one footnote under Win rate and Head-to-head: what the totals are based on."""
    c = board_counts(site)
    n = c["ep_h2h"] if scope == "arena" else c["co_h2h"]
    left = [site.sport_by_id[x]["name"] for x in site.sport_by_id if scope == "arena" and (pb := paper_board(site, x)) and pb["kind"] == "points" and not pb.get("records")]
    k = c["h2h_sports"] - len(left)
    out = (f'{k} duel and team sports · {n} matches played. Solo sports, drone and racing have no '
           f'head-to-head matches.')
    if left:
        out += f' {" and ".join(left)} counts in the medals with the paper\'s standings; its match-by-match records are not on the site yet, so it is left out here.'
    return out


# ---------------------------------------------------------------- exhibition sports (data/exhibition.json)
# An exhibition sport keeps its page, results and replays but counts in no medal table, win rate or head-to-head, on
# both boards and for every entrant (models added later included). apply_exhibition() runs once per build, after
# results.json is loaded, and recomputes the medal table and win rate from the official data minus those sports, so a
# re-run of medals_sync.py / sportpage_sync.py needs no change.


def exhibition(site: Site) -> dict:
    if "_exhibition" not in site.cfg:
        import json  # noqa: PLC0415
        f = ROOT / "data" / "exhibition.json"
        site.cfg["_exhibition"] = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    return site.cfg["_exhibition"]


def exhibition_ids(site: Site) -> set:
    return {x for x in (exhibition(site).get("sports") or {}) if x in site.sport_by_id}


def exhibition_label(site: Site) -> str:
    return (exhibition(site).get("label") or {}).get("en") or "Exhibition (not in the medal table)"


def _rank_table(rows: list) -> list:
    """Gold, then silver, then bronze; equal records share a rank (1, 1, 3) — the rule of medals_sync.rank_table."""
    key = lambda r: (r["gold"], r["silver"], r["bronze"])  # noqa: E731
    rows = sorted(rows, key=lambda r: tuple(-x for x in key(r)))
    for i, r in enumerate(rows):
        r["rank"] = rows[i - 1]["rank"] if i and key(rows[i - 1]) == key(r) else i + 1
    return rows


def apply_exhibition(site: Site) -> None:
    """Take the exhibition sports out of results.json's medal table and win rate (in memory, every build)."""
    res = site.results
    exh = exhibition_ids(site)
    if not exh or not res or res.get("_exhibition_applied"):
        return
    res["_exhibition_applied"] = sorted(exh)
    by = res.get("by_sport") or []
    if by and any(r.get("gold") for r in by):
        names = [m["name"] for m in site.continual_models]
        tally = {n: {"gold": 0, "silver": 0, "bronze": 0} for n in names}
        for r in by:
            if r.get("status") != "final" or r["sport"] in exh:
                continue
            for k in ("gold", "silver", "bronze"):
                if r.get(k) in tally:
                    tally[r[k]][k] += 1
        res["medal_table"] = _rank_table([{"model": n, **c} for n, c in tally.items()])
    w = res.get("win_rate")
    if w:
        d = h2h_records(site)  # official results of the duel / team-duel sports, exhibitions already left out
        ms = d["models"]
        scopes = {}
        for key, mode in (("both", None), ("championship", 1), ("arena", 0)):
            acc = {n: {"played": 0, "won": 0, "drawn": 0, "lost": 0} for n in ms}
            for _, md, a, b, win, _ in d["matches"]:
                if mode is not None and md != mode:
                    continue
                for e in (a, b):
                    c = acc[ms[e]]
                    c["played"] += 1
                    c["won" if win == e else ("drawn" if win == -1 else "lost")] += 1
            rows = [{"model": n, **c, "pct": round(100 * c["won"] / c["played"], 1) if c["played"] else None} for n, c in acc.items()]
            rows.sort(key=lambda r: (-(r["pct"] or 0), -r["won"]))
            if key == "championship":
                cont = {m["name"] for m in site.continual_models}
                rows = [r for r in rows if r["model"] in cont]
            scopes[key] = rows
        lv = {"both": 0, "championship": 0, "arena": 0}
        for _, md, _, _, _, level in d["matches"]:
            lv["both"] += level
            lv["arena" if md == 0 else "championship"] += level
        w["scopes"], w["level_decided"] = scopes, lv
        w["forfeits"] = [f for f in w.get("forfeits") or [] if f.get("sport") not in exh]
        w["sports"] = [x for x in w.get("sports") or [] if x not in exh]
        w["not_counted"] = list(w.get("not_counted") or []) + sorted(exh)


def notes_fold(site: Site, key: str) -> str:
    """Short notes on counted results and the exhibitions, inside a board's 'How this board is made' fold."""
    ex = exhibition(site)
    names = {s["id"]: s["name"] for s in site.sports}
    exh = sorted(exhibition_ids(site), key=lambda x: [s["id"] for s in site.sports].index(x))
    items = []
    ver = paper(site).get("episodic_line" if key == "episodic" else "continual_line")
    if ver:
        items.append(f'<li><b>Versions</b>: {E(ver)}.</li>')
    if exh:
        items.append(f'<li><b>{E(" and ".join(names[x] for x in exh))}</b>: exhibitions in Season 1. Their results and replays '
                     'stay on their pages; they count in no medal table, win rate or head-to-head.</li>')
    if key == "episodic":  # an entrant's own note (models.json episodic_note: e.g. an entrant that joined later)
        items += [f'<li><b>{E(model_name(m))}</b>: {E(m["episodic_note"]["en"])}</li>' for m in site.models
                  if (m.get("episodic_note") or {}).get("en")]
    items += [f'<li><b>{E(names.get(sid, sid))}</b>: {E(en)}</li>' for sid, en, *_ in (ex.get("notes") or {}).get(key) or []
              if sid in names and sid not in exh]
    if not items:
        return ""
    return f'<div class="hb-notes"><h4>Notes on the results</h4><ul>{"".join(items)}</ul></div>'


def exhibition_notice(site: Site, sid: str) -> str:
    """The notice block on an exhibition sport's page."""
    x = (exhibition(site).get("sports") or {}).get(sid)
    if not x or sid not in site.sport_by_id:
        return ""
    en = x.get("en") or {}
    pts = "".join(f"<li>{E(p)}</li>" for p in en.get("points") or [])
    return (f'<section class="band exh-note" id="exhibition"><div class="wrap"><div class="exh-box">'
            f'<span class="tag tag--exh">{E(exhibition_label(site))}</span><h2 class="exh-h">{E(en.get("title", ""))}</h2>'
            f'<ul class="exh-pts">{pts}</ul></div></div></section>')


# ---------------------------------------------------------------- Continual Learning: every sport's board (Olympics Championship)

CONTINUAL_BOARDS_ID = "continual-boards"  # the grid's anchor; the old "#by-sport" tab links land here too
_DECIDED = {"coin_toss": "coin toss", "toss": "coin toss", "lot": "lot", "lots": "lot", "shootout": "penalties",
            "pso": "penalties", "sudden_death": "sudden death", "walks": "the sport's tie-break", "chess_clock": "the sport's tie-break"}
_MEDAL_WORD = {1: ("g", "Gold"), 2: ("s", "Silver"), 3: ("b", "Bronze")}


def _sport_page(sid: str) -> dict:
    import json  # noqa: PLC0415
    f = ROOT / "data" / "sport_pages" / f"{sid}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def _ko_line(m: dict | None, label: str, first: str | None, sid: str) -> str:
    """One knockout match in one line, both sides named, winner first:
    'Final · GPT-6 Astra 7:6 Claude Opus 5.5', '... 0:0 ... · decided by lot', billiards 'A beat B · 0:5 balls left'."""
    if not m or m.get("status") not in (None, "resolved"):
        return ""
    db = (m.get("decided_by") or "").lower()
    sides = m.get("sides") or []
    a = next((s for s in sides if s.get("model") == (first or m.get("winner"))), sides[0] if sides else {})
    b = next((s for s in sides if s is not a), {})
    wa, wb = E(model_name(a.get("model", ""))), E(model_name(b.get("model", "")))
    sc = f'{a.get("score", "–")}:{b.get("score", "–")}'
    if db == "forfeit":
        txt = f"<b>{wa}</b> beat {wb} · forfeit"
    elif sid == "billiards":
        txt = f"<b>{wa}</b> beat {wb} · {sc} balls left"
    else:
        txt = f"<b>{wa}</b> <b class=co-sc>{sc}</b> {wb}"
    if db in _DECIDED and db != "forfeit":
        txt += f" · decided by {_DECIDED[db]}"
    return f'<p class="co-ko"><span>{E(label)}</span> · {txt} <small class="co-id">{E(m["id"])}</small></p>'


def _medal_label(rank) -> str:
    c, w = _MEDAL_WORD.get(rank, ("", ""))
    return f'<i class="medal medal--{c}"></i>{w}' if w else E(str(rank))


def _ranked_table(head: str, rows: list) -> str:
    """Place · Model · value rows (solo and race boards): medal label on places 1-3."""
    body = "".join(f'<tr><td class="oa-r co-mr{" is-m" if r in _MEDAL_WORD else ""}">{_medal_label(r)}</td>'
                   f'<td class="oa-m">{E(model_name(m))}</td><td class="oa-p">{E(v)}</td></tr>' for r, m, v in rows)
    return (f'<table class="oa-tab co-tab"><thead><tr><th>Place</th><th>Model</th><th>{E(head)}</th></tr></thead>'
            f'<tbody>{body}</tbody></table>')


def continual_panel(site: Site) -> str:
    """The Continual Learning tab's per-sport boards (Olympics Championship), the Episodic grid's card style and order:
    duel and team sports first (podium of the knockout, final and bronze-match scores, round-robin standings), then
    the solo sports (mean of three matches) and the race sports (drone: final race series; racing: points over three
    races). Medals from results.json by_sport; matches and standings from data/sport_pages (read only)."""
    import boards  # noqa: PLC0415
    fmt_of = {x: f["id"] for f in site.cfg["formats"] for x in f["sports"]}
    groups = {"h2h": [], "solo": [], "race": []}
    for s in site.sports:
        sid, d = s["id"], _sport_page(s["id"])
        ch, r = d.get("championship") or {}, _row(site, s["id"])
        if not ch or not r:
            continue
        tag = f'<span class="bc-tag" title="{E(exhibition_label(site))}">Exhibition</span>' if sid in exhibition_ids(site) else ""
        if r.get("status") != "final":
            tag += '<span class="bc-tag">In progress</span>'
        more = site.sport_url(s) + "#records"
        fmt = fmt_of.get(sid)
        if fmt in ("duel", "team"):
            st = {x["id"]: x for x in ch.get("stages") or []}
            fin = ((st.get("final") or {}).get("matches") or [None])[0]
            groups["h2h"].append(boards.podium_card(
                site, s, [(k[0], r[k]) for k in ("gold", "silver", "bronze") if r.get(k)], _final_line(fin, r.get("gold"), sid), more, tag,
                places=sid in exhibition_ids(site)))
        elif fmt == "solo":
            unit = ch.get("unit") or ""
            rows = [(x["rank"], x["model"], float(x["mean"] or 0), None) for x in sorted(ch.get("rows") or [], key=lambda x: x["rank"])]
            groups["solo"].append(boards.sport_card(site, s, rows, unit, more, tag, medals=True))
        elif fmt == "race" and ch.get("races"):  # drone: medals from the four-drone final; fewer points is better, so no bars
            fin = next((x for x in ch["races"] if x.get("stage") == "final"), {})
            pts = {x["model"]: x["points"] for x in fin.get("rows") or []}
            rows = [(x["rank"], x["model"], None, str(pts[x["model"]]) if x["model"] in pts else "—")
                    for x in sorted(ch.get("ranking") or [], key=lambda x: x["rank"])]
            groups["race"].append(boards.sport_card(site, s, rows, "final pts · fewer wins", more, tag, medals=True))
        elif fmt == "race":  # full-size racing: points over the race series
            rows = [(x["rank"], x["model"], x["points"], None) for x in sorted(ch.get("rows") or [], key=lambda x: x["rank"])]
            groups["race"].append(boards.sport_card(site, s, rows, "pts", more, tag, medals=True))
    cards = groups["h2h"] + groups["solo"] + groups["race"]
    if not cards:
        return ""
    return (f'<span class="anchor" id="{CONTINUAL_BOARDS_ID}"></span><span class="anchor" id="by-sport"></span>'
            f'<h3 class="lb-h3">Every sport</h3><div class="bcgrid">{"".join(cards)}</div>')


def _final_line(m: dict | None, first: str | None, sid: str) -> str:
    """The final's score under a podium, winner first: 'Final 7 : 6' (+ how a level final was decided)."""
    if not m or m.get("status") not in (None, "resolved"):
        return ""
    db = (m.get("decided_by") or "").lower()
    sides = m.get("sides") or []
    a = next((x for x in sides if x.get("model") == (first or m.get("winner"))), sides[0] if sides else {})
    b = next((x for x in sides if x is not a), {})
    if db == "forfeit":
        sc = "forfeit"
    elif sid == "billiards":
        sc = ""
    else:
        sc = f'{a.get("score", "–")} : {b.get("score", "–")}'
    how = f'<i>{E(_DECIDED[db])}</i>' if db in _DECIDED and db != "forfeit" else ""
    return f'<p class="bc-final"><span>Final</span><b>{E(sc)}</b>{how}</p>' if (sc or how) else ""
