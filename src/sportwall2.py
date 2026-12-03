"""Sports wall, round 2 (SPORTWALL 12-01b, Chi: "the wall and the title as one composition"): four integrated hero
variants, switched by site.json sport_wall (EO_SPORT_WALL), off by default. "hero" (A1, the flat marquee under the
title) stays in home.py.

  pitch    A2  a tilted 3D floor of tiles filling the first screen, the title on a feathered dark clearing in its
               middle; opens on one clip full screen and pulls back to the floor (once per visit, skippable)
  lanes    A3  four diagonal lanes, one per format (Solo, Duel, Team, Race), drifting up / down on the right and
               fading under the title column on the left
  window   A4  the wordmark as a window: a full-screen wall dimmed everywhere except through the letters
  board    A5  a broadcast monitor wall: a fixed 6 x 5 grid of the 18 sports and four format screens, the title in the
               middle cells; a tally
               moves "on air" from screen to screen (only those play)

Every tile is a link to its sport page and plays that sport's full head clip at the existing web quality
(home.wall_tile_media). home.js ("sports wall, round 2") loads and plays only the tiles on screen, up to a cap per
variant, creates a <video> only while a tile plays and removes it when it stops."""
from __future__ import annotations

from layout import E, Site

STYLES = ("pitch", "lanes", "window", "board")
CAP = {"pitch": 8, "lanes": 8, "window": 10, "board": 6}   # most videos playing at once (desktop); phones: 3
ORDER = ["soccer_hsl", "badminton", "racing", "beachvolleyball", "drone", "billiards", "basketball", "tennis", "stuntcar",
         "soccer_ssl", "sprint", "curling", "soccer_hsl_team", "tabletennis", "amfootball", "hurdles", "baseball", "javelin"]


def _order(site: Site) -> list:
    return [x for x in ORDER if x in site.sport_by_id] + [x for x in site.sport_by_id if x not in ORDER]


def tile(site: Site, sid: str, tab: bool, cls: str = "", fmt: str = "") -> str:
    import home  # noqa: PLC0415
    s = site.sport_by_id[sid]
    web, poster, cid = home.wall_tile_media(site, s)
    a11y = f' aria-label="{E(s["name"])}"' if tab else ' aria-hidden="true" tabindex="-1"'
    src = f' data-sw-src="{E(web)}"' if web else ""
    mark = home.fmt_mark(fmt, "fm sw-fm") if fmt else ""
    return (f'<a class="sw-t{" " + cls if cls else ""}" href="{site.sport_url(s)}"{a11y}{src} data-sw-id="{E(sid)}">'
            f'<img src="{E(poster)}" alt="" width="1280" height="720" decoding="async">'
            f'<span class="sw-cap">{mark}<span class="sw-name">{E(s["name"])}</span></span></a>')


def _fmt_of(site: Site) -> dict:
    return {sid: f["id"] for f in site.cfg["formats"] for sid in f["sports"]}


def copy_block(site: Site, cls: str, wordmark: bool = True) -> str:
    import home  # noqa: PLC0415
    c = home.wall_copy(site)
    wm = ('<h1 class="wordmark sw2-wm" id="sw-wm" data-fit><span class="fit-inner"><span class="wl">Embodied</span> '
          '<span class="wl">Olympics</span></span></h1>') if wordmark else '<h1 class="sr" id="sw-wm">Embodied Olympics</h1>'
    return (f'<div class="sw2-copy {cls}">{wm}'
            f'<p class="sw2-tag">{E(site.cfg["tagline"])}</p>'
            f'<div class="sw2-act">{home.hero_actions(site)}<a class="sw2-all" href="{site.url("sports/")}">'
            f'<strong>{E(c["h"])}</strong> <span>All sports →</span></a></div></div>')


# ---------------------------------------------------------------- A2 pitch
# Before first paint: the opening (once per visit; not with reduced motion or Save-Data). The zoom (tile width as in
# the CSS --sw-w of .sw2--pitch) makes the 4th tile
# of the middle row (the rows hold still at phase 0 until the pull-back) cover the screen.
OPEN_JS = ("(function(s){try{if(matchMedia('(prefers-reduced-motion: reduce)').matches||sessionStorage.getItem('eo-sw-open')"
           "||(navigator.connection&&navigator.connection.saveData))return;var W=innerWidth,H=innerHeight,"
           "w=W<=760?.58*W:Math.min(400,Math.max(260,.21*W)),z=Math.max(W/w,H/(w*9/16))*1.03;"
           "s.style.setProperty('--zoom-open',z.toFixed(3));s.classList.add('is-open')}catch(e){}})(document.currentScript.parentNode)")
def pitch(site: Site) -> str:
    """Seven rows of all 18 sports (each row its own order, doubled for a seamless loop) on a plane tilted back in
    perspective; the middle row's first set is the keyboard path."""
    o, fo = _order(site), _fmt_of(site)
    rows = []
    for k, rot in enumerate((0, 7, 12, 3, 16, 10, 5)):  # the middle row starts at index 3: 3x3 Basketball opens the page
        r = o[rot % len(o):] + o[:rot % len(o)]
        one = "".join(tile(site, x, k == 3, fmt=fo.get(x, "")) for x in r)
        two = "".join(tile(site, x, False, fmt=fo.get(x, "")) for x in r)
        rows.append(f'<div class="sw-row sw-row--{"l" if k % 2 == 0 else "r"} swp-row swp-row--{k + 1}"><div class="sw-track">{one}{two}</div></div>')
    return f"""
<section class="sw sw2 sw2--pitch" id="top" data-sw2="pitch" data-cap="{CAP['pitch']}" aria-labelledby="sw-wm">
  <script>{OPEN_JS}</script>
  <div class="swp-scene" aria-label="The {len(o)} sports: select one to open its page" role="group"><div class="swp-plane">{''.join(rows)}</div></div>
  <div class="swp-veil" aria-hidden="true"></div>
  {copy_block(site, "swp-copy")}
  <button class="swp-skip" type="button" hidden>Skip</button>
</section>"""


# ---------------------------------------------------------------- A3 lanes
def lanes(site: Site) -> str:
    """One lane per format; short lanes repeat their sports so every lane is long enough to loop."""
    lanes_ = []
    for k, f in enumerate(site.cfg["formats"]):
        ids = [x for x in f["sports"] if x in site.sport_by_id]
        rep = max(1, -(-8 // len(ids)))  # at least 8 tiles per set
        seq = ids * rep
        one = "".join(tile(site, x, n < len(ids), fmt=f["id"]) for n, x in enumerate(seq))
        two = "".join(tile(site, x, False, fmt=f["id"]) for x in seq)
        lanes_.append(f'<div class="swl-lane swl-lane--{"up" if k % 2 == 0 else "down"}" style="--n:{len(seq)}">'
                      f'<div class="swl-track">{one}{two}</div></div>')
    import home  # noqa: PLC0415
    legend = "".join(f'<span>{home.fmt_mark(f["id"])}{E(f["name"])} <b>{len([x for x in f["sports"] if x in site.sport_by_id])}</b></span>'
                     for f in site.cfg["formats"])
    copy = copy_block(site, "swl-copy").replace('<div class="sw2-act">', f'<p class="swl-legend" aria-label="Lanes by format, left to right">{legend}</p><div class="sw2-act">', 1)
    return f"""
<section class="sw sw2 sw2--lanes" id="top" data-sw2="lanes" data-cap="{CAP['lanes']}" aria-labelledby="sw-wm">
  <div class="swl-wall" role="group" aria-label="The {len(site.sports)} sports by format: select one to open its page"><div class="swl-tilt">{''.join(lanes_)}</div></div>
  <div class="swl-veil" aria-hidden="true"></div>
  {copy}
</section>"""


# ---------------------------------------------------------------- A4 window
def window(site: Site) -> str:
    """A full-screen wall of four drifting rows; over it a dark layer with the wordmark cut out (inline SVG mask), so
    the footage shows at full brightness through the letters and dimmed around them."""
    o, fo = _order(site), _fmt_of(site)
    rows = []
    for k in range(4):
        r = o[(k * 5) % len(o):] + o[:(k * 5) % len(o)]
        one = "".join(tile(site, x, k == 1, fmt=fo.get(x, "")) for x in r)
        two = "".join(tile(site, x, False, fmt=fo.get(x, "")) for x in r)
        rows.append(f'<div class="sw-row sw-row--{"l" if k % 2 == 0 else "r"} sww-row sww-row--{k + 1}"><div class="sw-track">{one}{two}</div></div>')
    words = (("1", "47%", "EMBODIED OLYMPICS"), ("2a", "39%", "EMBODIED"), ("2b", "47.5%", "OLYMPICS"))
    cut = "".join(f'<text class="sww-t sww-t--{k}" x="50%" y="{y}" text-anchor="middle" dominant-baseline="central" fill="#000">{w}</text>' for k, y, w in words)
    rim = "".join(f'<text class="sww-o sww-t--{k}" x="50%" y="{y}" text-anchor="middle" dominant-baseline="central">{w}</text>' for k, y, w in words)
    mask = ('<svg class="sww-mask" aria-hidden="true" focusable="false"><defs><mask id="sww-m" maskUnits="userSpaceOnUse" x="0" y="0" width="100%" height="100%">'
            '<linearGradient id="sww-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#08090B" stop-opacity=".45"/>'
            '<stop offset=".3" stop-color="#08090B" stop-opacity=".9"/><stop offset=".7" stop-color="#08090B" stop-opacity=".9"/>'
            '<stop offset="1" stop-color="#08090B" stop-opacity=".45"/></linearGradient>'
            f'<rect width="100%" height="100%" fill="#fff"/>{cut}</mask></defs>'
            f'<rect class="sww-dim" width="100%" height="100%" fill="url(#sww-g)" mask="url(#sww-m)"/>{rim}</svg>')
    return f"""
<section class="sw sw2 sw2--window" id="top" data-sw2="window" data-cap="{CAP['window']}" aria-labelledby="sw-wm">
  <div class="sww-wall" role="group" aria-label="The {len(o)} sports: select one to open its page">{''.join(rows)}</div>
  {mask}
  {copy_block(site, "sww-copy", wordmark=False)}
</section>"""


# ---------------------------------------------------------------- A5 board
def board(site: Site) -> str:
    """A 6 x 5 monitor wall: the title takes the middle 4 x 2 cells, four format screens (Solo, Duel, Team, Race: how
    many sports) the middle of the last row, the 18 sports the other cells. Channel numbers in the corner; the tally
    ("on air") moves from screen to screen and only on-air screens play."""
    import home  # noqa: PLC0415
    o, fo = _order(site), _fmt_of(site)
    cells = []
    for n, x in enumerate(o):
        cells.append(tile(site, x, True, cls=f"swb-c swb-c--{n + 1}", fmt=fo.get(x, "")).replace(
            '<span class="sw-cap">', f'<span class="swb-ch">{n + 1:02d}</span><span class="swb-air">On air</span><span class="sw-cap">', 1))
    stats = "".join(f'<div class="swb-stat swb-stat--{k + 1}"><span class="swb-ch">{E(f["name"]).upper()}</span>'
                    f'<strong>{len([x for x in f["sports"] if x in site.sport_by_id])}</strong>{home.fmt_mark(f["id"], "fm swb-fm")}</div>'
                    for k, f in enumerate(site.cfg["formats"]))
    return f"""
<section class="sw sw2 sw2--board" id="top" data-sw2="board" data-cap="{CAP['board']}" aria-labelledby="sw-wm">
  <div class="swb-grid" role="group" aria-label="The {len(o)} sports: select one to open its page">
    {copy_block(site, "swb-copy")}{stats}
    {''.join(cells)}
  </div>
</section>"""


def hero(site: Site, style: str) -> str:
    import home  # noqa: PLC0415
    body = {"pitch": pitch, "lanes": lanes, "window": window, "board": board}[style](site)
    return body + home.film_player(site)
