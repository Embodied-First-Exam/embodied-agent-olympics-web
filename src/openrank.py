"""Open ranking of one sport (data/openrank_<sport>.json; Open Ranking Protocol v1.5): the board of every model that
entered, how a new model enters, each new model's matches, and the sport's new Continual run (a placeholder until all of
its series are played: no partial numbers). Shown on the home page, the Leaderboard page (its own tab) and the sport page.
The paper edition's boards stay as they are; this board is labelled separately with its protocol, model count and the
sport versions of its matches."""
from __future__ import annotations

import json

from layout import ROOT, E, Site, model_logo, model_name

SPORTS = ("soccer_ssl",)  # sports with an open ranking, in display order


def load(sid: str) -> dict:
    f = ROOT / "data" / f"openrank_{sid}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}


def boards(site: Site) -> list:
    return [d for d in (load(s) for s in SPORTS) if d.get("rows")]


def _models(site: Site, d: dict) -> dict:
    by = {m["name"]: m for m in site.models}
    by.update({m["name"]: m for m in d.get("new_models") or []})
    return by


def _who(site: Site, m: dict, new: bool = False) -> str:
    sub = " · ".join(x for x in (m.get("harness"), f'{m["effort"]} effort' if m.get("effort") else None) if x)
    return (f'<span class="mt-model">{model_logo(site, m)}'
            f'<span class="mt-who"><strong>{E(model_name(m))}{" <em class=or-new>new</em>" if new else ""}</strong>'
            f'<small>{E(sub)}</small></span></span>')


def _no_new(site: Site) -> bool:
    """SITECL 12-02 (Chi): no "new" tags on the board once the Wheeled Soccer boards are on (site.json cl_soccer)."""
    import clseries  # noqa: PLC0415
    return clseries.on(site)


def table(site: Site, d: dict) -> str:
    """Elo as a horizontal bar per model from a common baseline of Elo 0, its 95 % interval as an error bar, the Elo number
    after the interval; rank range kept. One neutral bar colour (Chi 11-25)."""
    import clseries  # noqa: PLC0415  (the Checkpoint Evaluation tick, Chi 12-04)
    by = _models(site, d)
    top = max(clseries.ci95(r)[1] for r in d["rows"])
    scale = (int(top / 250) + 1) * 250  # axis end: the next 250 above the highest interval end
    pc = lambda v: max(0.0, min(100.0, v / scale * 100))  # noqa: E731
    ticks = "".join(f'<span style="left:{pc(t):.2f}%">{t}</span>' for t in range(0, scale + 1, 500))
    body = []
    for r in d["rows"]:
        lo, hi = clseries.ci95(r)
        body.append(
            f'<tr><td class="mt-rank">{r["rank"]}</td><td>{_who(site, by.get(r["model"], {"name": r["model"]}), r.get("new") and not _no_new(site))}</td>'
            f'<td class="orb-c"><div class="orb"><i class="orb-bar" style="width:{pc(r["elo"]):.2f}%"></i>'
            f'<i class="orb-ci" style="left:{pc(lo):.2f}%;width:{pc(hi) - pc(lo):.2f}%"></i>{clseries.orb_ck(site, r["model"], pc)}'
            f'<b class="orb-n" style="left:{pc(clseries.orb_ck_end(site, r["model"], hi)):.2f}%">{r["elo"]}</b></div></td>'
            f'<td class="or-k">{r["range"][0]}–{r["range"][1]}</td></tr>')
    return (f'<div class="mt-wrap"><table class="mt mt--home or-t or-t--bar"><thead><tr><th>#</th><th>AI agent</th>'
            f'<th class="orb-c"><span class="orb-ax">{ticks}</span></th><th>Rank range</th></tr></thead><tbody>{"".join(body)}</tbody></table></div>'
            f'<p class="rp-note">{len(d["rows"])} entrants, all confirmed · {E(d["protocol"])} · Bradley–Terry rating on the Elo scale. '
            f'Bars start at Elo 0 (the scale has no natural zero; differences between models are what counts); the line on each bar is the '
            f'95 % interval, the number is the rating. Rank range = the places the matches cannot yet rule out. Updated {E(d.get("updated", ""))}.{clseries.orb_ck_note(site)}</p>')


def n_entries(d: dict) -> str:
    """The number of entries in words (the fold's summary line)."""
    n = len(d.get("entries") or [])
    return ("no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten")[n] if n <= 10 else str(n)


def entries(site: Site, d: dict) -> str:
    rows = []
    for e in d.get("entries") or []:
        ms = "".join(f'<li><b class="or-{"w" if r == "W" else "l"}">{E(r)}</b> {E(sc)} v {E(model_name(o))}</li>' for o, sc, r in e["matches"])
        rows.append(f'<div class="or-e"><h4>{E(e["model"])} <small>joined {E(e["joined"])}{" · " + E(e["version"]) if e.get("version") else ""}</small></h4>'
                    f'<p><span class="kicker">Placement</span> {E(e["placement"])}</p><ul>{ms}</ul>'
                    f'<p class="or-c">Confirmed {E(e["confirmed"])}.</p>{f"<p class=or-c>{E(e['note'])}</p>" if e.get("note") else ""}</div>')
    how = "".join(f"<li>{E(x)}</li>" for x in d.get("how") or [])
    return (f'<details class="or-how"><summary>How a new model enters, and the {n_entries(d)} entries</summary>'
            f'<ol class="or-steps">{how}</ol><div class="or-es">{"".join(rows)}</div>'
            f'<p class="rp-note">{E(d.get("not_played", ""))} {E(d.get("versions", ""))}</p></details>')


def continual(site: Site, d: dict) -> str:
    c = d.get("continual") or {}
    if not c:
        return ""
    import clseries  # noqa: PLC0415
    if clseries.on(site) and d.get("sport") == "soccer_ssl":  # SITECL 12-02: the Leaderboard tab shows the run's board
        return ""
    plan = "".join(f"<li>{E(x)}</li>" for x in c.get("plan") or [])
    return (f'<div class="or-cont"><h3 class="lb-h3">{E(c["title"])} <span class="tag tag--pending">{E(c.get("status", ""))}</span></h3>'
            f'<p>{E(c.get("line", ""))}</p><ul>{plan}</ul><p class="rp-note">{E(c.get("machine", ""))}</p></div>')


def block(site: Site, d: dict, heading: bool = True) -> str:
    """The whole open-ranking block of one sport: lede, board, how to enter, Continual placeholder."""
    s = site.sport_by_id.get(d["sport"])
    link = f' <a class="link" href="{site.sport_url(s)}#records">{E(s["name"])} page →</a>' if s and heading else ""
    return (f'<p class="lb-line">{E(d.get("lede", ""))}{link}</p>{table(site, d)}{entries(site, d)}{continual(site, d)}')


def home_section(site: Site) -> str:
    out = []
    for d in boards(site):
        out.append(f"""
<section class="pg pgr2 pglb" data-inview id="open-ranking" data-snav="Open ranking">
  <div class="wrap">
    <header class="ch-head ch-head--k"><h2>{E(d["title"])}</h2>
      <p class="lbx-def">Open entry · {len(d["rows"])} entrants · Episodic Learning, a fresh workspace every match</p></header>
    {block(site, d)}
  </div>
</section>""")
    return "".join(out)
