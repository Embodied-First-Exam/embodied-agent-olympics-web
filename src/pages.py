"""Inner pages: Sports, sport pages, The Match, Competitions, Results, Watch. Each function returns (path, html).
One heading per screen, short lines, footage first; detail lives in the docs."""
from __future__ import annotations

import json
import re

import home as story
import medals
import clseries
import openrank
import paperfigs
from layout import E, Site, icon, model_logo, model_name, page, slug, todo

CATEGORIES = ["Team ball", "Racket", "Precision", "Athletics", "Speed"]

# Seat compute per sport (Chi 12-03, S8), as the sport pages say it (Chi 12-03 evening: "GPU + CPU" or "CPU", no card
# names or counts on sport pages; the hardware detail stays on Platform -> Compute only). GPU in 12 sports (half an
# RTX PRO 6000 per seat), CPU only in 6; sources: each official task's instruction.md "### Compute and workspace".
_GPU_SPORTS = ("amfootball", "badminton", "baseball", "basketball", "beachvolleyball", "hurdles", "javelin", "soccer_hsl",
               "soccer_hsl_team", "sprint", "tabletennis", "tennis")
_CPU_SPORTS = ("billiards", "curling", "soccer_ssl", "drone", "racing", "stuntcar")
GPU_KIT = {**{k: "GPU + CPU" for k in _GPU_SPORTS}, **{k: "CPU" for k in _CPU_SPORTS}}
GPU_KIT_SHORT = GPU_KIT  # compact facts row: the same words


# ---------------------------------------------------------------- helpers
def short_body(s: dict) -> str:
    b = s["body"]
    for known in ("Booster T1", "Unitree G1"):
        if b.startswith(known):
            return known + " humanoid"
    return re.split(r" \(|, |: ", b)[0].replace("Original ", "")


def short(text: str | None) -> str | None:
    """First clause only: '3 v 3; one agent controls...' -> '3 v 3'."""
    t = todo(text)
    if not t:
        return None
    t = re.split(r";|\(| — ", t)[0].strip().rstrip(",")
    return t[:1].upper() + t[1:]


def best_still(site: Site, s: dict) -> str:
    if s.get("still") and "640x360" not in (s["still"].get("size") or ""):
        return site.murl(s["still"]["url"])
    if s["clips"]:
        return site.murl(s["clips"][0]["poster"]["url"])
    return site.murl((s.get("still") or s["thumb"])["url"])


def robot_kind(s: dict) -> str:
    """The sport's robot type, from sports.json body: Humanoid, Wheeled Robot, Drone or Race Car ("" if none fits)."""
    b = (s.get("body") or "").lower()
    for word, kind in (("humanoid", "Humanoid"), ("wheeled", "Wheeled Robot"), ("quad", "Drone"), ("single-seater", "Race Car")):
        if word in b:
            return kind
    return ""


def real_time(s: dict) -> bool:
    """A sport whose match runs in real time (every sport but the turn-based ones)."""
    return "turn-based" not in (s.get("kind") or "").lower()


def sport_head(s: dict) -> tuple[str, str]:
    """(title, description) of a sport page's head: the robot type before the name unless the name already says it; the
    pitch plus one line on how the match is played, without that line when the description would pass 160 characters."""
    kind, name = robot_kind(s), s["name"]
    title = f"{kind} {name}" if kind in ("Humanoid", "Wheeled Robot") and kind.split()[0].lower() not in name.lower() else name
    match = "match" if "head-to-head" in (s.get("kind") or "").lower() else "event"
    tail = (f" Coding agents write the control program; the {match} runs in real time." if real_time(s)
            else " Coding agents write the control program for this event.")
    desc = s["pitch"] + tail
    return title, (desc if len(desc) <= 160 else s["pitch"])


def phead(title: str, lead: str = "", extra: str = "") -> str:
    return (f'<section class="phead"><div class="wrap"><h1 class="display">{title}</h1>'
            f'{f"<p class=lead>{E(lead)}</p>" if lead else ""}{extra}</div></section>')


def docs_row(site: Site, line: str) -> str:
    if not site.cfg["links"].get("docs"):  # no docs site yet: no dead button
        return ""
    return (f'<section class="band"><div class="wrap"><div class="docs-row"><p>{E(line)}</p>'
            f'{site.ext_link("docs", "Open the docs", "btn btn--ghost")}</div></div></section>')


def flag(colour: str) -> str:
    return f'<i class="flag" style="--c:{E(colour)}"></i>'


# ---------------------------------------------------------------- Sports
# ---------------------------------------------------------------- Sports page (variant B chosen by Chi 11-25)
# Platforms and events as in the paper's sports table (3_benchmark.tex, Table "The 18 sports"): six robots, four events.
PLATFORM = {"sprint": "G1", "hurdles": "G1", "javelin": "G1", "badminton": "G1", "tabletennis": "G1", "curling": "G1",
            "billiards": "G1", "tennis": "G1", "basketball": "G1 ×3", "baseball": "G1 ×5", "beachvolleyball": "G1 ×2",
            "soccer_hsl": "T1 ×3", "soccer_hsl_team": "T1 ×3", "amfootball": "T1 ×8", "soccer_ssl": "SSL robot ×11",
            "drone": "Quadrotor", "racing": "Race car", "stuntcar": "Stunt car"}
PLATFORMS = [("G1", "Unitree G1 humanoid"), ("T1", "Booster T1 humanoid"), ("SSL", "Small Size League wheeled robot"),
             ("Quadrotor", "Racing quadrotor"), ("Race car", "Full-size race car"), ("Stunt car", "Thruster stunt car")]
EVENT = {"sprint": "Solo", "hurdles": "Solo", "javelin": "Solo", "stuntcar": "Solo",
         "badminton": "Duel", "tabletennis": "Duel", "curling": "Duel", "billiards": "Duel", "tennis": "Duel",
         "soccer_hsl": "Team", "soccer_hsl_team": "Team", "soccer_ssl": "Team", "basketball": "Team", "amfootball": "Team",
         "baseball": "Team", "beachvolleyball": "Team", "drone": "Race", "racing": "Race"}
DEMANDS = {"sprint": "Locomotion", "hurdles": "Locomotion", "javelin": "Throwing", "stuntcar": "Vehicle dynamics",  # paper table, "Demands"
           "badminton": "Interception", "tabletennis": "Interception", "curling": "Friction (ice) · turn-based",
           "billiards": "Friction (cloth) · turn-based", "tennis": "Interception, locomotion", "soccer_hsl": "Locomotion, team play",
           "soccer_hsl_team": "Multi-agent team", "soccer_ssl": "Team play", "basketball": "Throwing, contact",
           "amfootball": "Contact, team play", "baseball": "Interception, throwing", "beachvolleyball": "Interception, team play",
           "drone": "Flight dynamics", "racing": "Vehicle dynamics"}
EVENTS = [("Solo", "One entrant at a time on the same course."), ("Duel", "One against one."),
          ("Team", "Team against team."), ("Race", "Several entrants on one course.")]


def _vcard(site: Site, s: dict, tag: str) -> str:
    hover = (f'<video muted loop playsinline preload="none" data-hover-src="{E(site.murl(s["clips"][0]["web_720p"]["url"]))}"></video>'
             if s["clips"] else "")
    line = DEMANDS.get(s["id"], "")
    return (f'<a class="vc" id="{E(s["id"])}" href="{site.sport_url(s)}" data-hover><span class="vc-media"><img src="{E(best_still(site, s))}" alt="" loading="lazy">{hover}</span>'
            f'<span class="vc-body"><span class="vc-top">{icon(s["id"])}<strong>{E(s["name"])}</strong></span>'
            f'<span class="vc-meta"><span class="tag vc-tag">{E(tag)}</span><span class="vc-line">{E(line)}</span></span></span></a>')


def open_top(site: Site, d: dict) -> str:
    """The Open ranking tab's text above the entry figure. With the second-round E4 (site.json entry_fig e4 / e4a, side
    previews; Chi 12-03): one goal sentence; the two explanations move into "How the ranking works"."""
    import entryfig2  # noqa: PLC0415
    if entryfig2.choice(site) in ("e4", "e4a") and d["sport"] == "soccer_ssl":
        import entryfig4  # noqa: PLC0415
        return f'<h3 class="op-goal">{E(entryfig4.GOAL)}</h3><p class="op-goal-l">{E(entryfig4.GOAL_LINE)}</p>'
    rel = E(medals.OPEN_RELATION) if d["sport"] == "soccer_ssl" else ""
    return f'<p class="lb-how">{E(medals.OPEN_LINE)}</p><p class="lb-rel">{rel}</p>'


def sports_index(site: Site):
    """The Sports page (Chi 11-25: variant B): grouped by the paper's four events, the robot as each card's tag; each group
    heading carries the paper's format mark (Chi 12-03)."""
    import home  # noqa: PLC0415
    import sportsoverview  # noqa: PLC0415  (Chi 12-03: the paper's sports tables as one Overview, above the cards)
    groups = []
    for key, line in EVENTS:
        ss = [site.sport_by_id[r[1]] for r in sportsoverview.ROWS if r[0] == key and r[1] in site.sport_by_id]  # the paper's order, as the Overview
        groups.append(f'<section class="vg" id="{key.lower()}"><h2 class="h3">{home.fmt_mark(key.lower(), "fm vg-fm")}{E(key)} <small>{len(ss)}</small></h2><p class="vg-l">{E(line)}</p><div class="vgrid">'
                      + "".join(_vcard(site, s, PLATFORM[s["id"]]) for s in ss) + "</div></section>")
    body = phead(f"{len(site.sports)} sports", "Real time · Realistic robot limits · Realistic sensors · Real sport rules · Low-level control")
    body += f'<section class="band so-band"><div class="wrap">{sportsoverview.table(site)}</div></section>'
    body += f'<section class="band" style="padding-top:0"><div class="wrap">{"".join(groups)}</div></section>'
    return "sports/", page(site, path="sports/", title="18 Robot Sports for Coding Agents", body=body)


# ---------------------------------------------------------------- Sport page
def sport_page(site: Site, i: int):
    import sport  # noqa: PLC0415  the new four-block page, for every sport with data/sport_pages/<id>.json
    d = sport.load(site.sports[i]["id"])
    if d:
        path, html = sport.render(site, i, d)
        note = medals.exhibition_notice(site, site.sports[i]["id"])  # exhibition sports: one notice above the records
        if note:
            m = re.search(r'<section[^>]*\bid="records"', html) or re.search(r'<nav class="sp-sub"', html)
            html = html[:m.start()] + note + html[m.start():] if m else html
        return path, html
    s = site.sports[i]
    tick = story.tick_ms(s)
    facts = [("Body", short_body(s)), ("Format", short(s["team"])), ("Sees", short(s["sees"])),
             ("Control", f"Every {tick}" if tick else short(s["control"])), ("Training", GPU_KIT.get(s["id"]))]
    spec = "".join(f'<div><dt class="kicker">{k}</dt><dd>{E(v) if v else "At release"}</dd></div>' for k, v in facts)
    tests = "".join(f"<li>{E(h)}</li>" for h in s["hard"])

    if s["clips"]:
        c = s["clips"][0]
        media = (f'<video muted loop playsinline preload="none" poster="{E(site.murl(c["poster"]["url"]))}" data-lazy data-autoplay '
                 f'data-web="{E(site.murl(c["web_720p"]["url"]))}"'
                 + (f' data-hd="{E(hd)}"' if (hd := site.murl(c["master_1440p"]["url"])) else "") + '></video>')
        tag = (f'<span class="tag shero-tag">Official match · {E(c["match"])}</span>' if c.get("match")
               else '<span class="tag shero-tag">Development replay</span>')
    else:
        media = f'<img src="{E(best_still(site, s))}" alt="{E(s["name"])} in Embodied Olympics">'
        tag = ''

    bs = next((r for r in site.results.get("by_sport", []) if r["sport"] == s["id"]), {})
    pod = "".join(f'<div class="pod pod--{k}"><span>{k}</span><strong>{E(model_name(bs[k])) if bs.get(k) else "At release"}</strong></div>'
                  for k in ("gold", "silver", "bronze"))
    body = f"""
<section class="shero">
  <div class="shero-media">{media}</div><div class="shero-shade"></div>
  <div class="wrap shero-in">{icon(s['id'], 'pic pic--xl')}<h1 class="display">{E(s['name'])}</h1>
    <p class="shero-pitch">{E(s['pitch'])}</p></div>
  {tag}
</section>
<section class="band"><div class="wrap"><dl class="spec">{spec}</dl></div></section>
<section class="band" style="padding-top:0"><div class="wrap split2">
  <h2 class="h2">What it tests.</h2><ol class="tests">{tests}</ol>
</div></section>
<section class="band band--line"><div class="wrap split2">
  <h2 class="h2">Podium.</h2><div class="podium">{pod}</div>
</div></section>"""
    t, d = sport_head(s)
    return f"sports/{slug(s)}/", page(site, path="sports/", title=t, body=body, description=d, dark_top=True,
                                      og_image_path=best_still(site, s), og_image_alt=f"{s['name']} in Embodied Olympics")


# ---------------------------------------------------------------- The Match
def match(site: Site):
    clips = story.clip_index(site)
    aw = story.arenas()
    stack = "".join(f'<li><b>{k + 1:02d}</b><strong>{w}</strong></li>' for k, w in enumerate(["Perception", "Strategy", "Motion", "Joints"]))
    body = phead("How an agent plays", "Three places. The agent decides when to use which.")
    body += f'<section class="band" style="padding-top:clamp(24px,3vw,48px)"><div class="wrap">{aw}</div></section>'
    body += story.chap3(site, clips, "01", "One match.", "Prepare, play, review, improve. The agent decides when.").replace("<i>/04</i>", "")
    body += f"""<section class="band"><div class="wrap">
  <div class="sec-h"><h2 class="h2">The whole stack.<br>Written by the agent.</h2></div>
  <ol class="stack4">{stack}</ol>
</div></section>"""
    body += docs_row(site, "Rules, protocols and evidence live in the docs.")
    return "match/", page(site, path="match/", title="The Match", body=body)


# ---------------------------------------------------------------- Competitions
def competitions(site: Site):
    boards = [("var(--accent)", "Fresh workspace", medals.EPISODIC, ["Every match starts from an empty workspace.", "Seven models; in each sport every pair plays once.", "Open to new models sport by sport, Wheeled Soccer first: a new model plays about six matches against opponents the Open Ranking Protocol picks."]),
              ("var(--gold)", "Workspace kept · Medals", medals.CONTINUOUS, ["Six models, one schedule.", "One workspace per agent, kept across the season: code, weights and notes carry over.", "Round robin, semifinals, final."])]
    bh = "".join(f'<article class="board" style="--c:{c}"><span class="kicker">{k}</span><h2>{n}</h2>'
                 f'<ul>{"".join(f"<li>{x}</li>" for x in pts)}</ul></article>' for c, k, n, pts in boards)
    short_line = {"duel": "One against one.", "team": "Team against team.", "race": "Many on one course.", "solo": "Three runs. Improve between."}
    fmts = "".join(
        f'<div class="fmt"><h3>{E(f["name"])}</h3><p>{short_line.get(f["id"], "")}</p>'
        f'<div class="fmt-pics">{"".join(icon(x) for x in f["sports"] if x in site.sport_by_id)}</div></div>'
        for f in site.cfg["formats"])
    body = phead("Two ways<br>to compete")
    body += f'<section class="band" style="padding-top:0"><div class="wrap boards">{bh}</div></section>'
    body += f'<section class="band" style="padding-top:clamp(24px,3vw,48px)"><div class="wrap">{story.tournament(site, home=True)}</div></section>'
    body += f'<section class="band"><div class="wrap"><div class="sec-h"><h2 class="h2">Four formats.</h2></div><div class="formats">{fmts}</div></div></section>'
    body += f"""<section class="band band--line"><div class="wrap">
  <div class="sec-h"><h2 class="h2">Did it really<br>get better?</h2><a class="tag" href="{site.url('sports/soccer-ssl/')}#agents">Per-sport curves on every sport page →</a></div>
  <div class="static">{story.growth_panels()}</div>
</div></section>"""
    body += docs_row(site, "Schedules, seeds and scoring live in the docs.")
    return "competitions/", page(site, path="competitions/", title="Competitions", body=body)


# ---------------------------------------------------------------- Results
def medal_table(site: Site) -> str:
    rows = {r["model"]: r for r in site.results.get("medal_table", [])}
    released = any(r.get("gold") is not None for r in rows.values())
    models = list(site.continual_models)
    if released:
        models.sort(key=lambda m: tuple(-(rows.get(m["name"], {}).get(k) or 0) for k in ("gold", "silver", "bronze")))
    cell = lambda v: "—" if v is None else E(str(v))  # noqa: E731
    body = []
    for i, m in enumerate(models):
        r = rows.get(m["name"], {})
        g, s, b = r.get("gold"), r.get("silver"), r.get("bronze")
        tot = None if g is None else (g or 0) + (s or 0) + (b or 0)
        body.append(f'<tr><td class="mt-rank">{i + 1 if released else "—"}</td>'
                    f'<td><span class="mt-model">{flag(m["colour"])}{model_logo(site, m)}<strong>{E(model_name(m))}</strong></span></td>'
                    f'<td class="mt-n">{cell(g)}</td><td class="mt-n">{cell(s)}</td><td class="mt-n">{cell(b)}</td><td class="mt-n">{cell(tot)}</td></tr>')
    head = "".join(f"<th>{h}</th>" for h in ["#", "Model", '<i class="medal medal--g"></i>Gold', '<i class="medal medal--s"></i>Silver',
                                           '<i class="medal medal--b"></i>Bronze', "Total"])
    return f'<div class="mt-wrap"><table class="mt{"" if released else " is-empty"}"><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


OA_EXCLUDED = ("drone", "racing", "soccer_hsl_team")  # Championship only in this edition (Team match: Open Arena on hold)


def results(site: Site):
    import homelayout, paperfig  # noqa: E401,PLC0415
    fwlb = homelayout.framework_leaderboard(site) if paperfig.choice(site, 2)[1] == "pb" else ""
    oa = site.results.get("open_arena")
    oa = oa if isinstance(oa, dict) and not any(isinstance(v, dict) for v in oa.values()) else {}  # real tables: medals.arena_panel
    boards = "".join(
        f'<div class="oa">{icon(s["id"])}<strong>{E(s["name"])}</strong><ol>'
        + ("".join(f'<li><span>{k + 1}</span>{E(model_name(t.get("model", "")))}</li>' for k, t in enumerate((oa.get(s["id"]) or [])[:3]))
           or "".join(f"<li><span>{k}</span>—</li>" for k in (1, 2, 3)))
        + "</ol></div>" for s in site.sports if s["id"] not in OA_EXCLUDED)
    mc = "".join(f'<article class="mcard" style="--c:{E(m["colour"])}">{model_logo(site, m)}<h3>{E(model_name(m))}</h3><p>{E(m["maker"])}'
                 f'{" · " + E(m["harness"]) if todo(m["harness"]) else ""}</p></article>' for m in site.models)
    reps = "".join(
        f'<a class="wtile" href="{site.url("watch/")}#clip={E(c["id"])}"><span class="wtile-img"><img src="{E(site.murl(c["poster"]["url"]))}" alt="" loading="lazy"></span>'
        f'<span class="wtile-t">{icon(s["id"])}{E(s["name"])}</span></a>'
        for s in site.sports for c in s["clips"][:1])
    replays = (f'<p class="rp-note">Replays from development. Match replays of each sport appear here at release.</p>'
               f'<div class="wgrid rp-grid">{reps}</div>')
    d, order, order_c = story.h2h_orders(site)  # head-to-head views (same data and order as the home page)
    tabs = [("arena", medals.EPISODIC), ("medals", medals.CONTINUOUS)] + [(f"open-{d['sport']}", "Open ranking") for d in openrank.boards(site)]
    tab_btns = "".join(f'<button role="tab" class="tab{" is-on" if k == 0 else ""}" data-tab="{t}">{l}</button>' for k, (t, l) in enumerate(tabs))
    tab_btns = "".join(f'<button role="tab" class="tab lb-mode{" is-on" if k == 0 else ""}" data-tab="{t}">{l}</button>' for k, (t, l) in enumerate(tabs))
    lbv = medals.lb_top(site)
    ed = {t: f for t, _, _, f in medals.LB_CARDS}   # the edition line, shown under the subtitle in variant t2
    edp = lambda t: f'<p class="lb-ed">{E(ed.get(t, ""))}</p>' if lbv == "t2" else ""  # noqa: E731
    body = f"""<section class="phead lb-phead{" lb-" + lbv if lbv else ""}" id="tables"><div class="wrap">
  <h1 class="display">Leaderboard</h1>
  {medals.lb_intro(lbv)}
  {"" if lbv == "t1" else f'<div class="lb-modes" role="tablist">{tab_btns}</div>'}
</div></section>
<section class="band rs-tables lb-body{" lb-" + lbv if lbv else ""}"><div class="wrap">
  <div class="rs-panels">
  <div class="panel" data-panel="medals"><p class="lb-line">{E(medals.CONTINUOUS_LINE)}</p>{edp("medals")}{medals.view_switch([("medals", "Medals", story.medal_table_home(site) + medals.flag_foot(site)), ("strength", "Strength", paperfigs.strength(site, "continual")), ("win", "Win rate", medals.mode_win_table(site, "championship", played=True)), ("h2h", "Head-to-head", story.h2h_matrix(site, d, order_c, 1, "continuous-lb"))])}{story.board_fold(site, "continuous")}{medals.continual_panel(site)}</div>
  {"".join(f'<div class="panel" data-panel="open-{d["sport"]}"><p class="lb-line">{E(medals.OPEN_CARD)}</p>{open_top(site, d)}{"" if clseries.on(site) and d["sport"] == "soccer_ssl" else f'<h3 class="lb-h3">{E(d["title"])}</h3>'}{clseries.open_panel(site, d) if clseries.on(site) and d["sport"] == "soccer_ssl" else openrank.block(site, d)}{fwlb}</div>' for d in openrank.boards(site))}
  <div class="panel is-on" data-panel="arena"><p class="lb-line">{E(medals.EPISODIC_LINE)}</p>{edp("arena")}{medals.view_switch([("medals", "Medals", medals.episodic_medal_block(site)), ("strength", "Strength", paperfigs.strength(site, "episodic")), ("win", "Win rate", medals.mode_win_table(site, "arena", played=True)), ("h2h", "Head-to-head", story.h2h_matrix(site, d, order, 0, "episodic-lb"))])}{story.board_fold(site, "episodic")}<h3 class="lb-h3">Every sport</h3>{medals.arena_panel(site, boards)}</div>
  </div>
</div></section>"""
    return "leaderboard/", page(site, path="leaderboard/", title="Real-Time Robot Agent Leaderboard", body=body, css=("css/cl.css",) if clseries.on(site) else ())


# ---------------------------------------------------------------- Documents
DOCS = [  # title, one line, target path (site page) or a site.json link key
    ("Research", "The research question and what the benchmark measures.", ("link", "paper")),
    ("Benchmark design", "How an agent plays: practice arena, workspace, competition arena; one match.", ("page", "match/")),
    ("Rules", "Formats, boards and how medals are won.", ("page", "competitions/")),
    ("Technical specifications", "Each sport's robot, observations, control and what it tests.", ("page", "sports/")),
    ("Evaluation protocol", "Seeds, schedules, checkpoint evaluations and scoring.", ("link", "docs")),
]


def documents(site: Site):
    rows = []
    for title, line, (kind, target) in DOCS:
        href = site.url(target) if kind == "page" else site.cfg["links"].get(target)
        if href:
            ext = kind == "link"
            rows.append(f'<a class="doc-row" href="{E(href)}"{" target=_blank rel=noopener" if ext else ""}><strong>{E(title)}</strong>'
                        f'<span>{E(line)}</span><b class="arr">{"↗" if ext else "→"}</b></a>')
        else:
            rows.append(f'<div class="doc-row is-todo"><strong>{E(title)}</strong><span>{E(line)}</span><em class="tag tag--pending">At release</em></div>')
    body = phead("Documents", "Design, rules and specifications of Embodied Olympics.")
    body += f'<section class="band" style="padding-top:0"><div class="wrap"><div class="docs-list">{"".join(rows)}</div></div></section>'
    return "documents/", page(site, path="documents/", title="Documents", body=body)


# ---------------------------------------------------------------- Watch
def watch(site: Site):
    clips = []
    for s in site.sports:
        for c in s["clips"]:
            clips.append({"id": c["id"], "sport": s["name"], "sport_id": s["id"], "shows": c["shows"],
                          "src": site.murl(c["web_720p"]["url"]), "master": site.murl(c["master_1440p"]["url"]),
                          "poster": site.murl(c["poster"]["url"])})
    first = clips[0]
    tiles = "".join(f'<button class="wtile{" is-on" if k == 0 else ""}" type="button" data-clip="{E(c["id"])}">'
                    f'<span class="wtile-img"><img src="{E(c["poster"])}" alt="" loading="lazy"></span>'
                    f'<span class="wtile-t">{icon(c["sport_id"])}{E(c["sport"])}</span></button>' for k, c in enumerate(clips))
    body = phead("Watch", extra='<div class="phead-row" style="margin-top:24px"><span class="tag">Official matches and development replays</span></div>')
    body += f"""<section class="band" style="padding-top:0"><div class="wrap">
  <figure class="wplayer" style="margin-top:0">
    <video controls playsinline preload="metadata" poster="{E(first['poster'])}" src="{E(first['src'])}" data-wvideo></video>
    <figcaption><strong data-wtitle>{E(first['sport'])}</strong>
      <a class="link" data-wmaster href="{E(first['master'] or '#')}"{'' if first['master'] else ' hidden'} target="_blank" rel="noopener">Full resolution <span class="ext">↗</span></a></figcaption>
  </figure>
  <div class="wgrid">{tiles}</div>
  <script type="application/json" data-wclips>{json.dumps({c['id']: c for c in clips})}</script>
</div></section>"""
    return "watch/", page(site, path="watch/", title="Watch Robot Matches by Coding Agents", body=body)


def not_found(site: Site):
    body = phead("Off the field", "This page does not exist.", f'<p style="margin-top:32px"><a class="btn btn--light" href="{site.url()}">Home</a></p>')
    return "404.html", page(site, path="", title="Not found", body=body)
