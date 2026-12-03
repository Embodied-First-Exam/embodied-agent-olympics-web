"""Sports wall, round 3 (SPORTWALL 12-01c, Chi: "far too fast", "no duplicate videos", "maybe very slow left / right, or
not moving at all"). Every sport appears exactly once: 18 distinct tiles, no copies for looping. Two bases, each in
two motions:

  site.json sport_wall        "flat"  (A1 basis: wordmark on top, three rows of six under it)
                              "floor" (A2 basis: a 3D floor of 7 + 6 + 5 tiles rising to the title at its horizon)
  site.json sport_wall_motion "static" (default: nothing moves but the videos) | "drift" (each row pans left / right
                              and back, eased, ~4.5 px/s, rows out of phase)
  site.json sport_wall_parallax  false (default) | true: a light pointer (and, on the floor, scroll) parallax
  site.json sport_wall_open   "none" (default) | "soft": the floor settles from a slightly steeper, closer view in 3.5 s
                              (once per visit; never with reduced motion)

  site.json sport_wall_caption "none" (default: tiles are pure video; the sport's name is only the link's accessible
                              name) | "hover" (side option: the name appears on hover / keyboard focus)
Chi 12-01: the picture is just the picture: no writing and no format marks on the tiles; the title block is headline, one sub-line
and one button.
EO_SPORT_WALL, EO_SPORT_WALL_MOTION, EO_SPORT_WALL_CAPTION, EO_SPORT_WALL_PARALLAX, EO_SPORT_WALL_OPEN override them for preview builds.
Playback (home.js "sports wall, round 3"): tiles take turns: up to 6 play at once (phones 2), one tile hands over to
the next every 6 s, so each visible tile plays about 36 s (most clips once through) and rests; videos fade in and out
(0.8 s); full head clips at the existing web quality; nothing before the load event; nothing off screen."""
from __future__ import annotations

import os
import re

from layout import E, Site

FLAT_ROWS = [  # three rows of six (A1's rows), each sport once
    ["soccer_hsl", "badminton", "racing", "beachvolleyball", "drone", "billiards"],
    ["basketball", "tennis", "stuntcar", "soccer_ssl", "sprint", "curling"],
    ["soccer_hsl_team", "tabletennis", "amfootball", "hurdles", "baseball", "javelin"],
]
FLOOR_ROWS = [  # far -> near: 7 + 6 + 5; perspective shrinks the far row and widens the near one, so the three fill the width
    ["soccer_hsl_team", "tennis", "curling", "drone", "sprint", "amfootball", "javelin"],
    ["beachvolleyball", "tabletennis", "soccer_ssl", "stuntcar", "hurdles", "baseball"],
    ["soccer_hsl", "basketball", "badminton", "racing", "billiards"],
]

def opts(site: Site) -> dict:
    g = lambda k, env, d: (os.environ.get(env) or str(site.cfg.get(k) if site.cfg.get(k) is not None else d)).strip().lower()  # noqa: E731
    return {"motion": "drift" if g("sport_wall_motion", "EO_SPORT_WALL_MOTION", "static") == "drift" else "static",
            "parallax": g("sport_wall_parallax", "EO_SPORT_WALL_PARALLAX", "false") in ("1", "true", "yes"),
            "open": "soft" if g("sport_wall_open", "EO_SPORT_WALL_OPEN", "none") == "soft" else "none",
            "caption": g("sport_wall_caption", "EO_SPORT_WALL_CAPTION", "none") == "hover" and "hover" or "none"}


def _rows(site: Site, rows: list) -> str:
    import sportwall2  # noqa: PLC0415
    placed = {x for r in rows for x in r}
    rows = [[x for x in r if x in site.sport_by_id] for r in rows]
    rows[0] += [x for x in site.sport_by_id if x not in placed]
    out = []
    for k, r in enumerate(rows):
        tiles = "".join(sportwall2.tile(site, x, True) for x in r)  # pure picture: no format marks
        out.append(f'<div class="sw3-row sw3-row--{k + 1}" style="--n:{len(r)}"><div class="sw3-track">{tiles}</div></div>')
    return "".join(out)


def hero(site: Site, base: str) -> str:
    import home  # noqa: PLC0415
    import sportwall2  # noqa: PLC0415
    o = opts(site)
    cls = f"sw sw3 sw3--{base} sw3--{o['motion']} sw3--cap-{o['caption']}" + (" sw3--px" if o["parallax"] else "")
    data = f'data-sw3="{base}" data-motion="{o["motion"]}" data-parallax="{int(o["parallax"])}"'
    label = f'role="group" aria-label="The {len(site.sports)} sports: select one to open its page"'
    if base == "flat":
        body = f"""
  <div class="wrap sw-hero-top">
    <h1 class="wordmark" id="sw-wm" data-fit><span class="fit-inner"><span class="wl">Embodied</span> <span class="wl">Olympics</span></span></h1>
    <div class="h2o-row sw-hero-row">
      <div class="h2o-cta"><p class="h2o-tag h2o-head">{E(site.cfg['tagline'])}</p>{home.hero_actions(site)}</div>
    </div>
  </div>
  <div class="sw3-wall" {label}>{_rows(site, FLAT_ROWS)}</div>"""
        cls += " sw--hero"
    else:
        settle = ("<script>(function(s){try{if(matchMedia('(prefers-reduced-motion: reduce)').matches||sessionStorage.getItem('eo-sw-open'))return;"
                  "s.classList.add('is-settle')}catch(e){}})(document.currentScript.parentNode)</script>") if o["open"] == "soft" else ""
        body = f"""{settle}
  {re.sub(r'<a class="sw2-all".*?</a>', "", sportwall2.copy_block(site, "swf-copy"))}
  <div class="swf-scene" {label}><div class="swf-plane">{_rows(site, FLOOR_ROWS)}</div></div>
  <div class="swf-veil" aria-hidden="true"></div>"""  # the title block first in the tab order
    return f'<section class="{cls}" id="top" {data} aria-labelledby="sw-wm">{body}\n</section>{home.film_player(site)}'
