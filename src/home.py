"""Home: broadcast-grade, one idea per screen. Story sections are reused by The Match and Competitions."""
from __future__ import annotations

import json
import re

from layout import E, Site, icon, ink_on, model_logo, model_name, page, short_name, jump_link
import medals
import paperfig
import paperfigs
import findings
import platpage
import hero3

# ---------------------------------------------------------------- helpers


def clip_index(site: Site) -> dict:
    """clip id -> {sport, web, hd, poster} for every clip in sports.json."""
    out = {}
    for s in site.sports:
        for c in s["clips"]:
            out[c["id"]] = {"id": c["id"], "sport": s, "web": site.murl(c["web_720p"]["url"]),
                            "hd": site.murl(c["master_1440p"]["url"]), "poster": site.murl(c["poster"]["url"])}
    return out


def tick_ms(s: dict) -> str | None:
    """'every 20 ms' / '100 Hz' in the control line -> '20 ms'."""
    c = s.get("control") or ""
    m = re.search(r"every (\d+) ms", c)
    if m:
        return f"{m.group(1)} ms"
    m = re.search(r"(\d+) Hz", c)
    return f"{1000 // int(m.group(1))} ms" if m else None


def vid(c: dict, cls: str = "", extra: str = "", hd: bool = False) -> str:
    """A lazy, muted, looping video; site.js sets the source (HD on large screens when hd) near the viewport."""
    hd_attr = f' data-hd="{E(c["hd"])}"' if hd and c.get("hd") else ""
    return (f'<video class="{cls}" muted loop playsinline preload="none" poster="{E(c["poster"])}" '
            f'data-lazy data-web="{E(c["web"])}"{hd_attr} {extra}></video>')


# ---------------------------------------------------------------- sections


def hero_poster(site: Site, cid: str, t: str = "") -> str | None:
    """The hero's still for a clip: its exact first shown frame (tools/hero_posters.py), so the still and the playing
    video are the same picture when playback starts; None when it has not been made."""
    return site.murl(f"/eo/img/hero/{cid}@{t}.jpg" if t else f"/eo/img/hero/{cid}.jpg")


def hero(site: Site, clips: dict) -> str:
    seq = []
    for h in site.media["home_hero_sequence"]:
        c = clips.get(h["id"])
        if c:
            seq.append({"id": c["id"], "web": c["web"], "hd": c["hd"], "poster": hero_poster(site, c["id"]) or c["poster"],
                        "sport": c["sport"]["id"], "name": c["sport"]["name"]})
    first = seq[0]
    channels = "".join(
        f'<button class="ch{" is-on" if k == 0 else ""}" type="button" data-ch="{k}" aria-label="{E(c["name"])}" '
        f'data-name="{E(c["name"])}">{icon(c["sport"])}<i></i></button>' for k, c in enumerate(seq))
    return f"""
<link rel="preload" as="image" href="{E(first['poster'])}" fetchpriority="high">
<div class="h2o-media"><div class="h2o-media-in">
  <video class="h2o-v is-on" muted playsinline preload="auto" poster="{E(first['poster'])}"></video>
  <video class="h2o-v" muted playsinline preload="none"></video>
  <div class="h2o-shade"></div>
</div></div>
<section class="h2o">
  <div class="tele" aria-hidden="true"><b><span class="rec"></span>REPLAY</b><span data-t-name>{E(first['name'].upper())}</span><span data-t-clock>00:00.00</span></div>
  <div class="h2o-bottom wrap">
    <h1 class="wordmark" data-fit><span class="fit-inner"><span class="wl">Embodied</span> <span class="wl">Olympics</span></span></h1>
    <div class="h2o-row">
      <div class="h2o-cta">
        <p class="h2o-tag h2o-head">{E(site.cfg['tagline'])}</p>
        {hero_actions(site)}
      </div>
      <div class="channels" role="group" aria-label="Switch sport">{channels}</div>
    </div>

  </div>
</section>
<script type="application/json" data-hero2-clips>{json.dumps(seq)}</script>{film_player(site)}"""


def reel(site: Site, clips: dict, rows: int = 2) -> str:
    """Two rows of match stills drifting in opposite directions (plain strip: no labels); hover pauses the row and plays that clip."""
    def tile(s, poster, web):
        v = f'<video muted loop playsinline preload="none" data-hover-src="{E(web)}"></video>' if web else ""
        return (f'<a class="rl-t" href="{site.sport_url(s)}" data-hover tabindex="-1">'
                f'<img src="{E(poster)}" alt="" loading="lazy">{v}{icon(s["id"], "pic rl-pic")}'
                f'<span class="rl-name">{E(s["name"])}</span></a>')
    row1, row2 = [], []
    for k, s in enumerate(site.sports):
        c = s["clips"][0] if s["clips"] else None
        poster = site.murl(c["poster"]["url"]) if c else site.murl(s["thumb"]["url"])
        web = site.murl(c["web_720p"]["url"]) if c else None
        (row1 if rows == 1 or k % 2 == 0 else row2).append(tile(s, poster, web))
    tracks = "".join(f'<div class="rl-row rl-row--{d}"><div class="rl-track">{"".join(r) * 2}</div></div>'
                     for d, r in (("l", row1), ("r", row2)) if r)
    return f'<section class="reel" aria-label="The sports in motion">{tracks}</section>'


# ---------------------------------------------------------------- the sports wall (SPORTWALL 12-01, variants for Chi)
# site.json sport_wall (EO_SPORT_WALL): "" = off (today's home), "hero" = the wall is the first screen (A), "under" = a
# section directly under today's hero (B). Every tile plays that sport's full head clip at the site's web quality
# (assets/media/eo/media/<clip>.mp4, 1280x720, the same file the sport page and the 18-sport grid play); no cut, no
# re-encode. home.js loads and plays only the tiles on screen (see "sports wall" there).
WALL_ROWS = [  # three rows, neighbours from different kinds of body; the phone layout folds them into two rows
    ["soccer_hsl", "badminton", "racing", "beachvolleyball", "drone", "billiards"],
    ["basketball", "tennis", "stuntcar", "soccer_ssl", "sprint", "curling"],
    ["soccer_hsl_team", "tabletennis", "amfootball", "hurdles", "baseball", "javelin"],
]


def wall_copy(site: Site) -> dict:
    """The wall's headline and sub-line: site.json sport_wall_copy (a list of options; EO_SPORT_WALL_COPY picks one, 1-based)."""
    import os  # noqa: PLC0415
    opts = site.cfg.get("sport_wall_copy") or [{"h": "18 sports in real-time physics", "p": ""}]
    k = int(os.environ.get("EO_SPORT_WALL_COPY") or 1) - 1
    return opts[max(0, min(k, len(opts) - 1))]


def wall_mode(site: Site) -> str:
    import os  # noqa: PLC0415
    v = (os.environ.get("EO_SPORT_WALL", site.cfg.get("sport_wall") or "") or "").strip().lower()
    return v if v in ("hero", "under", "pitch", "lanes", "window", "board", "flat", "floor") else ""


def wall_tile_media(site: Site, s: dict) -> tuple:
    """(video url, poster url, clip id) for a sport's tile: its head clip (sports.json clips[0], the newest render per the
    slot table); without one (American Football) the existing match loop of media.json sport_loops; else the still."""
    if s["clips"]:
        c = s["clips"][0]
        return site.murl(c["web_720p"]["url"]), site.murl(c["poster"]["url"]), c["id"]
    lp = (site.media.get("sport_loops") or {}).get(s["id"])
    if lp:
        return site.murl(lp["web"]["url"]), site.murl(lp["poster"]["url"]), "loop:" + s["id"]
    return None, site.murl(s["thumb"]["url"]), "still:" + s["id"]


def sport_wall_rows(site: Site) -> str:
    fm = {f["id"]: f for f in site.cfg["formats"]}
    fmt_of = {sid: k for k in fm for sid in fm[k]["sports"]}
    placed = [x for r in WALL_ROWS for x in r]
    rows = [[x for x in r if x in site.sport_by_id] for r in WALL_ROWS]
    rows[-1] += [x for x in site.sport_by_id if x not in placed]  # a sport added later still shows

    def tile(sid: str, dup: bool, eager: bool) -> str:
        s = site.sport_by_id[sid]
        web, poster, cid = wall_tile_media(site, s)
        f = fmt_of.get(sid, "")
        v = (f'<video muted loop playsinline preload="none" disablepictureinpicture data-sw-src="{E(web)}" '
             f'aria-hidden="true" tabindex="-1"></video>') if web else ""
        a11y = ' aria-hidden="true" tabindex="-1"' if dup else f' aria-label="{E(s["name"])}"'
        return (f'<a class="sw-t" href="{site.sport_url(s)}"{a11y} data-sw-clip="{E(cid)}">'
                f'<img src="{E(poster)}" alt="" width="1280" height="720" decoding="async"{"" if eager else " loading=lazy"}>{v}'
                f'<span class="sw-cap">{fmt_mark(f, "fm sw-fm") if f else ""}<span class="sw-name">{E(s["name"])}</span></span></a>')

    out = []
    for k, r in enumerate(rows):
        one = "".join(tile(x, False, True) for x in r)
        two = "".join(tile(x, True, False) for x in r)
        out.append(f'<div class="sw-row sw-row--{k + 1} sw-row--{"l" if k % 2 == 0 else "r"}">'
                   f'<div class="sw-track">{one}{two}</div></div>')
    return "".join(out)


def sport_wall_section(site: Site) -> str:
    """Variant B: a section under today's hero: kicker, headline, sub-line, then the moving wall."""
    c = wall_copy(site)
    return f"""
<section class="pg sw sw--under" id="sports-wall" data-sw aria-labelledby="sw-h">
  <div class="wrap sw-head">
    <div class="sw-head-txt"><span class="kicker">The sports</span><h2 class="sw-h" id="sw-h">{E(c['h'])}</h2>
    {f'<p class="sw-p">{E(c["p"])}</p>' if c.get('p') else ''}</div>
    <a class="link sw-all" href="{site.url('sports/')}">All sports <span class="arr">→</span></a>
  </div>
  <div class="sw-wall" role="group" aria-label="The {len(site.sports)} sports: select one to open its page">{sport_wall_rows(site)}</div>
</section>"""


def sport_wall_hero(site: Site) -> str:
    """Variant A: the first screen. The wordmark, tagline and entry row on top (today's hero text), the wall's headline
    as the line under them, then the moving wall to the bottom of the screen."""
    c = wall_copy(site)
    return f"""
<section class="sw sw--hero" id="top" data-sw aria-labelledby="sw-wm">
  <div class="wrap sw-hero-top">
    <h1 class="wordmark" id="sw-wm" data-fit><span class="fit-inner"><span class="wl">Embodied</span> <span class="wl">Olympics</span></span></h1>
    <div class="h2o-row sw-hero-row">
      <div class="h2o-cta">
        <p class="h2o-tag h2o-head">{E(site.cfg['tagline'])}</p>
        {hero_actions(site)}
      </div>
      <p class="sw-hero-line"><strong>{E(c['h'])}</strong>{f'<span>{E(c["p"])}</span>' if c.get('p') else ''}</p>
    </div>
  </div>
  <div class="sw-wall" role="group" aria-label="The {len(site.sports)} sports: select one to open its page">{sport_wall_rows(site)}</div>
</section>{film_player(site)}"""


GLANCE_IC = {  # 24x24 line icons, stroke = currentColor (original drawings)
    "sports": "".join(f'<rect x="{x}" y="{y}" width="4.6" height="4.6" rx="1.2"/>' for y in (3.2, 9.7, 16.2) for x in (3.2, 9.7, 16.2)),
    "time": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4.5l3 2M9.5 2.5h5"/>',
    "limits": '<path d="M2.6 18a9.4 9.4 0 0 1 18.8 0"/><path d="M12 18l4.5-6.3"/><circle cx="12" cy="18" r="1.4"/><path d="M5.5 18h13" opacity=".45"/>',
    "control": '<circle cx="5" cy="18.5" r="2.4"/><circle cx="11.5" cy="9.5" r="2.4"/><circle cx="19.5" cy="6.5" r="2.2"/>'
               '<path d="M6.4 16.5l3.7-5M13.8 8.7l3.5-1.4"/><path d="M3 22h18" opacity=".45"/>',
    "sees": '<rect x="3" y="7" width="18" height="12" rx="2"/><circle cx="12" cy="13" r="3.3"/><path d="M8.5 7l1.5-2.5h4L15.5 7"/>',
    "rules": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8.5 8h7M8.5 12h7M8.5 16h4.5"/>',
}
GLANCE_IC_ALT = {  # alternatives shown on the preview's /fact-icons/ page
    "sports": '<circle cx="12" cy="15" r="5.5"/><path d="M8.5 3.5 12 9.5l3.5-6M12 12.5v5"/>',
    "time": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5h4"/>',
    "limits": '<circle cx="9" cy="15" r="2.6"/><path d="M11 13.3l7-6.3"/><path d="M4.2 12.4a5.4 5.4 0 0 1 2.4-4.9" stroke-dasharray="1.6 1.8"/><path d="M5.6 6.2l2 2.2"/>',
    "control": '<circle cx="15" cy="12" r="3.6"/><circle cx="15" cy="12" r="0.9"/><path d="M3 12h7.4M8 9.4l2.6 2.6L8 14.6"/>',
    "sees": '<rect x="3.5" y="7" width="17" height="11" rx="2"/><circle cx="12" cy="12.5" r="3.2"/><path d="M8.5 7l1.4-2.2h4.2L15.5 7"/>',
    "rules": '<rect x="5.5" y="3.5" width="13" height="17" rx="2"/><path d="M9 8.5h6M9 12h6M9 15.5h4"/>',
}
# the five items (Chi 12-03: the four real/realistic items, then Low-level control; tiles show icon + label only, the line is the link's title): the same lines as the Platform page's Part 1 key points, each linked to its sub-section
GLANCE = [("time", "Real time", "The world runs on the wall clock and never waits."),
          ("limits", "Realistic robot limits", "Bodies keep the published limits of the real hardware: torque, speed and actuation delay."),
          ("sees", "Realistic sensors", "Programs see only through the robot's cameras and onboard sensors, slightly delayed. No ground-truth state."),
          ("rules", "Real sport rules", "Each sport follows its official rule book, adapted to the robots where needed."),
          ("control", "Low-level control", "Programs send the real robot's own low-level commands; no walking or balance controller is supplied.")]


# The paper's format marks (Table 1 event pictograms, figure_scripts/events/plot.py, and the teaser's group heads):
# solid balls, no hue: solo = one dark ball; duel = a dark and a light ball; team = two dark + two light; race = three
# balls graded light -> middle -> dark (a finishing order). Paper inks: dark #1F2328, middle #73787F, light #B9BDC2; the
# site uses them in the light theme and a mirrored set in the dark theme (css .fm-*).
FMT_ORDER = ("solo", "duel", "team", "race")
FMT_BALLS = {"solo": ("d",), "duel": ("d", "l"), "team": ("d", "d", "l", "l"), "race": ("l", "m", "d")}


def fmt_mark(fid: str, cls: str = "fm") -> str:
    """One format mark as a small inline SVG (balls 8 px apart, radius 3.6 in a 10 px row)."""
    balls = FMT_BALLS.get(fid, ())
    w = 10 * len(balls) - (0 if fid != "team" else 0)
    # team: a small gap between the two pairs, as in the paper's teaser
    xs, x = [], 5.0
    for i, _ in enumerate(balls):
        xs.append(x)
        x += 9.0 + (3.0 if fid == "team" and i == 1 else 0.0)
    w = xs[-1] + 5 if xs else 0
    circles = "".join(f'<circle cx="{cx:.1f}" cy="5" r="3.8" class="fm-{b}"/>' for cx, b in zip(xs, balls))
    return f'<svg class="{cls}" viewBox="0 0 {w:.0f} 10" width="{w:.0f}" height="10" aria-hidden="true">{circles}</svg>'


def wall_href(site: Site, s: dict) -> str:
    """Where a sport tile of the home wall leads (Chi 12-03): site.json wall_target "page" (default: the sport's own page)
    or "card" (the Sports page at that sport's card, id = the sport id)."""
    import os  # noqa: PLC0415
    v = os.environ.get("EO_WALL_TARGET", str(site.cfg.get("wall_target") or "page")).strip().lower()
    return f'{site.url("sports/")}#{s["id"]}' if v == "card" else site.sport_url(s)


def intro_grid(site: Site, clips: dict) -> str:
    """The intro's 18 sports: the live site's even 6 + 6 + 6 grid. Chi 11-26: no row headings; every tile carries the
    paper's format mark (one legend line next to "18 sports"), and the order runs duel sports, then the team sports from
    the end of row 1 through row 2 (baseball last), then solo and race. Hover: the sport's clip or still."""
    fm = {f["id"]: f for f in site.cfg["formats"]}
    fmt_of = {sid: k for k in fm for sid in fm[k]["sports"]}
    order = ["badminton", "tennis", "tabletennis", "curling", "billiards", "soccer_hsl",
             "soccer_hsl_team", "soccer_ssl", "beachvolleyball", "basketball", "amfootball", "baseball",
             "sprint", "hurdles", "javelin", "stuntcar", "drone", "racing"]
    order = [x for x in order if x in site.sport_by_id] + [x for x in site.sport_by_id if x not in order]

    import os  # noqa: PLC0415
    # site.json intro_grid_look (EO_IG_LOOK): "" = line pictograms (clip on hover), "photo" = a simulation picture per tile
    photo = os.environ.get("EO_IG_LOOK", str(site.cfg.get("intro_grid_look") or "")).strip().lower() == "photo"

    def tile(sid):
        s = site.sport_by_id[sid]
        c = clips.get(s["clips"][0]["id"]) if s["clips"] else None
        f = fmt_of.get(sid, "")
        fname = fm[f]["name"] if f in fm else ""
        # big line icon by default; on hover the sport's clip (loaded on first hover by site.js) or, without a clip, its still
        media = (f'<video muted loop playsinline preload="none" data-hover-src="{E(c["web"])}" poster="{E(c["poster"])}"></video>' if c
                 else f'<img src="{E(site.murl(s["thumb"]["url"]))}" alt="" loading="lazy">')
        lab = f'{s["name"]} · {fname}' if fname else s["name"]
        if photo:  # simulation picture as the tile's default face; the clip still plays on hover
            still = E(c["poster"]) if c else E(site.murl(s["thumb"]["url"]))
            return (f'<a class="ig-t ig-t--ic ig-t--photo{"" if c else " ig-t--still"}" href="{wall_href(site, s)}" data-hover aria-label="{E(lab)}" title="{E(lab)}">'
                    f'<img class="ig-still" src="{still}" alt="" loading="lazy"><span class="ig-media">{media}</span>'
                    f'{fmt_mark(f, "fm ig-fm") if f else ""}<span class="ig-name">{E(s["name"])}</span></a>')
        return (f'<a class="ig-t ig-t--ic{"" if c else " ig-t--still"}" href="{wall_href(site, s)}" data-hover aria-label="{E(lab)}" title="{E(lab)}">'
                f'<span class="ig-media">{media}</span>{fmt_mark(f, "fm ig-fm") if f else ""}'
                f'{icon(s["id"], "pic ig-pic")}<span class="ig-name">{E(s["name"])}</span></a>')

    # Chi 12-03: the label links to the Sports page, each format mark to its group there
    legend = "".join(f'<a class="fm-key" href="{site.url("sports/")}#{k}">{fmt_mark(k)}{E(fm[k]["name"])}</a>' for k in FMT_ORDER if k in fm)
    head = (f'<span class="ig-h ig-h--key" style="grid-column:1/-1">{jump_link(site.url("sports/"), f"{len(order)} sports", "ig-all")}'
            f'<span class="fm-legend" aria-label="Format marks">{legend}</span></span>')
    return f'<div class="wrap ig ig--tags">{head}{"".join(tile(x) for x in order)}</div>'


def body_short(s: dict) -> str:
    """'Unitree G1 humanoid (29 joints), ...' -> 'Unitree G1 humanoid' (the robot body, for the sports row)."""
    t = re.split(r"\s*[(:;,]\s*", s.get("body") or "")[0]
    return re.sub(r"^Original\s+", "", t).strip()


def sport_loops(site: Site) -> str:
    """The intro's 18 sports as one horizontal row of real match footage: a short muted loop per sport (media.json sport_loops,
    cut from that match's highlight reel), grouped by format. site.js loads and plays only the cards on screen; the poster
    shows until then (and always with reduced motion or Save-Data). Each card links to its sport page."""
    loops = site.media.get("sport_loops") or {}
    fm = {f["id"]: f for f in site.cfg["formats"]}
    order = [(k, [x for x in fm[k]["sports"] if x in site.sport_by_id]) for k in ("duel", "team", "solo", "race")]
    cards, chips = [], []
    for k, ids in order:
        chips.append(f'<button type="button" class="spr-chip" data-sr-go="{k}">{E(fm[k]["name"])} <b>{len(ids)}</b></button>')
        for n, sid in enumerate(ids):
            s, lp = site.sport_by_id[sid], loops.get(sid)
            if lp:
                media = (f'<video muted loop playsinline autoplay preload="none" poster="{E(site.murl(lp["poster"]["url"]))}" '
                         f'data-loop="{E(site.murl(lp["web"]["url"]))}" aria-hidden="true"></video>')
            else:
                media = f'<img src="{E(site.murl(s["thumb"]["url"]))}" alt="" loading="lazy">'
            cards.append(f'<a class="spr-card" href="{site.sport_url(s)}"{f" data-sr-fmt={k}" if n == 0 else ""}>'
                         f'<span class="spr-media">{media}</span><span class="spr-fmt">{E(fm[k]["name"])}</span>'
                         f'<span class="spr-txt"><strong>{E(s["name"])}</strong><span>{E(body_short(s))}</span></span></a>')
    nav = ('<span class="spr-nav"><button type="button" class="spr-arr" data-sr-step="-1" aria-label="Previous sports">←</button>'
           '<button type="button" class="spr-arr" data-sr-step="1" aria-label="More sports">→</button></span>')
    return f"""<div class="spr" data-sr>
    <div class="wrap spr-head"><span class="spr-total">{len(site.sports)} sports</span><span class="spr-chips">{"".join(chips)}</span>{nav}</div>
    <div class="spr-track" data-sr-track tabindex="0" aria-label="The {len(site.sports)} sports: real match footage">{"".join(cards)}</div>
    <p class="wrap note spr-note">Match footage from Season 1</p>
  </div>"""


def intro_icons(site: Site) -> str:
    """Variant of the intro's sport strip: the 18 sport pictograms, grouped by the four formats."""
    groups = []
    for f in site.cfg["formats"]:
        ss = [site.sport_by_id[x] for x in f["sports"] if x in site.sport_by_id]
        ics = "".join(f'<a class="ii-s" href="{site.sport_url(s)}" title="{E(s["name"])}">{icon(s["id"])}<span>{E(s["name"])}</span></a>' for s in ss)
        groups.append(f'<div class="ii-g"><span class="ii-h">{E(f["name"])} <b>{len(ss)}</b></span><div class="ii-row">{ics}</div></div>')
    return f'<div class="wrap ii"><span class="ii-total">{len(site.sports)} sports</span>{"".join(groups)}</div>'


def page2(site: Site, clips: dict, intro: str = "strip") -> str:
    """Screen 2: what Embodied Olympics is, a thin strip of all 18 sports, and the benchmark at a glance."""
    c = site.cfg
    import os  # noqa: PLC0415
    cue = (os.environ.get("EO_GLANCE_CUE") or c.get("glance_cue") or "end").strip().lower()

    def glance_item(k, t, l):
        """11-27 (Chi): the first three jump to their Platform section, 18 Sports to the Sports page; the whole item is
        the link (hover tint, title underlined on hover, focus ring). site.json glance_cue (EO_GLANCE_CUE): "none" (A,
        no arrow) | "start" (B, a small arrow before the icon) | "end" (C, an arrow after the title)."""
        href = site.url("sports/") if k == "sports" else platpage.anchor(site, k)
        go = '<i class="gl-go" aria-hidden="true">→</i>' if href else ""
        inner = (f'{go if cue == "start" else ""}<svg class="gl-ic gl-ic--{k}" viewBox="0 0 24 24" aria-hidden="true">{GLANCE_IC[k]}</svg>'
                 f'<strong><u>{E(t)}</u>{go if cue == "end" else ""}</strong><span class="sr-only">{E(l)}</span>')
        if href:
            inner = f'<a class="gl-a gl-a--{E(cue)}" href="{href}" title="{E(l)}">{inner}</a>'
        return f'<li class="gl-m{" gl-m--a" if href else ""}" data-inview>{inner}</li>'
    mods = "".join(glance_item(k, t, l) for k, t, l in GLANCE)
    # 11-26: items sized to their content, spread across the column with a divider centred in each gap
    mods = '<li class="gl-sep" role="presentation" aria-hidden="true"></li>'.join(re.findall(r'<li class="gl-m[" ].*?</li>', mods))
    strip = sport_loops(site) if intro == "loops" else intro_grid(site, clips)  # "loops": real match footage row (off for now)
    return f"""
<section class="pg pg2" id="about">
  <div class="wrap pg2-def pg2-def--{news_layout(site)}">
    <span class="kicker pg2-k">{E(c['definition_label'])}</span>
    <h2 class="pg2-h">{E(c['definition'])}</h2>
    <p class="pg2-p">{E(c['definition_line'])}</p>
    {"" if news_layout(site).startswith("s") else whats_new(site, "about")}
  </div>
  {news_strip(site)}
  {strip}
  <div class="wrap gl">
    <h3 class="gl-h">The Benchmark at a Glance</h3>
    <ul class="gl-row gl-row--{len(GLANCE)}">{mods}</ul>
  </div>
</section>"""


ARENA_LOOP = "tennis"  # the clip in the architecture figure's Competition Arena box


def news_place(site: Site) -> str:
    """What's new sits in section 02 (Chi 11-25, round 6)."""
    return "about"


def news_items(site: Site) -> list:
    """site.json news (newest first). EO_NEWS_TEST=1 adds dummy items, for a test build of the overflow only."""
    import os  # noqa: PLC0415
    items = list(site.cfg.get("news") or [])
    if os.environ.get("EO_NEWS_TEST"):
        items += [{"date": f"2026-10-{d:02d}", "text": f"Test item {k}: a dummy news line to show what happens with more items", "href": "sports/"}
                  for k, d in ((3, 30), (4, 20), (5, 10))]
    return items


def news_layout(site: Site) -> str:
    """"cols": heading + description left, What's new right; "h2row": What's new beside the heading, description full width;
    "s1" | "s2" | "s3": a full-width strip under the heading and description (news_strip)."""
    import os  # noqa: PLC0415
    return os.environ.get("EO_NEWS_LAYOUT") or site.cfg.get("news_layout", "cols")


def whats_new(site: Site, where: str) -> str:
    """site.json news, newest first, at most three dated one-line links."""
    allitems = news_items(site)
    items = allitems[:2]
    if not items:
        return ""
    li = "".join(news_li(site, n, title=True, short=True) for n in items)
    more = (f'<a class="wn-all" href="{site.url("news/")}">All news{f" ({len(allitems)})" if len(allitems) > 2 else ""} →</a>')
    return (f'<aside class="wn wn--{where}" aria-label="What&rsquo;s new"><div class="wn-top"><span class="wn-k">What&rsquo;s new</span>{more}</div>'
            f'<ul>{li}</ul></aside>')


MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def news_date(d: str) -> str:
    """2026-11-24 -> Nov 24, 2026."""
    y, m, dd = d.split("-")
    return f"{MONTHS[int(m) - 1]} {int(dd)}, {y}"


def _nb_arrow(text: str, arrow: str) -> str:
    """The last word and the arrow never part (Chi 12-03)."""
    head, _, last = text.rpartition(" ")
    return (E(head) + " " if head else "") + f'<span class="nowrap">{E(last)}<span class="ns-go" aria-hidden="true">&nbsp;{arrow}</span></span>'


def news_strip(site: Site) -> str:
    """What's new as a full-width strip under section 02's heading and description (site.json news_layout s1 | s2 | s3;
    stills 11-26, Chi picks one). s1: one line, the latest item; s2: the latest two side by side; s3: the latest three
    in turn (5 s each, paused on hover or focus, static with prefers-reduced-motion). Titles: the items' short titles."""
    v = news_layout(site)
    if v not in ("s1", "s2", "s3"):
        return ""
    allitems = news_items(site)
    items = allitems[:{"s1": 1, "s2": 2, "s3": 3}[v]]
    if not items:
        return ""

    def item(n: dict, cls: str = "ns-i") -> str:
        ext = n["href"].startswith("http")
        href = n["href"] if ext else site.url(n["href"])
        return (f'<li class="{cls}"><time datetime="{E(n["date"])}">{news_date(n["date"])}</time>'
                f'<a href="{E(href)}" title="{E(n["text"])}"{" target=_blank rel=noopener" if ext else ""}>'
                f'{_nb_arrow(n.get("short") or n["text"], "↗" if ext else "→")}</a></li>')

    more = jump_link(site.url("news/"), f'All news{f" ({len(allitems)})" if len(allitems) > 2 else ""}', "ns-all")
    li = "".join(item(n) for n in items)
    js = ""
    if v == "s3" and len(items) > 1:
        js = ("<script>(()=>{const s=document.querySelector('[data-ns-tick]');if(!s)return;const it=[...s.querySelectorAll('.ns-i')];"
              "const k=s.querySelector('[data-ns-n]');let i=0,t=null;const show=j=>{it.forEach((e,x)=>{e.classList.toggle('is-on',x===j);"
              "e.setAttribute('aria-hidden',x===j?'false':'true');e.querySelector('a').tabIndex=x===j?0:-1});if(k)k.textContent=(j+1)+' / '+it.length};"
              "show(0);if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;"
              "const go=()=>{stop();t=setInterval(()=>{if(!document.hidden){i=(i+1)%it.length;show(i)}},5000)},stop=()=>{clearInterval(t);t=null};"
              "s.addEventListener('mouseenter',stop);s.addEventListener('mouseleave',go);s.addEventListener('focusin',stop);s.addEventListener('focusout',go);go()})();</script>")
        li += ""
        count = f'<span class="ns-n" data-ns-n aria-hidden="true">1 / {len(items)}</span>'
    else:
        count = ""
    tick = ' data-ns-tick' if js else ""
    return (f'<div class="wrap"><div class="ns ns--{v}"{tick} role="region" aria-label="What&rsquo;s new"><span class="ns-k">What&rsquo;s new</span>'
            f'<ul class="ns-list">{li}</ul>{count}{more}</div></div>{js}')


def news_li(site: Site, n: dict, title: bool = False, short: bool = False) -> str:
    """One item; short=True (the home block) uses the item's optional "short" title, /news/ the full one."""
    ext = n["href"].startswith("http")
    href = n["href"] if ext else site.url(n["href"])
    t = f' title="{E(n["text"])}"' if title else ""
    return (f'<li><time datetime="{E(n["date"])}">{E(n["date"])}</time><a href="{E(href)}"{t}'
            f'{" target=_blank rel=noopener" if ext else ""}>{E(n.get("short") if short and n.get("short") else n["text"])}{" ↗" if ext else ""}</a>'
            + (f'<p class="news-body">{E(n["body"])}</p>' if n.get("body") and not short else "") + '</li>')


def news_page(site: Site):
    """/news/: every item, newest first (the home block shows the latest two)."""
    li = "".join(news_li(site, n) for n in news_items(site))
    body = (f'<section class="phead"><div class="wrap"><h1 class="display">News</h1></div></section>'
            f'<section class="band" style="padding-top:0"><div class="wrap"><ul class="news-list">{li}</ul></div></section>')
    return "news/", page(site, path="news/", title="News", body=body)


def hero_actions(site: Site) -> str:
    """The hero's entry row (Chi 11-25): Leaderboard, then arXiv, Code and Dataset, each set in site.json hero_links:
    "hidden" | "soon" (named, not linked) | "link" (needs the address in site.json links)."""
    out = f'<a class="btn btn--light" href="{site.url("leaderboard/")}">Leaderboard →</a>'
    links, states = site.cfg.get("links") or {}, site.cfg.get("hero_links") or {}
    for key, label in (("paper", "arXiv"), ("code", "Code")):
        st, href = states.get(key, "hidden"), links.get(key)
        if st == "link" and href:
            out += f'<a class="btn btn--ghost" href="{E(href)}" target="_blank" rel="noopener">{label} <span class="ext">↗</span></a>'
        elif st == "soon":
            out += f'<span class="btn btn--ghost is-soon" aria-disabled="true">{label} · coming soon</span>'
    if film_on(site):
        out += '<button type="button" class="btn btn--ghost" data-film-open><span class="play"></span>Film</button>'
    return out


def film_cfg(site: Site) -> dict:
    """site.json film: {show, src, poster}. src / poster = paths under assets/media (/release/film/eo-film.mp4 and .jpg)
    or https URLs. EO_FILM_SRC / EO_FILM_POSTER / EO_FILM_SHOW=1 set them for a test build."""
    import os  # noqa: PLC0415
    f = dict(site.cfg.get("film") or {})
    if os.environ.get("EO_FILM_SRC"):
        f["src"], f["poster"] = os.environ["EO_FILM_SRC"], os.environ.get("EO_FILM_POSTER")
    if os.environ.get("EO_FILM_SHOW"):
        f["show"] = os.environ["EO_FILM_SHOW"] == "1"
    if os.environ.get("EO_FILM_SRC720"):
        f["src720"] = os.environ["EO_FILM_SRC720"]
    return f


def film_on(site: Site) -> bool:
    """The hero's Film entry and its player appear only with film.show = true and the file in place."""
    f = film_cfg(site)
    return bool(f.get("show") and f.get("src") and (f["src"].startswith("http") or site.murl(f["src"])))


def film_player(site: Site) -> str:
    """The promo film in an on-page player (a modal over the page), loaded only when opened."""
    if not film_on(site):
        return ""
    f = film_cfg(site)
    src = f["src"] if f["src"].startswith("http") else site.murl(f["src"])
    poster = (f["poster"] if f["poster"].startswith("http") else site.murl(f["poster"])) if f.get("poster") else ""
    s720 = f.get("src720") or ""
    s720 = s720 if s720.startswith("http") else (site.murl(s720) or "") if s720 else ""
    # VIDPERF N6: the 720p rung on phones and on links measured below 5 Mbit/s (the hero's estimate, EO_BW); the poster
    # loads only when the film opens
    return f"""
<dialog class="film" data-film aria-label="Embodied Olympics film">
  <button type="button" class="film-x" data-film-close aria-label="Close">×</button>
  <video class="film-v" controls playsinline preload="none" data-src="{E(src)}"{f' data-src720="{E(s720)}"' if s720 else ""}{f' data-poster="{E(poster)}"' if poster else ""}></video>
</dialog>
<script>(()=>{{const d=document.querySelector('[data-film]'),v=d&&d.querySelector('video'),os=document.querySelectorAll('[data-film-open]');if(!d||!os.length)return;
const pick=()=>{{const bw=window.EO_BW||0,low=innerWidth<700||(bw>0&&bw<5);return low&&v.dataset.src720?v.dataset.src720:v.dataset.src;}};
os.forEach(o=>o.addEventListener('click',()=>{{if(!v.poster&&v.dataset.poster)v.poster=v.dataset.poster;if(!v.src)v.src=pick();d.showModal();v.play().catch(()=>{{}});}}));
const close=()=>{{v.pause();d.close();}};d.querySelector('[data-film-close]').addEventListener('click',close);
d.addEventListener('click',e=>{{if(e.target===d)close();}});d.addEventListener('close',()=>v.pause());}})();</script>"""


def physloop_svg_only(site: Site) -> str:
    """The abstract architecture diagram alone (for the How it works page)."""
    m = re.search(r'<div class="pl-fig">.*?<p class="note pl-note">.*?</p></div>', physloop(site), re.S)
    return m.group(0) if m else ""


def physloop(site: Site, arena_mode: str = "figures") -> str:
    seat = {"agent": "Agent {}", "seat": "Seat of agent {}"}.get(paperfig.seat_labels(site), "System {}")
    """Agent–environment architecture. Each side: a workspace in which the agent builds and deploys a system; the system
    (its programs) observes and acts in the shared competition arena; the workspace also runs its own practice arena.
    Wording checked against the official run's seat instructions (handoff/webv3_1108.md, fact correction)."""
    W = 1200

    def side(left, label):
        X = (lambda x: x) if left else (lambda x: W - x)  # mirror x positions
        R = (lambda x, w: x) if left else (lambda x, w: W - x - w)  # mirror a rect's left edge
        s = []
        # practice arena
        s.append(f'<g class="pl-prac"><rect x="{R(10, 240)}" y="10" width="240" height="100" rx="14"/>'
                 f'<text class="pl-t pl-t--s" x="{X(130)}" y="48">Practice Arena</text>'
                 f'<text class="pl-s" x="{X(130)}" y="74">Full copy of the match world</text>'
                 f'<text class="pl-s" x="{X(130)}" y="96">resettable · open throughout</text></g>')
        # workspace container with agent and system
        s.append(f'<g class="pl-ws pl-ws--{"a" if left else "b"}"><rect x="{R(10, 240)}" y="150" width="240" height="305" rx="16"/>'
                 f'<text class="pl-wsl" x="{X(26)}" y="174" text-anchor="{"start" if left else "end"}">{seat.format(label)}</text></g>')
        s.append(f'<g class="pl-agent"><rect x="{R(30, 200)}" y="186" width="200" height="74" rx="12"/>'
                 f'<text class="pl-t pl-t--s" x="{X(130)}" y="217">Agent</text>'
                 f'<text class="pl-s pl-s--a" x="{X(130)}" y="242">Model × Harness</text></g>')
        s.append(f'<g class="pl-sys"><rect x="{R(30, 200)}" y="318" width="200" height="104" rx="12"/>'
                 f'<text class="pl-t pl-t--s" x="{X(130)}" y="356">Workspace</text>'
                 f'<text class="pl-s" x="{X(130)}" y="388">programs · trained weights</text></g>')
        return "".join(s)
    flows = {  # id: (path, arrow head)
        "bA": ("M70 260 V318", "M64 310 L70 318 L76 310"), "bB": ("M1130 260 V318", "M1124 310 L1130 318 L1136 310"),
        "obsA": ("M480 350 H250", "M258 344 L250 350 L258 356"), "actA": ("M250 404 H480", "M472 398 L480 404 L472 410"),
        "obsB": ("M720 350 H950", "M942 344 L950 350 L942 356"), "actB": ("M950 404 H720", "M728 398 L720 404 L728 410"),
        "pA1": ("M122 110 V150", "M116 142 L122 150 L128 142"), "pA2": ("M138 150 V110", "M132 118 L138 110 L144 118"),
        "pB1": ("M1062 110 V150", "M1056 142 L1062 150 L1068 142"), "pB2": ("M1078 150 V110", "M1072 118 L1078 110 L1084 118"),
    }
    lines = "".join(f'<path id="pl-{k}" class="pl-flow" d="{d}"/><path class="pl-head" d="{h}"/>' for k, (d, h) in flows.items())
    # hidden until its motion starts: an SVG circle sits at the origin (0, 0) before a delayed animateMotion begins
    pulses = "".join(f'<circle class="pl-pulse" r="4.5" opacity="0"><set attributeName="opacity" to="1" begin="{b}s"/>'
                     f'<animateMotion dur="{d}s" begin="{b}s" repeatCount="indefinite"><mpath href="#pl-{k}"/></animateMotion></circle>'
                     for k, d, b in (("obsA", 3.2, 0), ("actA", 3.2, 1.6), ("obsB", 3.2, .8), ("actB", 3.2, 2.4),
))
    def io(cx):
        return (f'<text class="pl-io" x="{cx}" y="312">Camera images · robot state</text>'
                f'<text class="pl-ioh" x="{cx}" y="336">Observation</text>'
                f'<text class="pl-ioh" x="{cx}" y="432">Action</text>'
                f'<text class="pl-io" x="{cx}" y="454">Joint and motor commands</text>')
    build_lab = ('<text class="pl-bl" x="84" y="294">builds and deploys</text>'
                 '<text class="pl-bl" x="1116" y="294" text-anchor="end">builds and deploys</text>')
    # two line-drawn robots in the sports-icon style (48-unit icon box, scaled; stroke kept at icon weight), facing a ball
    # robot (local units, facing right): rounded head with a visor slit, rectangular torso, straight limbs with joints, flat feet
    joints = [(13, 17), (25, 17), (9, 24), (31, 23), (16, 30), (22, 30), (14, 39), (25, 39)]
    fig = ('<rect x="13" y="2" width="12" height="10" rx="2.6"/><path d="M18 7h5.5" class="pl-visor"/><path d="M19 12v2"/>'
           '<rect x="13" y="14" width="12" height="16" rx="2"/>'
           '<path d="M13 17 9 24 10 31M25 17 31 23 36 20M16 30 14 39 15 48M22 30 25 39 24 48M12 48h6M22 48h6"/>'
           + "".join(f'<circle cx="{x}" cy="{y}" r="1.35"/>' for x, y in joints))
    loop = (site.media.get("sport_loops") or {}).get(ARENA_LOOP)
    if arena_mode == "video" and loop:
        # real match footage in the arena box: the poster as an SVG image (also the no-JS view); site.js lays the looping
        # video under the transparent arena box and hides the poster once it plays. A shade keeps the labels readable.
        inner = (f'<clipPath id="pl-ac"><rect x="481" y="151" width="238" height="303" rx="17"/></clipPath>'
                 f'<image class="pl-apost" href="{E(site.murl(loop["poster"]["url"]))}" x="481" y="151" width="238" height="303" '
                 f'preserveAspectRatio="xMidYMid slice" clip-path="url(#pl-ac)"/>'
                 '<linearGradient id="pl-ag" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#08090B" stop-opacity=".82"/>'
                 '<stop offset=".34" stop-color="#08090B" stop-opacity=".1"/><stop offset="1" stop-color="#08090B" stop-opacity="0"/></linearGradient>'
                 '<rect class="pl-agrad" x="481" y="151" width="238" height="303" rx="17" fill="url(#pl-ag)"/>')
    elif arena_mode == "still":
        still = site.murl("/eo/img/poster/soccer_hsl_3v3.jpg")
        inner = (f'<clipPath id="pl-ac"><rect x="481" y="151" width="238" height="303" rx="17"/></clipPath>'
                 f'<image href="{E(still)}" x="481" y="151" width="238" height="303" preserveAspectRatio="xMidYMid slice" clip-path="url(#pl-ac)"/>'
                 f'<rect class="pl-ashade" x="481" y="151" width="238" height="303" rx="17"/>')
    else:
        inner = (f'<g class="pl-bot pl-bot--a" transform="translate(490 252) scale(2.55)">{fig}</g>'
                 f'<g class="pl-bot pl-bot--b" transform="translate(710 252) scale(-2.55 2.55)">{fig}</g>'
                 f'<circle class="pl-ball" cx="600" cy="370" r="6"/>')
    video = arena_mode == "video" and loop
    arena = (f'<g class="pl-arena{" pl-arena--v" if video else ""}"><rect x="480" y="150" width="240" height="305" rx="18"/>{inner}'
             f'<text class="pl-t" x="600" y="194">Competition Arena</text>'
             f'<text class="pl-s" x="600" y="220">Shared physical world</text>'
             + ('' if arena_mode in ("still", "video") else '<text class="pl-vs" x="600" y="330">vs</text>') + '</g>')
    svg = (f'<svg class="pl-svg" viewBox="0 0 {W} 468" role="img" aria-label="Each side is an agent and its workspace, the programs and trained weights it builds and deploys; '
           f'its programs observe and act in a shared competition arena; each side has its own practice arena">'
           f'{side(True, "A")}{side(False, "B")}{arena}{lines}{build_lab}{io(365)}{io(835)}<g class="pl-pulses">{pulses}</g></svg>')
    vtag = (f'<video class="pl-avid" muted loop playsinline autoplay preload="none" data-arena-vid data-loop="{E(site.murl(loop["web"]["url"]))}" '
            f'aria-hidden="true"></video>' if video else "")
    note = f'Schematic · footage: {E(site.sport_by_id[ARENA_LOOP]["name"])} final' if video else "Schematic"
    return f"""
<section class="chap pg pgl" data-inview id="architecture" data-snav="Architecture">
  <div class="wrap">
    <header class="pl-head-t ch-head"><span class="ch-n">02<i>/04</i></span><h2>Agent–Environment Architecture</h2>
      <p class="pl-lede">Agent systems interact with physical environments through observations and actions, learning in independent practice arenas and competing in a shared competition arena. Both agents get the same time and compute budget, including GPUs for training in most sports.</p></header>
    {arch_visual(site, f'<div class="pl-fig"><p class="pf-hint">Swipe to see the whole figure →</p><div class="pl-scroll">{vtag}{svg}</div><p class="note pl-note">{note}</p></div>')}
    {paperfig.arch_block(site)}{f'<p class="fw-ptr"><a class="link" href="{site.url("how-it-works/")}">How it works, in full: architecture, one match and the framework →</a></p>' if paperfig.choice(site, 2)[1] == "pc" else ""}{platpage.pointer(site, "arch")}
  </div>
</section>"""


ARCH_KEY = [("Practice Arena", "A full copy of the match world: resettable, open throughout, with a practice player."),
            ("Observation", "Camera images · robot state"), ("Action", "Joint and motor commands")]


def arch_visual(site: Site, diagram: str) -> str:
    """#architecture picture (site.json arch_fig, EO_ARCH_FIG; SITELAYOUT 11-26): "diagram" = the abstract diagram (today);
    "panel" = the One match figure's top panel (seat, arenas, real frames) in its place, with a short key;
    "both" = the diagram, smaller, with that panel under it as its real-footage companion."""
    import os  # noqa: PLC0415
    v = os.environ.get("EO_ARCH_FIG", site.cfg.get("arch_fig") or "diagram")
    if v not in ("panel", "both"):
        return diagram
    panel = f'<div class="ar-panel">{paperfig.fig3_part(site, "top")}</div>'
    if v == "panel":
        key = "".join(f'<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>' for a, b in ARCH_KEY)
        return f'<div class="ar-only">{panel}<dl class="ar-key">{key}</dl></div>'
    return (f'<div class="ar-both">{diagram}<p class="ar-lab">The same picture in a real match '
            f'(Humanoid Soccer · Team): one agent&rsquo;s side on the left, the shared arena in the middle</p>{panel}</div>')


def chap_head(n: str, title: str, line: str = "", total: str = "04") -> str:
    tot = f"<i>/{total}</i>" if total else ""
    return (f'<header class="ch-head"><span class="ch-n">{n}{tot}</span><h2>{title}</h2>'
            f'{f"<p>{line}</p>" if line else ""}</header>')


CAPS = [  # name, layer, media key (assets/media/eo/img/measure/<key>.jpg still = film frame, media/measure/<key>.mp4
    #           = that ability's film segment), what the clip shows (button label), still alt text, one line, skills (hover / dialog)
    ("Physical", "sys", "physical", "table tennis",
     "A humanoid's bat meets the ball inside the contact point its program predicted; the predicted path is dashed yellow.",
     "Perceive, predict, and act in the physical world.",
     ["State Estimation", "Prediction", "Execution", "Real-time Interaction"]),
    ("Competitive", "sys", "competitive", "wheeled soccer and badminton",
     "Wheeled soccer: the route of five passes and the shot that scores, drawn over the field.",
     "Compete through strategy and interaction.",
     ["Strategy", "Opponent Modeling", "Collaboration"]),
    ("Engineering", "build", "engineering", "stunt car",
     "Five versions of the agent's stunt-car program, v1 to v5, with the code lines it changed.",
     "Develop and validate effective systems.",
     ["Development", "Testing", "Debugging"]),
    ("Adaptive", "build", "adaptive", "American football",
     "American football: the agent's humanoids get back up after falling, ringed in white.",
     "Learn from feedback and improve continuously.",
     ["Feedback", "Continual Improvement"]),
]
# media per card key, literal so tools/fetch_media.py --check sees them: still (film frame), clip, clip poster
MEASURE_MEDIA = {
    "physical": ("/eo/img/measure/physical.jpg", "/eo/media/measure/physical.mp4", "/eo/media/measure/physical_poster.jpg"),
    "competitive": ("/eo/img/measure/competitive.jpg", "/eo/media/measure/competitive.mp4",
                    "/eo/media/measure/competitive_poster.jpg"),
    "engineering": ("/eo/img/measure/engineering.jpg", "/eo/media/measure/engineering.mp4",
                    "/eo/media/measure/engineering_poster.jpg"),
    "adaptive": ("/eo/img/measure/adaptive.jpg", "/eo/media/measure/adaptive.mp4", "/eo/media/measure/adaptive_poster.jpg"),
}
MEASURE_GROUPS = [("build", "How the Agent Builds It", ["Engineering", "Adaptive"]),
                  ("sys", "What the System Can Do", ["Physical", "Competitive"])]
MEASURE_FLOW = ("builds and deploys the system", "match results and replays feed back")


def measure(site: Site, clips: dict, variant: str = "a") -> str:
    """01 What we measure: four equal capabilities in two light groups, joined by a loop.
    A: 2 x 2 (agent group left, system group right) with the two flow arrows between the columns.
    B: one row of four, a thin bracket above each pair and the loop drawn under the row."""
    by = {c[0]: c for c in CAPS}

    def card(name):
        _, _, key, what, alt, line, subs = by[name]
        still, clip, poster = (site.murl(p) for p in MEASURE_MEDIA[key])
        img = f'<img src="{E(still)}" alt="{E(alt)}" loading="lazy">' if still else ""
        skills = "".join(f"<li>{E(s)}</li>" for s in subs)
        lid = f"mc-{key}-line"
        hd = site.murl(MEASURE_MEDIA[key][1].replace("/measure/", "/measure/hd/"))
        play = (f' data-mplay="{E(clip)}"' + (f' data-mplay-hd="{E(hd)}"' if hd and hd != clip else "") + f' data-poster="{E(poster or "")}"'
                f' data-title="{E(name)} · {E(what)}" data-skills="{E(" · ".join(subs))}" aria-haspopup="dialog"'
                f' aria-label="Play: {E(name)} — {E(what)}" aria-describedby="{lid}"') if clip else ""
        return (f'<button type="button" class="mc"{play}>'
                f'<span class="mc-img">{img}<ul class="mc-skills" aria-hidden="true">{skills}</ul></span>'
                f'<strong class="mc-name">{name}</strong><span class="mc-line" id="{lid}">{E(line)}</span></button>')
    fwd, back = MEASURE_FLOW
    if variant == "b":
        groups = "".join(f'<div class="mb-g"><span class="mb-br kicker">{E(g)}</span><div class="mb-cards">{card(n1)}{card(n2)}</div></div>'
                         for _, g, (n1, n2) in MEASURE_GROUPS)
        body = (f'<div class="mb">{groups}</div>'
                f'<div class="mb-loop" aria-label="Loop: the agent {fwd}; {back}">'
                f'<p class="mb-fwd"><span>{E(fwd)}</span></p><p class="mb-back"><span>{E(back)}</span></p>'
                f'<i class="flow-dot flow-dot--a"></i><i class="flow-dot flow-dot--b"></i></div>')
    else:
        (k1, g1, (a1, a2)), (k2, g2, (b1, b2)) = MEASURE_GROUPS
        import ring  # noqa: PLC0415
        if ring.choice(site) == "measure":  # R2: the teaser's agent loop between the two groups, in place of the two arrows
            mid = f'<div class="ma-ring">{ring.ring(site)}<p class="lc-rcap">The agent loop</p></div>'
        else:
            mid = (f'<div class="ma-arrow ma-fwd"><span class="ma-lab">{E(fwd)}</span><span class="ma-line"><i class="flow-dot flow-dot--a"></i></span></div>'
                   f'<div class="ma-arrow ma-back"><span class="ma-line"><i class="flow-dot flow-dot--b"></i></span><span class="ma-lab">{E(back)}</span></div>')
        body = f"""<div class="ma{" ma--ring" if ring.choice(site) == "measure" else ""}">
      <span class="kicker ma-tag ma-tag--l">{E(g1)}</span><span class="kicker ma-tag ma-tag--r">{E(g2)}</span>
      <div class="ma-c ma-l1">{card(a1)}</div><div class="ma-c ma-l2">{card(a2)}</div>
      <div class="ma-c ma-r1">{card(b1)}</div><div class="ma-c ma-r2">{card(b2)}</div>
      {mid}
    </div>"""
    return f"""
<section class="chap chap--m pg pg3 pg3--{variant}" data-inview id="measure" data-snav="What we measure">
  <div class="wrap">
    {chap_head('03', 'What we measure', 'We evaluate both the capabilities of the embodied system and the agent&rsquo;s ability to build and improve it.')}
    {body}
  </div>
  <dialog class="mv" data-mv aria-label="Film segment">
    <div class="mv-in">
      <header class="mv-h"><strong data-mv-title></strong><button type="button" class="mv-x" data-mv-close aria-label="Close">×</button></header>
      <video class="mv-v" controls playsinline preload="none" controlslist="nodownload" data-mv-video></video>
      <p class="mv-note"><span data-mv-skills></span><span class="mv-src">From the Embodied Olympics film</span></p>
    </div>
  </dialog>
</section>"""


MATCH_STEPS = [
    {"key": "prep", "kind": "prep", "label": "Prepare", "w": 24, "title": "Prepare", "v": 0, "score": None,
     "tag": "Practice arena · unscored", "agent": "Writes the controller and tests it in the practice arena.",
     "field": "Empty. The match has not started."},
    {"key": "play", "kind": "play", "label": "Play", "w": 26, "title": "Play", "v": 1, "score": [0, 1],
     "tag": "Official match · v1", "agent": "Watches through its robots’ cameras. It can keep coding.",
     "field": "v1 on the field. The clock runs at 1×."},
    {"key": "rev", "kind": "rev", "label": "Review", "w": 14, "title": "Review", "v": 1, "score": [0, 1],
     "tag": "Review window", "agent": "Replays the first half, finds what failed and patches it.",
     "field": "Paused for review."},
    {"key": "play2", "kind": "play", "label": "Play", "w": 26, "title": "Improve", "v": 2, "score": [2, 1],
     "tag": "Official match · v2", "agent": "Swaps in the new version and keeps watching.",
     "field": "v2 on the field."},
    {"key": "end", "kind": "end", "label": "Whistle", "w": 10, "title": "Final whistle", "v": 2, "score": [2, 1],
     "tag": "Full time", "agent": "Every version it fielded is saved for checkpoint evaluation.", "field": "Full time."},
]


def match_block(site: Site, clips: dict) -> str:
    """One match as a broadcast timeline: footage + "now" panel; a playhead runs Prepare -> Play -> Review -> Play."""
    c = clips.get("basketball_3x3") or next(iter(clips.values()))
    steps = MATCH_STEPS
    total = sum(s["w"] for s in steps)
    starts, acc = [], 0
    for s in steps:
        starts.append(acc / total * 100)
        acc += s["w"]
    segs = "".join(f'<button type="button" class="tl3-seg tl3-{s["kind"]}" style="flex:{s["w"]}" data-seg="{k}">'
                   f'<span class="tl3-bar"></span><span class="tl3-lab">{s["label"]}</span></button>' for k, s in enumerate(steps))
    marks = (f'<span class="tl3-mark" style="left:{starts[1]:.2f}%">v1</span>'
             f'<span class="tl3-mark" style="left:{starts[3]:.2f}%">v2</span>')
    s0 = steps[0]
    return f"""<div class="mt3" data-match data-phase="prep">
      <div class="mt3-top">
        <figure class="stage-vid">{vid(c, 'cover', 'data-autoplay')}
          <div class="ov ov-grid"></div>
          <div class="ov ov-tag"><span data-now-tag>{s0['tag']}</span></div>
          <div class="ov ov-bug"><span>HOME</span><b data-s0>0</b><b data-s1>0</b><span>AWAY</span></div>
          <div class="ov ov-ft"><strong>Full time</strong><span class="ov-ft-score">2 – 1</span>
            <span class="ov-saved"><i>v1 saved</i><i>v2 saved</i></span></div>
          <div class="ov ov-log" aria-hidden="true"><span>reset <b data-resets>#1</b></span><span>test <b data-tests>1/20</b> <em>✓</em></span></div>
          <div class="ov ov-live" aria-hidden="true"><i class="rec"></i>LIVE <b data-mclock>00:00</b></div>
          <div class="ov ov-rev" aria-hidden="true">
            <span class="ov-mark"><i></i><em>lost the ball</em></span>
            <span class="ov-diff"><b>controller.py</b><del>- pass(ball)</del><ins>+ dribble(ball, safe=True)</ins></span>
            <span class="ov-scrub"><i></i></span>
          </div>
          <div class="ov ov-swap" aria-hidden="true"><span>v1</span><b>→</b><span>v2</span></div>
        </figure>
        <div class="now">
          <span class="kicker">Now</span>
          <strong data-now-title>{s0['title']}</strong>
          <dl>
            <div><dt>The agent</dt><dd data-now-agent>{s0['agent']}</dd></div>
            <div><dt>The field</dt><dd data-now-field>{s0['field']}</dd></div>
          </dl>
          <div class="vers"><span data-v="1">v1</span><span data-v="2">v2</span></div>
        </div>
      </div>
      <div class="tl3">
        <button type="button" class="tl3-btn" data-match-btn aria-label="Pause"><span></span></button>
        <div class="tl3-track">{segs}{marks}<span class="tl3-head" aria-hidden="true"></span></div>
      </div>
      <p class="note tl3-note">Illustration</p>
      <script type="application/json" data-match-steps>{json.dumps(steps)}</script>
    </div>"""


def chap3(site: Site, clips: dict, n: str = "02", title: str = "Prepare. Play.<br>Review. Improve.",
          line: str = "") -> str:
    """The match timeline as a chapter of its own (The Match page)."""
    return f"""
<section class="chap chap--3" data-inview>
  <div class="wrap">
    {chap_head(n, title, line)}
    {match_block(site, clips)}
  </div>
</section>"""


def arenas() -> str:
    """Practice arena · agent workspace · competition arena: two separate worlds, joined only through the agent's work."""
    return """<figure class="three">
  <div class="th-box th-prac"><span class="kicker">Practice arena</span><strong>Open at all hours.<br>Resettable.<br>Never scored.</strong></div>
  <div class="th-wire"><span>change &amp; test →</span><span>← results</span></div>
  <div class="th-box th-ws"><span class="kicker">Agent workspace</span><strong>Code · weights · notes</strong></div>
  <div class="th-wire"><span>deploy →</span><span>← replay</span></div>
  <div class="th-box th-arena"><span class="kicker">Competition arena</span><strong>Real time.<br>Official opponents.<br>Scored.</strong></div>
</figure>"""


G2_STEPS = [  # checkpoint (re-test after every match), score share vs fixed opponents, newly shown capabilities, what changed
    ("Start", 0.18, ["walk"], "Its first program walks."),
    ("Match 1", 0.27, ["getup"], "Gets up after falls."),
    ("Match 2", 0.34, [], "Steadier: falls half as often."),
    ("Match 3", 0.45, ["vision"], "Finds the ball with its own camera."),
    ("Match 4", 0.53, ["react"], "Reacts to the ball in time."),
    ("Match 5", 0.61, ["pass"], "Passes to a teammate in space."),
]
G2_CAPS = {"walk": "Walking", "getup": "Get-up", "vision": "Vision", "react": "Reaction", "pass": "Passing"}


def growth2() -> str:
    """One season: match tiles with re-test checkpoints between them drive two sketched curves,
    the growth curve (score vs the same fixed opponents) and the capability growth curve (Voyager-style count of
    distinct capabilities). Illustration only (humanoid soccer); no data."""
    n = len(G2_STEPS)
    W, H, pad = 400, 200, 14
    X = lambda i: pad + i * (W - 2 * pad) / (n - 1)  # noqa: E731
    Y = lambda v: H - pad - v * (H - 2 * pad)  # noqa: E731
    pts = [(X(i), Y(v)) for i, (_, v, _, _) in enumerate(G2_STEPS)]
    line = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = line + f" L{pts[-1][0]:.1f},{H - pad} L{pts[0][0]:.1f},{H - pad} Z"
    axes = f'<path class="g2-axis" d="M{pad},{pad - 6} V{H - pad} H{W - pad + 6}"/>'
    chart = f"""<svg viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">{axes}
        <line class="g2-level" x1="{pad}" x2="{W - pad}" y1="{Y(.5):.1f}" y2="{Y(.5):.1f}"/>
        <path class="g2-ghost" d="{line}"/>
        <g class="g2-reveal"><path class="g2-area" d="{area}"/><path class="g2-line" d="{line}"/></g></svg>"""
    # capability growth: a step up for every capability the re-test shows for the first time
    total = len(G2_CAPS)
    counts, acc = [], 0
    for _, _, caps, _ in G2_STEPS:
        acc += len(caps)
        counts.append(acc)
    YC = lambda c: H - pad - c / total * (H - 2 * pad) * 0.92  # noqa: E731
    step = f"M{X(0):.1f},{YC(counts[0]):.1f}" + "".join(f" H{X(i):.1f} V{YC(c):.1f}" for i, c in enumerate(counts) if i)
    step_svg = f"""<svg viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">{axes}
        <path class="g2-ghost" d="{step}"/><g class="g2-reveal"><path class="g2-line" d="{step}"/></g></svg>"""
    caps = "".join(f'<span class="g2-cap" data-at="{i}" style="left:{X(i) / W * 100:.2f}%;top:{YC(counts[i]) / H * 100:.2f}%">'
                   f'<i></i><em>{G2_CAPS[k]}</em></span>'
                   for i, (_, _, ks, _) in enumerate(G2_STEPS) for k in ks)

    def tile(lab, done):
        short = "F" if lab == "Final" else "M" + lab.split()[-1]
        return (f'<button type="button" class="sw-m" data-done="{done}" data-g2-goto="{done}">'
                f'<b><span class="sw-full">{lab}</span><span class="sw-short">{short}</span></b></button>')

    def ck(i):
        return (f'<button type="button" class="sw-ck" data-g2-stop="{i}" aria-label="Checkpoint evaluation {i + 1}">'
                f'<i></i><span>Checkpoint evaluation</span></button>')
    more = '<span class="sw-more" aria-label="The season goes on">…</span>'
    labs = ["Match 1", "Match 2", "Match 3", "Match 4", "Match 5"]
    tiles = ck(0) + "".join(tile(l, i + 1) + ck(i + 1) for i, l in enumerate(labs)) + more
    data = [{"x": round(X(i) / W * 100, 2), "y": round(Y(v) / H * 100, 2), "cy": round(YC(counts[i]) / H * 100, 2),
             "score": v, "skills": counts[i], "event": ev} for i, (_, v, _, ev) in enumerate(G2_STEPS)]
    return f"""<figure class="g2" data-g2>
  <div class="g2-top"><div class="g2-ex">{icon("soccer_hsl", "pic")}<span><em>Example</em>Humanoid Soccer</span></div>
    <p class="g2-event" data-g2-event>{G2_STEPS[0][3]}</p></div>
  <div class="sw">
    <div class="sw-matches">{tiles}</div>
    <div class="sw-carry"><span class="sw-carry-line"><i></i></span></div>
    <div class="sw-foot"><span class="sw-carry-lab sw-chain">Code · Weights · Notes · Memory · Match videos <b>→ carried into every next match</b></span>
      <span class="sw-key">Each match starts in a fresh world.</span></div>
  </div>
  <div class="g2-panels">
    <div class="g2-p">
      <span class="kicker">Growth curve</span>
      <div class="g2-q"><strong>Getting stronger?</strong><span>Score share against the same fixed opponents at each checkpoint</span></div>
      <div class="g2-chart">{chart}<span class="g2-dot"></span><span class="g2-lv">level</span><span class="g2-xl">checkpoint</span></div>
    </div>
    <div class="g2-p g2-p--measured">
      <span class="kicker">Measured · Continual Learning</span>
      <div class="g2-q"><strong>Three of six agents improve</strong><span>Share of points against the same fixed opponents after each match of the season</span></div>
      <div class="g2-chart g2-chart--m">{paperfigs.season_mini()}</div>
    </div>
  </div>
  <p class="note g2-note">Left: a sketch. Right: the paper's measured season curves. Both come from checkpoint evaluations: frozen programs, no model calls.</p>
  <script type="application/json" data-g2-data>{json.dumps(data)}</script>
</figure>"""


def growth_panels(draw: bool = False) -> str:
    return growth2()


def match_timeline(show_bar: bool = True) -> str:
    """One match on a time axis: preparation, then play (world running) and review windows (world paused) alternating,
    then the end. Examples from the official run's seat instructions (handoff/webv3_1108.md, round 13)."""
    segs = [("prep", 15, "Preparation", "Develop · Test · Deploy"), ("play", 14, "Play", "world running"),
            ("rev", 8, "Review", "world paused"), ("play", 15, "Play", ""), ("rev", 8, "Review", ""),
            ("play", 11, "Play", ""), ("more", 4, "…", ""), ("end", 14, "Match end", "programs, match data and reviews saved")]
    bar = "".join(f'<div class="tl-seg tl-{k}" style="flex:{w}"><span class="tl-lab">{E(l)}</span><i class="tl-bar"></i>'
                  f'<span class="tl-sub">{E(s)}</span></div>' for k, w, l, s in segs)

    def strip(name, seq, note):
        cells = "".join(f'<i class="tl-m tl-m--{k}" style="flex:{w}"></i>' for k, w in seq)
        return (f'<div class="tl-ex"><strong>{E(name)}</strong><div class="tl-mini">{cells}</div>'
                f'<span>{E(note)}</span></div>')
    tt = [("play", 3), ("rev", 1)] * 9 + [("play", 3)]
    soc = [("play", 14), ("rev", 1.5), ("play", 9), ("rev", 4.5), ("play", 11), ("rev", 1.5), ("play", 8)]
    ex = (strip("Table tennis", tt, "a review after every point, up to 300 s")
          + strip("Humanoid soccer", soc, "a review after every goal, up to 120 s; at half time, up to 600 s"))
    top = (f'<div class="tl-main">{bar}<i class="tl-head" aria-hidden="true"></i></div>'
           '<div class="tl-key"><span><i class="tl-k tl-k--play"></i>world running</span><span><i class="tl-k tl-k--rev"></i>review window · world paused</span>'
           '<span class="tl-key-note">Play and review alternate; how often depends on the sport&rsquo;s rules.</span></div>') if show_bar else ""
    return f"""<div class="tl{"" if show_bar else " tl--rows"}" data-inview>
      {top}
      <div class="tl-exs">{ex}</div>
      <p class="tl-eng">In each review window the agent watches its opponent and the field, reflects on its own programs, and decides what to change before play resumes.</p>
    </div>"""


def match_screen(site: Site | None = None) -> str:
    import lifecycle  # noqa: PLC0415
    if site and lifecycle.choice(site) in ("steps", "full"):
        return lifecycle.section(site)
    return f"""
<section class="chap pg pgm" data-inview id="lifecycle" data-snav="One match">
  <div class="wrap">
    <header class="ch-head lc-head"><span class="ch-n">04<i>/04</i></span><h2>Agent Lifecycle &amp; Learning</h2>
      {'<div class="lc-sub lc-sub--one"><p><b>One match.</b> Preparation, continuous competition, and event-triggered review.</p></div>' if site and paperfig.cadence_choice(site) != "rows" else '<div class="lc-sub"><h3>One match</h3><p>Preparation, continuous competition, and event-triggered review.</p></div>'}</header>
    {paperfig.lifecycle_block(site) if site else ""}
    {match_timeline(show_bar=not (site and paperfig.choice(site, 3)[1] == "p1")) if not (site and paperfig.cadence_choice(site) != "rows") else ""}
  </div>
</section>"""


def season_screen() -> str:
    return f"""
<section class="pg pgs" data-inview id="season" data-snav="One season">
  <div class="wrap">
    <header class="ch-head lc-head lc-head--s"><span class="ch-n"></span><div class="lc-sub"><h3>One season <a class="jl-back" href="#" data-jl-back hidden>↑ back</a></h3>
      <p>Across a season the agent keeps its workspace and receives the referee log, statistics and video of its earlier matches. Checkpoint Evaluation reruns the program saved after each match against fixed opponents, or alone on new seeds in solo and race sports. Over a season, three of six agents measurably improve against the fixed opponents.</p></div></header>
    {growth2()}
  </div>
</section>"""


def _podium(seq: bool = False) -> str:
    g = ' data-g="md"' if seq else ""
    return (f'<div class="tm-pod"><div class="tm-step tm-step--2"><i class="tm-medal s"{g}>2</i><span></span></div>'
            f'<div class="tm-step tm-step--1"><i class="tm-medal g"{g}>1</i><span></span></div>'
            f'<div class="tm-step tm-step--3"><i class="tm-medal b"{g}>3</i><span></span></div></div>')


def _stepper(names: list, static: bool = False) -> str:
    keys = ["rr", "ko", "md"]
    return (f'<ol class="tm-steps{" tm-steps--all" if static else ""}">'
            + "".join(f'<li data-st="{keys[i]}"><b>{i + 1:02d}</b><strong>{n}</strong></li>' for i, n in enumerate(names)) + "</ol>")


def tournament(site: Site, head: bool = True, home: bool = False) -> str:
    """The four formats of the edition (research page, section 03), one panel each, chosen with the buttons below.
    Head-to-head (12 sports): round robin -> semifinals -> final + bronze. Drone: time trials -> heats -> final.
    Full-size racing: 3 races, F1 points. Solo (4 sports): 3 runs, ranked by the mean. Cells never show invented results.
    The Olympics Championship's entrants only (site.continual_models)."""
    ms = site.continual_models
    pairs = [(i, j) for i in range(len(ms)) for j in range(i + 1, len(ms))]
    order = {p: k for k, p in enumerate(sorted(pairs, key=lambda p: ((p[1] - p[0]) % 3, p)))}
    seat = lambda k, m: f'<span class="tm-h" title="{E(model_name(m))}" style="--c:{E(m["colour"])}">{model_logo(site, m)}</span>'  # noqa: E731
    hdr = "".join(seat(k, m) for k, m in enumerate(ms))
    rows = ""
    for i, mi in enumerate(ms):
        cells = "".join('<i class="tm-x"></i>' if i == j else f'<i class="tm-c" style="--k:{order[(min(i, j), max(i, j))]}"></i>'
                        for j in range(len(ms)))
        rows += seat(i, mi) + cells
    tag = lambda m: f'<span class="tm-h tm-h--s" style="--c:{E(m["colour"])}">{model_logo(site, m)}</span>'  # noqa: E731

    h2h = f"""<div class="tm-pan" data-fmt-panel="h2h">
    {_stepper(["Round robin", "Knockout", "Medals"])}
    <div class="tm-body">
      <div class="tm-col" data-st="rr"><div class="tm-grid" style="--n:{len(ms)}"><span></span>{hdr}{rows}</div></div>
      <div class="tm-col" data-st="ko">
        <div class="tm-br">
          <div class="tm-bc">
            <span class="tm-bl" style="top:18px">Semifinal 1</span>
            <div class="tm-card1 tm-sf" data-ko="1" style="top:36px"><b>1st</b><em>v</em><b>4th</b></div>
            <span class="tm-bl" style="top:126px">Semifinal 2</span>
            <div class="tm-card1 tm-sf" data-ko="2" style="top:144px"><b>2nd</b><em>v</em><b>3rd</b></div>
          </div>
          <svg class="tm-wires" data-ko="3" viewBox="0 0 48 220" width="48" height="220" aria-hidden="true">
            <path d="M0 58 H24 V83 H44"/><path d="M0 166 H24 V119 H44"/><circle cx="44" cy="83" r="3"/><circle cx="44" cy="119" r="3"/></svg>
          <div class="tm-bc" data-ko="4">
            <span class="tm-bl tm-bl--gold" style="top:46px">Final</span>
            <div class="tm-card2 tm-fin" style="top:64px"><b>Winner SF 1</b><b>Winner SF 2</b></div>
            <span class="tm-bl tm-bl--bronze" style="top:156px">Bronze</span>
            <div class="tm-card1 tm-brz" style="top:174px"><b>SF 1 &amp; 2 losers</b></div>
          </div>
        </div>
      </div>
      <div class="tm-col" data-st="md">{_podium()}</div>
    </div>
    <p class="tm-rule">Win 3 · draw 1 · top four reach the semifinals</p>
  </div>"""

    trial = "".join(f'<div class="tm-run" data-g="rr">{tag(m)}' + "".join(f'<i style="--w:{w}%"{" class=best" if b else ""}></i>'
                    for w, b in zip([60, 72, 66], [False, True, False])) + '</div>'
                    for k, m in enumerate(ms))
    heat = lambda name, seats: (f'<div class="tm-heat"><span class="tm-bl2">{name}</span>'  # noqa: E731
                                + "".join(f'<b data-g="ko">{s}</b>' for s in seats) + '</div>')
    drone = f"""<div class="tm-pan" data-fmt-panel="drone" hidden>
    {_stepper(["Fly alone", "Race in 2 groups", "Final"])}
    <div class="tm-body">
      <div class="tm-col"><div class="tm-runs">{trial}</div></div>
      <div class="tm-col"><div class="tm-heats">{heat("Group A · 3 drones together", ["#1", "#4", "#5"])}{heat("Group B · 3 drones together", ["#2", "#3", "#6"])}</div></div>
      <div class="tm-col"><div class="tm-final4"><span class="tm-bl2">Final · 4 drones</span><b data-g="md">Group A top 2</b><b data-g="md">Group B top 2</b></div>{_podium(seq=True)}</div>
    </div>
    <p class="tm-rule">Mean of 3 time-trial matches sets #1–#6 · top 2 of each group reach the final</p>
  </div>"""

    races = "".join(f'<div class="tm-race" data-g="rr"><b>Race {k}</b><span>10 laps · 6 cars</span><i></i></div>' for k in (1, 2, 3))
    pts = "".join(f'<div class="tm-pt" data-g="ko"><span>{p}</span><i style="--w:{v * 4}%"></i><b>{v}</b></div>'
                  for p, v in zip(["1st", "2nd", "3rd", "4th", "5th", "6th"], [25, 18, 15, 12, 10, 8]))
    racing = f"""<div class="tm-pan" data-fmt-panel="racing" hidden>
    {_stepper(["3 races", "F1 points", "Medals"])}
    <div class="tm-body">
      <div class="tm-col"><div class="tm-races">{races}</div></div>
      <div class="tm-col"><div class="tm-pts">{pts}</div></div>
      <div class="tm-col">{_podium(seq=True)}</div>
    </div>
    <p class="tm-rule">All six models on one track · points summed over the three races</p>
  </div>"""

    wrench = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14.5 6.5a4 4 0 0 0 5 5L12 19a2.1 2.1 0 0 1-3-3l7.5-7.5'
              'a4 4 0 0 0-2-2z"/></svg>')
    runs_w = [46, 64, 82]
    sr = lambda n, w: f'<div class="tm-sr" data-g="rr"><b>Run {n}</b><span><i style="--w:{w}%"></i></span></div>'  # noqa: E731
    fix = lambda a, b: f'<div class="tm-fix" data-g="rr" aria-label="new version of its code"><span>v{a} → v{b}</span></div>'  # noqa: E731
    journey = sr(1, runs_w[0]) + fix(1, 2) + sr(2, runs_w[1]) + fix(2, 3) + sr(3, runs_w[2])
    ghosts = "".join(f'<i data-g="ko" style="--w:{w}%"></i>' for w in runs_w)
    mean_w = round(sum(runs_w) / 3)
    solo = f"""<div class="tm-pan" data-fmt-panel="solo" hidden>
    {_stepper(["Three runs", "Average", "Medals"])}
    <div class="tm-body">
      <div class="tm-col"><div class="tm-solo"><span class="tm-bl2">One entry</span>{journey}</div></div>
      <div class="tm-col"><div class="tm-avg"><span class="tm-bl2">Average</span>
        <div class="tm-avg-bars">{ghosts}</div>
        <div class="tm-avg-eq" data-g="ko"><b>=</b><span><i style="--w:{mean_w}%"></i></span></div></div></div>
      <div class="tm-col">{_podium(seq=True)}</div>
    </div>
    <p class="tm-rule">Same hidden course for everyone · fix the code between runs · ranked by the average</p>
  </div>"""

    h2h_sports = ["soccer_hsl", "badminton", "tennis", "basketball"]
    btns = [("h2h", h2h_sports, "Duel · Team duel", "12 sports"), ("drone", ["drone"], "Drone racing", "Alone → groups → final"),
            ("racing", ["racing"], "Full-size racing", "3 races · F1 points"),
            ("solo", ["stuntcar", "sprint", "hurdles", "javelin"], "Solo events", "3 runs · averaged")]
    oth = "".join(f'<button type="button" class="tm-o{" is-on" if k == "h2h" else ""}" data-fmt="{k}" aria-pressed="{str(k == "h2h").lower()}">'
                  f'<span class="tm-o-ic">{"".join(icon(s) for s in ids)}</span><strong>{n}</strong><span>{d}</span></button>'
                  for k, ids, n, d in btns)
    title = '<header class="sec-head"><h2>Competition Format<br>and Medal Allocation</h2></header>' if head else ""
    if home:
        return _medal_forms_home(h2h, solo, title)
    return f"""<div class="tm" data-tm data-fmt="h2h">
  {title}
  <div class="tm-card">{h2h}{drone}{racing}{solo}</div>
  <div class="tm-others" role="tablist" aria-label="Formats">{oth}</div>
</div>"""


def _medal_forms_home(h2h: str, solo: str, title: str = "") -> str:
    """Home version of the format chart: three forms, Solo first. Racing shows drone and full-size racing as two lanes."""
    def lane(sid, name, steps, rule):
        chips = []
        for k, s in enumerate(steps):
            last = k == len(steps) - 1
            chips.append(f'<li class="mf-step{" mf-step--m" if last else ""}" style="--k:{k}">{E(s)}</li>')
            if not last:
                chips.append(f'<li class="mf-arr" aria-hidden="true" style="--k:{k}">→</li>')
        return (f'<div class="tm-lane"><span class="tm-lane-h">{icon(sid)}{E(name)}</span><ol class="mf-flow">{"".join(chips)}</ol>'
                f'<p class="tm-lane-r">{E(rule)}</p></div>')
    race = f"""<div class="tm-pan" data-fmt-panel="race" hidden>
    {_stepper(["Qualify", "Race", "Medals"], static=True)}
    <div class="tm-lanes">
      {lane("drone", "Drone racing", ["Time trial", "2 heats of 3", "Final of 4", "Medals"], "Mean of 3 time-trial matches sets the seeding · top 2 of each heat reach the final")}
      {lane("racing", "Full-size racing", ["Race 1", "Race 2", "Race 3", "F1 points", "Medals"], "All cars on one track · 25-18-15-12-10-8 points, summed over the three races")}
    </div>
  </div>"""
    btns = [("h2h", ["badminton", "tennis", "soccer_hsl", "basketball"], "Duel · Team duel", "12 sports · round robin, knockout"),
            ("solo", ["sprint", "hurdles", "javelin", "stuntcar"], "Solo", "4 sports · 3 runs, averaged"),
            ("race", ["drone", "racing"], "Race", "Drone and full-size racing")]
    oth = "".join(f'<button type="button" class="tm-o{" is-on" if k == "h2h" else ""}" data-fmt="{k}" aria-pressed="{str(k == "h2h").lower()}">'
                  f'<span class="tm-o-ic">{"".join(icon(s) for s in ids)}</span><strong>{n}</strong><span>{d}</span></button>'
                  for k, ids, n, d in btns)
    return f"""<div class="tm tm--home" data-tm data-fmt="h2h">
  {title}
  <div class="tm-others" role="tablist" aria-label="Formats">{oth}</div>
  <div class="tm-card">{h2h}{solo}{race}<span class="note tm-sch">Schematic</span></div>
</div>"""


def competition(site: Site, clips: dict) -> str:
    """03 The competition: the 18 sports in one six-column grid, grouped by format (Solo and Race share the first row).
    Each tile: pictogram, name, body; hover or focus plays the clip and shows what the sport mainly stresses."""
    tags = site.cfg.get("sport_tags", {})
    fmts = {f["id"]: f for f in site.cfg["formats"]}

    def tiles(f):
        out = []
        for sid in f["sports"]:
            s = site.sport_by_id.get(sid)
            if not s:
                continue
            c = clips.get(s["clips"][0]["id"]) if s["clips"] else None
            media = (f'<video muted loop playsinline preload="none" data-hover-src="{E(c["web"])}" poster="{E(c["poster"])}"></video>'
                     if c else f'<img src="{E(site.murl(s["thumb"]["url"]))}" alt="" loading="lazy">')
            meta, labs = (tags.get(sid) or ["", []])
            chips = "".join(f"<i>{E(l)}</i>" for l in labs)
            out.append(f'<a class="wt wt3" href="{site.sport_url(s)}" data-hover><span class="wt-media">{media}</span>'
                       f'{icon(s["id"], "pic wt-pic")}<span class="wt3-txt"><span class="wt-name">{E(s["name"])}</span>'
                       f'<span class="wt3-meta">{E(meta)}</span><span class="wt3-labs">{chips}</span></span></a>')
        return out

    def head(f, span):
        n = len([x for x in f["sports"] if x in site.sport_by_id])
        return (f'<header class="fg2-h" style="grid-column:span {span}"><h3>{E(f["name"])}<b>{n}</b></h3>'
                f'<p>{E(f["line"])}</p></header>')
    rows = [[("solo", 4), ("race", 2)], [("duel", 6)], [("team", 6)]]
    cells = []
    for row in rows:
        cells += [head(fmts[k], span) for k, span in row]
        for k, _ in row:
            cells += tiles(fmts[k])
    return f"""
<section class="chap chap--c pg pgc" data-inview id="championship" data-snav="Championship">
  <div class="wrap">
    <header class="ch-head"><span class="ch-n">01<i>/04</i></span><h2>Championship</h2>
      <p>The competition: {len(site.sports)} sports in four formats, real rules on real robot bodies. Hover a sport for what it mainly stresses. <a class="link" href="{site.url('sports/')}">All sports <span class="arr">→</span></a></p></header>
    <div class="fg2">{''.join(cells)}</div>
  </div>
</section>"""


MEDAL_FLOWS = [  # id, name, sports, steps, one line
    ("solo", "Solo", "4 sports", ["Run 1", "Run 2", "Run 3", "Average", "Medals"],
     "Same hidden course for every entry; the agent may fix its code between runs."),
    ("h2h", "Duel · Team duel", "12 sports", ["Round robin", "Semifinals", "Final + bronze", "Medals"],
     "Win 3 · draw 1 · the top four reach the semifinals (1st v 4th, 2nd v 3rd)."),
    ("drone", "Drone racing", "1 sport", ["Time trial", "Heats · 2 × 3", "Final · 4", "Medals"],
     "The mean of three time-trial matches sets the seeding; the top two of each heat fly the final."),
    ("racing", "Full-size racing", "1 sport", ["Race 1", "Race 2", "Race 3", "Points", "Medals"],
     "Every car on one track; F1-style points summed over the three races."),
]


def medal_table_home(site: Site) -> str:
    """The Olympics Championship medal board (src/boards.py), ranked by golds, then silvers, then bronzes; dashes until release."""
    import boards  # noqa: PLC0415
    rows = {r["model"]: r for r in site.results.get("medal_table", [])}
    released = any(r.get("gold") is not None for r in rows.values())
    models = list(site.continual_models)
    if released:
        models.sort(key=lambda m: tuple(-(rows.get(m["name"], {}).get(k) or 0) for k in ("gold", "silver", "bronze")))
    table = [{"model": m["name"], **{c: rows.get(m["name"], {}).get(c) for c in ("gold", "silver", "bronze")},
              "rank": medals.rank_of(site, m["name"], k + 1)} for k, m in enumerate(models)]
    return boards.medal_board(site, table, released)


def h2h_matrix(site: Site, d: dict, order: list, mode: int, key: str) -> str:
    """One mode's head-to-head matrix: rows = model, columns = opponent, cell = the row model's win % and W–L (n), plus an
    All-opponents column; a per-sport filter (site.js redraws from the embedded records). Rows and columns keep one order
    (strongest overall first) in both modes, so a model sits in the same place everywhere."""
    ms = [next(m for m in site.models if m["name"] == n) for n in d["models"]]
    recs = [x for x in d["matches"] if x[1] == mode]
    c = [[[0, 0, 0, 0] for _ in ms] for _ in ms]  # won, drawn, lost, level-decided
    for si, md, a, b, w, lv in recs:
        for x, y in ((a, b), (b, a)):
            r = c[x][y]
            r[0 if w == x else 1 if w == -1 else 2] += 1
            r[3] += lv

    def wl(w_, dr, l_):
        return f"{w_}–{l_}–{dr}" if dr else f"{w_}–{l_}"  # W–L–D, the win-rate table's order

    def cell(r, i, j):
        if i == j:
            return '<td class="hh-x" aria-label="same model">—</td>'
        w_, dr, l_, _ = r
        n = w_ + dr + l_
        if not n:
            return f'<td class="hh-c hh-c--0" data-hh="{i},{j}"><span class="hh-p">·</span></td>'
        pct = 100 * w_ / n
        return (f'<td class="hh-c" data-hh="{i},{j}" tabindex="0" style="--v:{(pct - 50) / 50:.3f}">'
                f'<span class="hh-p">{round(pct)}%</span><span class="hh-wl">{wl(w_, dr, l_)} ({n})</span></td>')

    def total(row, i):
        w_, dr, l_ = (sum(r[k] for j, r in enumerate(row) if j != i) for k in range(3))
        n = w_ + dr + l_
        return f'<span class="hh-p">{round(100 * w_ / n)}%</span><span class="hh-wl">{wl(w_, dr, l_)} ({n})</span>' if n else "·"

    def who(m, short=False):
        return (f'<span class="hh-who" style="--c:{E(m["colour"])}"><i class="flag"></i>{model_logo(site, m)}'
                + (f'<span>{E(short_name(m))}</span>' if short else
                   f'<span class="hh-full">{E(model_name(m))}</span><span class="hh-short">{E(short_name(m))}</span>')
                + '</span>')
    head = "".join(f'<th scope="col" title="{E(model_name(ms[j]))}">{who(ms[j], True)}</th>' for j in order)
    rows = "".join(f'<tr><th scope="row">{who(ms[i])}</th>' + "".join(cell(c[i][j], i, j) for j in order) +
                   f'<td class="hh-t" data-hh-t="{i}">{total(c[i], i)}</td></tr>' for i in order)
    sel = "".join(f'<option value="{k}">{E(s["name"])}</option>' for k, s in enumerate(d["sports"]))
    name = medals.EPISODIC if mode == 0 else medals.CONTINUOUS
    data = {"names": [model_name(m) for m in ms], "sports": [s["name"] for s in d["sports"]], "m": recs, "mode": name}
    return f"""<div class="hh" data-hh-root>
      <div class="hh-ctl"><label class="hh-sel"><span>Sport</span><select data-hh-sport aria-label="Sport"><option value="-1">All {len(d["sports"])} sports</option>{sel}</select></label></div>
      <div class="hh-scroll"><table class="hh-tab"><caption class="sr">{E(name)}: win rate of each row model against each column model</caption>
        <thead><tr><th class="hh-corner"><span>Model</span><span>v opponent</span></th>{head}<th class="hh-th-t"><span class="hh-full">All opponents</span><span class="hh-short">All</span></th></tr></thead>
        <tbody>{rows}</tbody></table></div>
      <div class="hh-key" aria-hidden="true"><span>0%</span><i class="hh-ramp"></i><span>100%</span><em>row model&rsquo;s win %</em></div>
      <p class="rp-note hh-cap">Cell: the row model&rsquo;s win % and wins–losses (–draws) (matches) against the column model. {E(medals.h2h_line(site, "arena" if mode == 0 else "championship"))}</p>
      <div class="hh-tip" role="tooltip" hidden data-hh-tip></div>
      <script type="application/json" data-hh-data>{json.dumps(data, separators=(",", ":"))}</script>
    </div>"""


def board_fold(site: Site, key: str) -> str:
    """'How this board is made': the closed diagram fold under each leaderboard (src/howboard.py)."""
    import howboard  # noqa: PLC0415
    return howboard.fold(site, key)


def h2h_orders(site: Site):
    """Head-to-head records and the row order (strongest overall first) for both modes; Continual keeps its own entrants."""
    d = medals.h2h_records(site)
    n = len(d["models"])
    tot = [[0, 0] for _ in range(n)]
    for _, _, a, b, w, _ in d["matches"]:
        for e in (a, b):
            tot[e][1] += 1
            tot[e][0] += w == e
    order = sorted(range(n), key=lambda i: -(tot[i][0] / tot[i][1] if tot[i][1] else 0))
    cont = {m["name"] for m in site.continual_models}
    return d, order, [i for i in order if d["models"][i] in cont]


def leaderboards(site: Site) -> str:
    """Two leaderboard sections, Episodic Learning first (code id arena: the Open Arena boards), then Continual Learning
    (code id championship: the Olympics Championship). Each has the same three tabs, Medals | Strength | Head-to-head
    (Chi 11-26; Win rate is on the Leaderboard page); Medals is the default. Without JS all three panels show one after another (site.js adds .is-js and hides the others)."""
    d, order, order_c = h2h_orders(site)
    wr = lambda panel: (f'<p class="lbx-more">'  # noqa: E731
                        + jump_link(f'{site.url("leaderboard/")}#{panel}-win', "Win rate of each model (W–L–D, matches played) on the Leaderboard") + '</p>')
    # Chi 11-26: Medals, Strength, Head-to-head on the home page; Win rate lives on the Leaderboard page
    sections = [
        ("episodic", medals.EPISODIC, medals.EPISODIC_LINE,
         [("medals", "Medals", medals.episodic_medal_block(site)),
          ("strength", "Strength", f'<div class="mt-home">{paperfigs.strength(site, "episodic")}</div>'),
          ("h2h", "Head-to-head", h2h_matrix(site, d, order, 0, "episodic") + wr("arena"))]),
        ("continuous", medals.CONTINUOUS, medals.CONTINUOUS_LINE,
         [("medals", "Medals", f'<div class="mt-home">{medal_table_home(site)}</div>' + medals.flag_foot(site)),
          ("strength", "Strength", f'<div class="mt-home">{paperfigs.strength(site, "continual")}</div>'),
          ("h2h", "Head-to-head", h2h_matrix(site, d, order_c, 1, "continuous") + wr("medals"))]),
    ]
    out = []
    for k, (key, name, line, tabs) in enumerate(sections):
        btns = "".join(f'<button type="button" role="tab" class="lbx-tab{" is-on" if i == 0 else ""}" id="lbt-{key}-{t}" data-lbx-tab="{t}" '
                       f'aria-selected="{str(i == 0).lower()}" aria-controls="lbp-{key}-{t}"{"" if i == 0 else " tabindex=-1"}>{E(label)}</button>'
                       for i, (t, label, _) in enumerate(tabs))
        panels = "".join(f'<div class="lbx-p{" is-on" if i == 0 else ""}" role="tabpanel" id="lbp-{key}-{t}" aria-labelledby="lbt-{key}-{t}" data-lbx-p="{t}">'
                         f'<h4 class="lbx-nojs">{E(label)}</h4>{body}</div>' for i, (t, label, body) in enumerate(tabs))
        # Continual Learning: the section id is "continual"; the old #continuous and #championship links still land here
        anchor = ('<span class="anchor" id="continuous"></span><span class="anchor" id="championship"></span>'
                  '<span class="anchor" id="leaderboards"></span>') if key == "continuous" else ""
        sid = "continual" if key == "continuous" else key
        out.append(f"""
<section class="{"chap " if k == 0 else ""}pg pgr2 pglb" data-inview id="{sid}" data-snav="{E(name)}">
  {anchor}
  <div class="wrap">
    <header class="ch-head ch-head--k"><h2>{E(name)}</h2>
      <p class="lbx-def">{E(line)}</p></header>
    <div class="lbx" data-lbx><div class="lbx-tabs" role="tablist" aria-label="{E(name)}">{btns}</div><div class="lbx-ps">{panels}</div></div>
    {board_fold(site, key)}
  </div>
</section>""")
    return "".join(out)


# ---------------------------------------------------------------- page


def team_section(site: Site) -> str:
    """Our Team (Chi 12-04): the paper's authors in the format of the Embodied First Exam home page's team block (round
    portrait, name with its marks, short affiliation; the card links to the person's page; one legend line).
    data/team.json, site.json home_team."""
    import json  # noqa: PLC0415
    from layout import ROOT  # noqa: PLC0415
    f = ROOT / "data" / "team.json"
    if not f.is_file() or str(site.cfg.get("home_team", "")).strip().lower() not in ("1", "true", "on", "yes"):
        return ""
    d = json.loads(f.read_text(encoding="utf-8"))
    li = []
    for m in d["members"]:
        mk = f'<sup>{E(m["marks"])}</sup>' if m.get("marks") else ""
        pic = (f'<img src="{site.vasset(m["photo"])}" alt="{E(m["name"])}" width="256" height="256" loading="lazy" decoding="async">' if m.get("photo")
               else f'<i class="tm-ph" aria-hidden="true">{E(m.get("initials") or "")}</i>')
        inner = (f'{pic}<b>{E(m["name"])}{mk}</b>'
                 f'<span title="{E(m.get("affiliation_full") or m["affiliation"])}">{E(m["affiliation"])}</span>')
        li.append(f'<li><a class="tmc" href="{E(m["url"])}" target="_blank" rel="noopener">{inner}</a></li>' if m.get("url")
                  else f'<li><div class="tmc">{inner}</div></li>')
    leg = " · ".join(f'<span><sup>{E(k)}</sup> {E(v)}</span>' for k, v in d.get("legend") or [])
    return f"""
<section class="band team-sec" id="team">
  <div class="wrap">
    <header class="ch-head ch-head--k"><h2>{E(d.get("title") or "Our Team")}</h2></header>
    <ul class="team-grid">{"".join(li)}</ul>
    <p class="team-legend">{leg}</p>
  </div>
</section>"""


def home(site: Site, measure_variant: str = "a", nav: str = "left", intro: str = "strip", arena: str = "figures"):
    """intro="loops" / arena="video" switch on the real-footage sports row and arena clip (kept for later, off by default)."""
    clips = clip_index(site)
    import homelayout  # noqa: PLC0415
    lay = homelayout.choice(site)
    p2 = paperfig.choice(site, 2)[1]
    arch = physloop(site, arena)
    close = homelayout.framework_close(site) if p2 == "pa" else ""
    if lay == "R2":  # Chi 11-30: boards -> What we measure -> Findings by the same four capabilities -> How it works
        order = (page2(site, clips, intro) + leaderboards(site) + measure(site, clips, measure_variant)
                 + findings.home_section_areas(site) + arch + match_screen(site)
                 + homelayout.season_section(site, with_formats=True) + close)
    elif lay == "R":  # results first, then one "How it works" chain (SITELAYOUT 11-26)
        order = (page2(site, clips, intro) + leaderboards(site) + findings.home_section(site) + arch + match_screen(site)
                 + homelayout.season_section(site, with_formats=True) + measure(site, clips, measure_variant) + close)
    elif lay == "E":  # explain first, then the boards
        lb = leaderboards(site)
        order = (page2(site, clips, intro) + homelayout.formats_section(site) + arch + match_screen(site) + lb
                 + homelayout.season_section(site, with_formats=False) + findings.home_section(site)
                 + measure(site, clips, measure_variant) + close)
    else:
        order = (page2(site, clips, intro) + leaderboards(site) + findings.home_section(site) + arch
                 + paperfig.framework_section(site) + measure(site, clips, measure_variant) + match_screen(site)
                 + season_screen() + close)
    wm = wall_mode(site)
    if wm == "hero":
        top = '<div class="stagebg stagebg--wall">' + sport_wall_hero(site) + '</div>'
    elif wm in ("flat", "floor"):  # SPORTWALL round 3 (src/sportwall3.py): no duplicates, static or very slow drift
        import sportwall3  # noqa: PLC0415
        top = '<div class="stagebg stagebg--wall">' + sportwall3.hero(site, wm) + '</div>'
    elif wm in ("pitch", "lanes", "window", "board"):  # SPORTWALL round 2 (src/sportwall2.py)
        import sportwall2  # noqa: PLC0415
        top = '<div class="stagebg stagebg--wall">' + sportwall2.hero(site, wm) + '</div>'
    elif hero3.variant(site):  # SITECL 12-03: hero variants A / B for Chi (src/hero3.py)
        top = ('<div class="stagebg" data-hero3>' + hero3.hero(site, clips, film_on(site), film_player(site)) + '</div>'
               + (hero3.film_band(site, film_on(site)) if hero3.variant(site) == "B" else ""))
    else:
        top = '<div class="stagebg" data-hero2>' + hero(site, clips) + '</div>' + (sport_wall_section(site) if wm == "under" else "")
    body = (top + order + team_section(site)
            + f'<nav class="snav{" snav--left" if nav == "left" else ""}" aria-label="Sections" data-snav-bar></nav>'
            + f'<script src="{site.asset("js/home.js")}" defer></script>')
    body = re.sub(r'<span class="ch-n">.*?</span>', "", body)  # the left rail marks the chapters; no counters
    return "", page(site, path="", title=None, body=body, dark_top=True, css=("css/hero3.css",) if hero3.variant(site) else ())
