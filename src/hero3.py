"""Home hero, variants for Chi (SITECL 12-03): one clock = the video, a moving queue of sports, the entry buttons.

site.json hero_variant (EO_HERO_VARIANT): "" = today's hero (src/home.py hero) | "A" | "B".
  Both: the playlist site.json hero_playlist [{id, in, out}] plays each clip's span (shot-cut to shot-cut, 6-9 s); the
  bar under the active sport is the real playback position; the next clip is loaded and seeked to its in-point while the
  current one plays, then the two cross-fade (600 ms) on a decoded frame; hover shows the name only; a click switches
  and pins (the span loops), a second click on the active sport or the resume control returns to auto-play; playback
  pauses while the tab is hidden or the hero is out of view; reduced motion: the still of each clip, switched by click.
  Buttons: Leaderboard (primary), Paper, Code, Watch the film (site.json hero_buttons: href per button; film opens the
  on-page player of site.json film).
  A: the queue shows the upcoming sports as pictograms; B: the next four as small stills, then pictograms; B also adds a
  "Watch the film" band as the first section below the hero.
Each clip's still is its in-point frame decoded by the browser (tools/hero_posters.js), so load and swaps show no cut."""
from __future__ import annotations

import json
import os

from layout import ROOT, E, Site, icon


def variant(site: Site) -> str:
    v = os.environ.get("EO_HERO_VARIANT", site.cfg.get("hero_variant") or "")
    return v.strip().upper() if v.strip().upper() in ("A", "B") else ""


def playlist(site: Site, clips: dict) -> list:
    out = []
    for h in site.cfg.get("hero_playlist") or []:
        c = clips.get(h.get("id"))
        if not c:  # a slot whose clip is not in the site yet (e.g. a render in progress) is skipped
            continue
        t_in, t_out = float(h.get("in", 0)), float(h.get("out", 0))
        tag = f"{t_in:g}" if t_in else ""
        poster = site.murl(f"/eo/img/hero/{c['id']}@{tag}.jpg" if tag else f"/eo/img/hero/{c['id']}.jpg") or c["poster"]
        # the span as its own short 720p file with a keyframe at 0 (tools/hero_spans.py): a pick starts without a seek
        span = site.murl(f"/eo/media/hero/{c['id']}_{t_in:g}-{t_out:g}.mp4")
        hdspan = site.murl(f"/eo/media/hero/hd/{c['id']}_{t_in:g}-{t_out:g}.mp4")  # from the 1440p master (large screens)
        def nbytes(rel):  # file sizes for the hero's speed estimate (bytes downloaded = size x buffered fraction)
            f = ROOT / "assets" / "media" / rel
            return f.stat().st_size if f.is_file() else 0
        span_b = nbytes(f"eo/media/hero/{c['id']}_{t_in:g}-{t_out:g}.mp4")
        hd_b = nbytes(f"eo/media/hero/hd/{c['id']}_{t_in:g}-{t_out:g}.mp4")
        lq = site.murl(f"/eo/img/hero/lq/{c['id']}@{tag}.jpg" if tag else f"/eo/img/hero/lq/{c['id']}.jpg")
        out.append({"id": c["id"], "web": c["web"], "hd": c["hd"], "poster": poster, "lq": lq, "span": span, "hdspan": hdspan, "spanB": span_b, "hdB": hd_b, "in": t_in, "out": t_out,
                    "sport": c["sport"]["id"], "name": c["sport"]["name"], "url": site.sport_url(c["sport"]),
                    "speed": h.get("speed")})
    return out


def tagline(site: Site) -> str:
    """The tagline on its own line above the row (one line at desktop widths); on phones it may break only between
    'Autonomous' and 'Embodied'."""
    t = site.cfg["tagline"]
    k = t.find(" Embodied ")
    if k < 0:
        return E(t)
    return f'<span class="h3-nw">{E(t[:k])}</span> <span class="h3-nw">{E(t[k + 1:])}</span>'


def buttons(site: Site, with_film: bool) -> str:
    """Four one-word buttons of one style (Chi 12-03): Leaderboard, Paper, Code, Film."""
    b = site.cfg.get("hero_buttons") or {}
    out = f'<a class="btn h3-b" href="{site.url("leaderboard/")}">Leaderboard</a>'
    import paperpage  # noqa: PLC0415  (Paper: the hosted paper page until a public archive link is set; Chi 12-04)
    for key, label in (("paper", "Paper"), ("code", "Code")):
        href = (paperpage.href(site) if key == "paper" else None) or (b.get(key) or {}).get("href") or "#"
        ph = "" if href != "#" else f' data-placeholder="{E(key)}"'
        out += f'<a class="btn h3-b" href="{E(href)}"{ph}>{label}</a>'
    if with_film:
        ln = (site.cfg.get("film") or {}).get("length") or ""   # Chi 12-03: a play mark and the film's length
        out += ('<button type="button" class="btn h3-b h3-b--film" data-film-open>'
                '<svg class="h3-play" viewBox="0 0 12 12" aria-hidden="true"><path d="M3.2 1.6 L10.4 6 L3.2 10.4 Z"/></svg>'
                f'<span>Film</span>{f"<small class=h3-len>{E(ln)}</small>" if ln else ""}</button>')
    return out


def queue(site: Site, pl: list, v: str) -> str:
    items = []
    for k, c in enumerate(pl):
        thumb = f'<img class="h3-th" src="{E(c["poster"])}" alt="" width="64" height="36" loading="lazy">' if v == "B" else ""
        # A (Chi 12-03 point 6): the playing sport opens in place: icon + name + its progress line, one cell
        cell = (f'<span class="h3-qx"><b>{E(c["name"])}</b><i class="h3-qbar"><i data-h3-qbar></i></i></span>' if v == "A" else "")
        items.append(f'<button type="button" class="h3-q{" is-on" if k == 0 and v == "A" else ""}" data-k="{k}" aria-label="{E(c["name"])}" title="{E(c["name"])}">'
                     f'{thumb}{icon(c["sport"], "pic h3-pic")}{cell}</button>')
    first = pl[0]
    if v == "A":  # no separate now-playing block: the open cell in the strip is it
        return ('<div class="h3-strip h3-strip--a" role="group" aria-label="Sports in the reel">'
                '<button type="button" class="h3-arr h3-arr--p" data-h3-prev aria-label="Earlier sports">‹</button>'
                f'<div class="h3-track-w"><div class="h3-track" data-h3-track>{"".join(items)}</div></div>'
                '<button type="button" class="h3-arr h3-arr--n" data-h3-next aria-label="Later sports">›</button></div>')
    return (f'<div class="h3-strip h3-strip--{v.lower()}" role="group" aria-label="Sports in the reel">'
            f'<div class="h3-now"><span class="h3-now-ic">{icon(first["sport"], "pic")}</span>'
            f'<span class="h3-now-t"><b data-h3-name>{E(first["name"])}</b><i class="h3-bar"><i data-h3-bar></i></i></span>'
            + ('' if v == "A" else '<button type="button" class="h3-resume" data-h3-resume hidden aria-label="Resume the reel">Auto ▸</button>')
            + '</div>'
            + ('<button type="button" class="h3-arr h3-arr--p" data-h3-prev aria-label="Earlier sports">‹</button>' if v == "A" else "")
            + f'<div class="h3-track-w"><div class="h3-track" data-h3-track>{"".join(items)}</div></div>'
            + ('<button type="button" class="h3-arr h3-arr--n" data-h3-next aria-label="Later sports">›</button>' if v == "A" else "")
            + '</div>')


def hero(site: Site, clips: dict, film_on: bool, film_player: str) -> str:
    v = variant(site)
    pl = playlist(site, clips)
    first = pl[0]
    return f"""
<link rel="preload" as="image" href="{E(first['poster'])}" fetchpriority="high">
<div class="h2o-media"><div class="h2o-media-in">
  <video class="h3-v is-on" muted playsinline preload="auto" poster="{E(first['poster'])}"></video>
  <video class="h3-v" muted playsinline preload="none"></video>
  <img class="h3-ov" alt="" decoding="async">
  <div class="h2o-shade"></div>
</div></div>
<section class="h2o h3">
  <div class="tele" aria-hidden="true"><b{"" if first.get("speed") is not None else " hidden"}><span class="rec"></span><span data-t-kind>{"REAL TIME" if first.get("speed") is not None else ""}</span></b><span data-t-name>{E(first['name'].upper())}</span><span data-t-clock>T+00:00.00</span></div>
  <div class="h2o-bottom wrap">
    <h1 class="wordmark" data-fit><span class="fit-inner"><span class="wl">Embodied</span> <span class="wl">Olympics</span></span></h1>
    <p class="h2o-tag h2o-head h3-tag">{tagline(site)}</p>
    <div class="h2o-row h3-row">
      <div class="h2o-cta">
        <div class="h3-btns">{buttons(site, film_on)}</div>
      </div>
      {queue(site, pl, v)}
    </div>
  </div>
</section>
<script type="application/json" data-hero3-clips>{json.dumps(pl)}</script>{film_player}
<script src="{site.asset("js/hero3.js")}" defer></script>"""


def film_band(site: Site, film_on: bool) -> str:
    """Variant B: the film as the first section below the hero (poster, play, one line)."""
    if not film_on:
        return ""
    import home  # noqa: PLC0415
    f = home.film_cfg(site)
    poster = f.get("poster") or ""
    poster = poster if poster.startswith("http") else (site.murl(poster) or "")
    return (f'<section class="h3-film" aria-label="The film"><div class="wrap h3-film-in">'
            f'<button type="button" class="h3-film-p" data-film-open aria-label="Watch the film">'
            f'<img src="{E(poster)}" alt="" loading="lazy"><span class="h3-film-play"></span></button>'
            f'<div class="h3-film-t"><p class="kicker">The film</p><h2>Embodied Olympics in three minutes</h2>'
            f'<button type="button" class="btn btn--light" data-film-open><span class="play"></span>Watch the film</button></div>'
            f'</div></section>')
