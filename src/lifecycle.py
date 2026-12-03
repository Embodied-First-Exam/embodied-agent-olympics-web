"""#lifecycle as a plain four-step story (SITELAYOUT 11-26, after Chi's look at the One match figure; off by default).

site.json lifecycle (EO_LIFECYCLE): "" = the paper's whole Figure 3 in the section (today); "steps" = the figure's One
match strip, large, as four numbered steps with its own frames and play / review pills, then "When does play pause?".
pause (EO_PAUSE): "bars" = the two sports as plain sentences plus bars drawn with the same pills and a legend;
"cards" = one small card per sport, no bars. lc_sub (EO_LC_SUB): "1" | "2" = the two wordings of the section's sub-line.
The figure's top panel (seat, arenas) belongs to #architecture (arch_fig) and its Across matches panel to the two
formats (homelayout), so this section carries one idea: one match.
"""
from __future__ import annotations

import os

from layout import E, Site, icon
import paperfig

SUBS = {
    "1": "Before the match the agent prepares its program. During the match, play runs in real time and pauses for short "
         "review breaks, where the agent can improve the program.",
    "2": "The agent builds its program before the match. The match then runs in real time, and in short breaks the agent "
         "can fix and improve it.",
}

# icons of the figure (its symbols iPlay, iPause, iStop, iSave), drawn in currentColor
I_PLAY = '<svg class="lc-i" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 1 L9 5 L2 9 Z" fill="currentColor"/></svg>'
I_PAUSE = ('<svg class="lc-i" viewBox="0 0 10 10" aria-hidden="true"><rect x="1.8" y="1.2" width="2.4" height="7.6" fill="currentColor"/>'
           '<rect x="5.8" y="1.2" width="2.4" height="7.6" fill="currentColor"/></svg>')
I_PREP = ('<svg class="lc-i" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 .8 H8 M2 9.2 H8 M2.6 .8 Q2.6 3.6 5 5 Q7.4 6.4 7.4 9.2 '
          'M7.4 .8 Q7.4 3.6 5 5 Q2.6 6.4 2.6 9.2" fill="none" stroke="currentColor" stroke-width="1.2" stroke-linecap="round"/>'
          '<path d="M3.6 8.6 Q5 6.9 6.4 8.6 Z" fill="currentColor"/></svg>')
I_SAVE = ('<svg class="lc-i" viewBox="0 0 10 10" aria-hidden="true"><path d="M5 .8 V5.8 M2.9 3.9 L5 6 L7.1 3.9" fill="none" '
          'stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/><path d="M1.2 6.4 V8.8 H8.8 V6.4" '
          'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/></svg>')
PILL = {"prep": I_PREP, "play": I_PLAY, "rev": I_PAUSE}

STEPS = [  # kind, title, frame, chip, saved?, sentence
    ("prep", "Prepare", "sc_prep.jpg", "builds v1", False,
     "Before the match (30 min to 2 h), the agent builds its first program, v1, and tests it in its Practice Arena."),
    ("play", "Play", "sc_play1.jpg", "v1 plays", True,
     "The match runs in real time in the Competition Arena. The world does not wait: v1 controls the robots."),
    ("rev", "Review", "sc_review_grey.jpg", "fixes → v2", False,
     "Play pauses. The agent watches its opponent and the field, reflects on its programs and decides what to change: v2."),
    ("play", "Play again", "sc_play2.jpg", "v2 plays", True,
     "v2 takes over when play resumes. Play and review alternate until the match ends."),
]


def choice(site: Site) -> str:
    v = os.environ.get("EO_LIFECYCLE", site.cfg.get("lifecycle") or "")
    return v if v in ("steps", "full") else ""


# variant C (Chi 11-26): the whole Figure 3 stays the section's picture; a caption of two lines at most
CAP_SHORT = ("One match", "Each agent builds its system in its own seat (practice arena, practice player, workspace); all systems "
             "play in one shared competition arena. Every version that plays is saved for Checkpoint Evaluation. Continual keeps "
             "the workspace across matches; Episodic resets it.")


def section_full(site: Site) -> str:
    """Variant C: plain sub-line, the full figure (site's words), a short caption, then a compact "When does play pause?"
    whose bars use the figure's own play / review pill shapes. R1' (ring = lifecycle): the agent loop ring, small, left of
    the heading."""
    import ring  # noqa: PLC0415
    sub = SUBS.get(os.environ.get("EO_LC_SUB", str(site.cfg.get("lc_sub") or "1")), SUBS["1"])
    fig = paperfig.fig3(site, "t2", cap=CAP_SHORT)
    head = (f'<header class="ch-head lc-head"><h2>Agent Lifecycle &amp; Learning</h2>'
            f'<div class="lc-sub lc-sub--one"><p><b>One match.</b> {E(sub)}</p></div></header>')
    if ring.choice(site) == "lifecycle":
        head = f'<div class="lc-hring"><div class="lc-hring-r">{ring.ring(site)}</div>{head}</div>'
    return f"""
<section class="chap pg pgm pgm--full" data-inview id="lifecycle" data-snav="One match">
  <div class="wrap">
    {head}
    <div class="pf-in pf-in--lc">{fig}</div>
    {pause(site, compact=True)}
  </div>
</section>"""


def pause_kind(site: Site) -> str:
    return "cards" if os.environ.get("EO_PAUSE", site.cfg.get("pause") or "bars") == "cards" else "bars"


def pill(kind: str, label: str, cls: str = "") -> str:
    return f'<span class="lc-pill lc-pill--{kind}{(" " + cls) if cls else ""}">{PILL[kind]}{E(label)}</span>'


def steps(site: Site) -> str:
    cols = []
    for i, (k, title, frame, chip, saved, line) in enumerate(STEPS):
        src = site.vasset("img/paper/fig3/" + frame)
        over = f'<span class="lc-big">{I_PAUSE}</span>' if k == "rev" else ""
        cols.append(f'<li class="lc-step lc-step--{k}"><span class="lc-n">{i + 1}</span>{pill(k, title)}'
                    f'<span class="lc-frame"><img src="{src}" alt="" loading="lazy">{over}'
                    f'<span class="lc-chip">{I_SAVE if saved else ""}{E(chip)}</span></span>'
                    f'<p>{E(line)}</p></li>')
    more = '<li class="lc-more" aria-hidden="true">…</li>'
    note = (f'<p class="lc-save"><span class="lc-savei">{I_SAVE}</span>Every version that plays is saved, so Checkpoint '
            f'Evaluation can replay it after the match.</p>')
    return f'<ol class="lc-steps">{"".join(cols)}{more}</ol>{note}'


PAUSE_LINE = ("Table tennis: after every point, up to 300 s. Humanoid soccer: after every goal, up to 120 s, and at half time, "
              "up to 600 s.")


def pause(site: Site, compact: bool = False) -> str:
    kind = pause_kind(site)
    head = '<h4 class="lc-q">When does play pause?</h4>'
    if compact:  # variant C: question + rule on the left, legend + bars on the right
        def cbar(segs):
            return "".join(f'<span class="lc-seg lc-seg--{k}" style="flex:{w}">{PILL[k] if lab else ""}<em>{E(lab)}</em></span>' for k, w, lab in segs)
        tt = [("play", 3, "a point"), ("rev", 3.4, "review ≤ 300 s"), ("play", 3, ""), ("rev", 3.4, ""), ("play", 3, ""), ("rev", 3.4, ""), ("play", 3, "")]
        so = [("play", 8, "play until a goal"), ("rev", 2.4, "≤ 120 s"), ("play", 6, ""), ("rev", 4.2, "half time ≤ 600 s"), ("play", 6, "")]
        rows = "".join(f'<div class="lc-row">{icon(sid, "pic lc-row-i")}<strong>{E(n)}</strong><div class="lc-bar">{cbar(b)}'
                       f'<span class="lc-more2" aria-hidden="true">…</span></div></div>'
                       for sid, n, b in (("tabletennis", "Table tennis", tt), ("soccer_hsl", "Humanoid soccer", so)))
        legend = (f'<div class="lc-legend">{pill("play", "play")}<span>the world runs in real time</span>'
                  f'{pill("rev", "review break")}<span>the world is paused</span></div>')
        return (f'<div class="lc-pause lc-pause--compact" title="Illustration: a stretch of each match, not to scale."><div class="lc-pq">{head}'
                f'<p class="lc-ql">{E(PAUSE_LINE)}</p></div><div class="lc-pb">{legend}{rows}</div></div>')
    if kind == "cards":
        cards = "".join(f'<div class="lc-card">{icon(sid, "pic lc-card-i")}<div><strong>{E(n)}</strong><span>{E(r)}</span></div></div>'
                        for sid, n, r in (("tabletennis", "Table tennis", "Pauses after every point, up to 300 s."),
                                          ("soccer_hsl", "Humanoid soccer", "Pauses after every goal, up to 120 s, and at half time, up to 600 s.")))
        return f'<div class="lc-pause lc-pause--cards" style="--lc-at:59.6%">{head}<div class="lc-cards">{cards}</div></div>'

    def bar(segs):
        return "".join(f'<span class="lc-seg lc-seg--{k}" style="flex:{w}">{PILL[k] if lab else ""}<em>{E(lab)}</em></span>' for k, w, lab in segs)
    tt = [("play", 3, "a point"), ("rev", 3.4, "review ≤ 300 s"), ("play", 3, ""), ("rev", 3.4, ""), ("play", 3, ""), ("rev", 3.4, ""), ("play", 3, "")]
    so = [("play", 8, "play until a goal"), ("rev", 2.4, "≤ 120 s"), ("play", 6, ""), ("rev", 4.2, "half time ≤ 600 s"), ("play", 6, "")]
    legend = (f'<div class="lc-legend">{pill("play", "play")}<span>the world runs in real time</span>'
              f'{pill("rev", "review break")}<span>the world is paused</span></div>')
    rows = "".join(f'<div class="lc-row">{icon(sid, "pic lc-row-i")}<strong>{E(n)}</strong><div class="lc-bar">{bar(s)}'
                   f'<span class="lc-more2" aria-hidden="true">…</span></div></div>'
                   for sid, n, s in (("tabletennis", "Table tennis", tt), ("soccer_hsl", "Humanoid soccer", so)))
    return (f'<div class="lc-pause lc-pause--bars" style="--lc-at:59.6%">{head}<p class="lc-ql">{E(PAUSE_LINE)}</p>{legend}{rows}'
            f'<p class="lc-illu">Illustration: a stretch of each match, not to scale.</p></div>')


GPU_BADGE = ('<svg class="lc-gpu" viewBox="-17 -11 34 22" aria-hidden="true"><path d="M-9.67 -7.25v-2.6M-9.67 7.25v2.6M-4.83 -7.25v-2.6'
             'M-4.83 7.25v2.6M0 -7.25v-2.6M0 7.25v2.6M4.83 -7.25v-2.6M4.83 7.25v2.6M9.67 -7.25v-2.6M9.67 7.25v2.6" stroke="#7FAEE6" '
             'stroke-width="1.7" stroke-linecap="round" fill="none"/><rect x="-14.5" y="-7.25" width="29" height="14.5" rx="2.6" '
             'fill="#1F5A9E"/><text x="0" y="0" dy=".36em" text-anchor="middle" font-size="10.3" font-weight="700" fill="#fff">GPU</text></svg>')
# R1: the four steps named after the ring's segments (same order and colours as the ring)
RSTEPS = [  # ring segment, colour class, frame, chip, saved?, sentence
    ("Code", "b1", "sc_prep.jpg", "writes v1", False,
     "Before the match (30 min to 2 h), the agent writes its first program, v1, and tests it in its Practice Arena."),
    ("Train", "b1", "sc_dev_grey.jpg", "trains policies", False,
     "It can also train policies there. In 12 of the 18 sports its seat has a GPU for training."),
    ("Play match", "b2", "sc_play1.jpg", "v1 plays", True,
     "The match runs in real time in the Competition Arena. The world does not wait: v1 controls the robots."),
    ("Review & fix", "b3", "sc_review_grey.jpg", "fixes → v2", False,
     "Play pauses. The agent watches its opponent and the field, reflects on its programs and decides what to change: v2 plays next."),
]


def steps_ring(site: Site) -> str:
    cols = []
    for i, (title, col, frame, chip, saved, line) in enumerate(RSTEPS):
        src = site.vasset("img/paper/fig3/" + frame)
        over = f'<span class="lc-big">{I_PAUSE}</span>' if title.startswith("Review") else ""
        badge = GPU_BADGE if title == "Train" else ""
        cols.append(f'<li class="lc-step lc-step--{col}"><span class="lc-n">{i + 1}</span>'
                    f'<span class="lc-pill lc-pill--{col}">{E(title)}{badge}</span>'
                    f'<span class="lc-frame"><img src="{src}" alt="" loading="lazy">{over}'
                    f'<span class="lc-chip">{I_SAVE if saved else ""}{E(chip)}</span></span><p>{E(line)}</p></li>')
    note = (f'<p class="lc-save"><span class="lc-savei">{I_SAVE}</span>Play match and Review &amp; fix repeat until the match ends; '
            f'every version that plays is saved for Checkpoint Evaluation.</p>')
    return f'<ol class="lc-steps lc-steps--ring">{"".join(cols)}</ol>{note}'


def section(site: Site) -> str:
    import ring  # noqa: PLC0415
    if choice(site) == "full":
        return section_full(site)
    if ring.choice(site) == "lifecycle":
        sub = SUBS.get(os.environ.get("EO_LC_SUB", str(site.cfg.get("lc_sub") or "1")), SUBS["1"])
        return f"""
<section class="chap pg pgm pgm--steps pgm--ring" data-inview id="lifecycle" data-snav="One match">
  <div class="wrap">
    <header class="ch-head lc-head"><h2>Agent Lifecycle &amp; Learning</h2>
      <div class="lc-sub"><h3>One match</h3><p>{E(sub)}</p></div></header>
    <div class="lc-rgrid"><div class="lc-rleft">{ring.ring(site)}<p class="lc-rcap">The agent loop</p></div>
      <div class="lc-rright">{steps_ring(site)}{pause(site).replace("--lc-at:59.6%", "--lc-at:87.5%")}</div></div>
  </div>
</section>"""
    return section_steps(site)


def section_steps(site: Site) -> str:
    sub = SUBS.get(os.environ.get("EO_LC_SUB", str(site.cfg.get("lc_sub") or "1")), SUBS["1"])
    return f"""
<section class="chap pg pgm pgm--steps" data-inview id="lifecycle" data-snav="One match">
  <div class="wrap">
    <header class="ch-head lc-head"><h2>Agent Lifecycle &amp; Learning</h2>
      <div class="lc-sub"><h3>One match</h3><p>{E(sub)}</p></div></header>
    {steps(site)}
    {pause(site)}
  </div>
</section>"""
