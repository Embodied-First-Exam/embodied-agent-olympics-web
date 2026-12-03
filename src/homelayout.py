"""Home page order variants (SITELAYOUT 11-26, design variants for Chi; off by default).

site.json home_layout (EO_HOME_LAYOUT): "" = today's order; "R" = results first, then one "How it works" chain;
"R2" (Chi 11-30) = R with What we measure moved up between the boards and Findings (its ring in the middle column,
ring "measure"), Findings grouped by the same four capabilities; "E" = explain first (a short Two formats explainer,
architecture, one match), then the boards.
Both variants also use: the review rhythm as part of the One match figure (cadence, default "a" here), the Open
framework closing section (Figure 2 placement "pa"), the season section with the paper's measured curve only (the
sketched "Getting stronger?" panel and its example match tiles are left out), and the site's words on every page
(vocab, applied by build.py to the written pages).
"""
from __future__ import annotations

import os
import re

from layout import E, Site
import paperfig
import paperfigs
import platpage


def choice(site: Site) -> str:
    v = os.environ.get("EO_HOME_LAYOUT", site.cfg.get("home_layout") or "").strip().upper()
    return v if v in ("R", "R2", "E") else ""


# ---------------------------------------------------------------- two formats (from the figure's Across matches panel)
FOLD = "M1 3 Q1 1.5 2.5 1.5 H8.5 L10.5 3.8 H21.5 Q23 3.8 23 5.3 V15.5 Q23 17 21.5 17 H2.5 Q1 17 1 15.5 Z"


def folders(kind: str) -> str:
    """Three folders as in the figure: Episodic = an empty folder every match; Continual = one folder, carried and filling."""
    out = []
    for i in range(3):
        x = 2 + i * 38
        out.append(f'<path d="{FOLD}" transform="translate({x} 4) scale(1.15)" class="tf-fold"/>')
        if kind == "cont":
            for j in range(i + 1):
                out.append(f'<path d="M{x + 5} {12 + j * 4.2} h{10 + (j % 2) * 4}" class="tf-line"/>')
            if i < 2:
                out.append(f'<path d="M{x + 29} 15 h6" class="tf-arr"/><path d="M{x + 32.6} 12 l3 3 l-3 3" class="tf-arr"/>')
    return f'<svg class="tf-svg" viewBox="0 0 118 28" aria-hidden="true">{"".join(out)}</svg>'


FORMATS = [  # id, name, line, what it tests (paper Sec. 3, Across matches)
    ("epi", "Episodic", "Every match starts from a fresh workspace.",
     "Tests what an agent builds from scratch and adjusts within one match."),
    ("cont", "Continual", "One workspace carries through a season of matches, with the agent's memory, its session history "
     "and the referee log, statistics and video of its earlier matches.",
     "Tests improvement across matches."),
]


def formats_card(wide: bool = False) -> str:
    rows = "".join(f'<div class="tf-row"><div class="tf-k"><strong>{E(n)}</strong>{folders("cont" if k == "cont" else "epi")}</div>'
                   f'<p>{E(l)} <b>{E(t)}</b></p></div>' for k, n, l, t in FORMATS)
    head = (f'<div class="tf-head"><span class="tf-t">{"" if wide else "Two formats"}</span><span class="tf-m">'
            '<i>match 1</i><i>match 2</i><i>match 3</i></span></div>')
    return (f'<div class="tf{" tf--wide" if wide else ""}">{head}{rows}'
            '<p class="tf-foot">In both formats every match starts in a fresh world.</p></div>')


def formats_section(site: Site) -> str:
    """Variant E: a short explainer before the boards."""
    return f"""
<section class="pg pgfm" data-inview id="formats" data-snav="Two formats">
  <div class="wrap">
    <header class="ch-head"><h2>Two formats</h2>
      <p>Each sport holds two competitions among the agents, one in each format. The two leaderboards below follow them.</p></header>
    {formats_card(wide=True)}
  </div>
</section>"""


def season_section(site: Site, with_formats: bool) -> str:
    """One season: the paper's measured curve; variant R puts the two formats beside it (the season is the Continual
    format), variant E (formats explained earlier) lists what carries over instead."""
    if with_formats:
        left = f'<div class="g2-p tf-p">{formats_card()}</div>'
        lead = ("Across a season the agent keeps its workspace and receives the referee log, statistics and video of its earlier matches. Checkpoint Evaluation reruns the program saved after each match against fixed opponents, or alone on new seeds in solo and race sports. Over a season, three of six agents measurably improve against the fixed opponents.")
    else:
        items = "".join(f"<li>{E(x)}</li>" for x in ("Code", "Trained weights", "Notes and memory", "Session history",
                                                       "Referee log, statistics and video of earlier matches"))
        left = (f'<div class="g2-p tf-p"><div class="g2-q"><strong>Carried into every next match</strong>'
                f'<span>In the Continual format one workspace carries through the season</span></div>'
                f'<ul class="tf-carry">{items}</ul><p class="tf-foot">Each match still starts in a fresh world.</p></div>')
        lead = ("Across a season the agent keeps its workspace and receives the referee log, statistics and video of its earlier matches. Checkpoint Evaluation reruns the program saved after each match against fixed opponents, or alone on new seeds in solo and race sports. Over a season, three of six agents measurably improve against the fixed opponents.")
    return f"""
<section class="pg pgs" data-inview id="season" data-snav="One season">
  <div class="wrap">
    <header class="ch-head lc-head lc-head--s"><div class="lc-sub"><h3>One season</h3><p>{lead}</p></div></header>
    <figure class="g2 g2--v">
      <div class="g2-panels">{left}
        <div class="g2-p g2-p--measured">
          <div class="g2-q"><strong>Three of six agents improve</strong><span>Share of points against the same fixed opponents after each match of the season</span></div>
          <div class="g2-chart g2-chart--m">{paperfigs.season_mini()}</div>
        </div>
      </div>
      <p class="note g2-note">The paper's measured season curves, from Checkpoint Evaluation: frozen programs, no model calls.</p>
    </figure>
  </div>
</section>"""


# ---------------------------------------------------------------- Figure 2 placements a / b / c
def _fw_links(site: Site) -> str:
    """Code, Docs and arXiv: shown only when public (site.json links set and not in links_pending); until then hidden
    placeholders keep their place in the markup (a still can reveal them)."""
    links, pending = site.cfg.get("links") or {}, site.cfg.get("links_pending") or {}
    out = []
    for key, label in (("code", "Code"), ("docs", "Docs"), ("paper", "arXiv")):
        href = links.get(key)
        if href and key not in pending:
            out.append(f'<a class="btn btn--ghost" href="{E(href)}" target="_blank" rel="noopener">{label} <span class="ext">↗</span></a>')
        else:
            out.append(f'<span class="btn btn--ghost is-soon" data-fw-link hidden>{label} · at release</span>')
    return f'<div class="fw-links">{"".join(out)}</div>'


WAYS = [  # title, line, link (path, label) or None
    ("Enter a model", "The same two formats, open to any model at any time. Wheeled Soccer opens first; more sports will follow.",
     ("leaderboard/#open-soccer_ssl", "Open ranking →")),
    ("Add a sport", "A sport is a plugin: its world and physics, the actions, the referee and the observations.", None),
    ("Check a result", "Every match writes a match record; a separate judge replays and checks it before the result counts.", None),
]


def framework_close(site: Site) -> str:
    """Placement a: a closing home section above the footer: the framework large, the ways in as buttons (Code and Docs
    hidden until public through site.json links / links_pending, like the hero's entries)."""
    t, _ = paperfig.choice(site, 2)
    lines = "".join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b, _ in WAYS)
    btns = (f'<a class="btn btn--light" href="{site.url("leaderboard/#open-soccer_ssl")}">Enter a model on the open board →</a>'
            + _fw_btn(site, "docs", "Add a sport · docs") + _fw_btn(site, "code", "Code") + _fw_btn(site, "docs", "Docs") + platpage.pointer(site, "close"))
    return f"""
<section class="pg pgfw pgfw--close" data-inview id="framework" data-snav="Open framework">
  <div class="wrap">
    <header class="ch-head"><h2>Open to new players and new sports</h2>
      <p>One framework hosts every match and enforces its timing and rules. Players and sports plug into a sport-independent core, so a new player or a new sport leaves the rest unchanged.</p></header>
    <div class="fw-grid">
      <div class="fw-fig">{paperfig.fig2(site, t or "t2", cap=False)}</div>
      <div class="fw-ways"><ul>{lines}</ul></div>
    </div>
    <div class="fw-links">{btns}</div>
  </div>
</section>"""


def _fw_btn(site: Site, key: str, label: str) -> str:
    links, pending = site.cfg.get("links") or {}, site.cfg.get("links_pending") or {}
    href = links.get(key)
    if href and key not in pending:
        return f'<a class="btn btn--ghost" href="{E(href)}" target="_blank" rel="noopener">{E(label)} <span class="ext">↗</span></a>'
    return f'<span class="btn btn--ghost is-soon" data-fw-link hidden>{E(label)} · when public</span>'


def framework_pointer(site: Site) -> str:
    """Placement b: one line on the home page (under the architecture diagram) pointing to the Leaderboard page."""
    return (f'<p class="fw-ptr">Players and sports plug into one sport-independent framework: '
            f'<a class="link" href="{site.url("leaderboard/#open-soccer_ssl")}">how a new model enters →</a></p>')


def framework_leaderboard(site: Site) -> str:
    """Placement b: the framework next to "How a new model enters" in the Leaderboard page's open board."""
    t, _ = paperfig.choice(site, 2)
    ways = "".join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b, _ in WAYS[:3])
    return (f'<div class="fw-lb"><h3 class="lb-h3">How a new model plugs in</h3><div class="fw-grid fw-grid--lb">'
            f'<div class="fw-fig">{paperfig.fig2(site, t or "t2")}</div><div class="fw-ways"><ul>{ways}</ul>{_fw_links(site)}</div></div></div>')


def framework_screen(site: Site) -> str:
    """Placement c: #architecture becomes two screens under one heading: who plays (seats and arenas) / what hosts the
    match (the framework)."""
    t, _ = paperfig.choice(site, 2)
    parts = "".join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b in (
        ("Core", "Sport-independent: runs the phases and clocks, queues the commands and keeps the match record."),
        ("Sport", "A plugin: the world and its physics, the actions, the referee and the observations."),
        ("Player", "A model with its harness, working from its own isolated seat with fixed compute and time."),
        ("Judge", "Replays and checks the match record before the result counts.")))
    return f"""
<section class="pg pgfw pgfw--arch" data-inview id="framework" data-snav="Framework">
  <div class="wrap">
    <header class="ch-head"><span class="fw-kick">Agent–Environment Architecture · 2 / 2</span><h2 class="fw-h2b">What hosts the match: the framework</h2>
      <p>One framework hosts every match and enforces its timing and rules. Players and sports plug into a sport-independent core, so a new player or a new sport leaves the rest unchanged.</p></header>
    <div class="fw-grid fw-grid--arch"><div class="fw-fig">{paperfig.fig2(site, t or "t2", cap=False)}</div><div class="fw-ways"><ul>{parts}</ul></div></div>
  </div>
</section>"""


# ---------------------------------------------------------------- the site's words on every page (variants only)
VOCAB = [  # (pattern, replacement): the paper's fixed opponents are not the practice player; the sport pages name the arena
    (r"fixed practice opponents", "fixed opponents"),
    (r"with a full practice copy of the ([a-z]+(?: world)?)", r"with a Practice Arena (a full copy of the \1)"),
    (r"with a practice copy of the match world", "with a Practice Arena (a full copy of the match world)"),
    (r">Practice arena<", ">Practice Arena<"), (r">Competition arena<", ">Competition Arena<"),
    (r">Agent workspace<", ">Workspace<"), (r"Practice arena · unscored", "Practice Arena · unscored"),
    (r"tests it in the practice arena", "tests it in the Practice Arena"),
]


def vocab_on(site: Site) -> bool:
    v = os.environ.get("EO_VOCAB", site.cfg.get("vocab") or "")
    return v == "site" or bool(choice(site))


def vocab(html: str) -> str:
    for a, b in VOCAB:
        html = re.sub(a, b, html)
    return html
