"""The paper teaser's agent loop ring (Figure 1, top left: Code -> Train (GPU) -> Play match -> Review & fix around the
agent) on the site, from its own source (data/paper/fig1.html = figure_scripts/fig1/fig1_final.html), recoloured for the
dark page; wording, order and direction unchanged (SITELAYOUT 11-26, design variants; off by default).

site.json ring (EO_RING): "" = off; "lifecycle" = R1, the lead visual of #lifecycle beside the four steps (named after
the ring's segments); "measure" = R2, in the middle of #measure between How the Agent Builds It and What the System Can
Do, in place of the two flow arrows.
"""
from __future__ import annotations

import os
import re

from layout import ROOT, E, Site

DARK = {  # paper colour -> dark page
    'stroke="#1F5A9E" stroke-width="1.7"': 'stroke="#7FAEE6" stroke-width="1.7"',  # GPU badge pins
}


def choice(site: Site) -> str:
    v = os.environ.get("EO_RING", site.cfg.get("ring") or "")
    if not v:  # home layout R2 puts the ring in What we measure (Chi 11-30)
        v = "measure" if os.environ.get("EO_HOME_LAYOUT", site.cfg.get("home_layout") or "").strip().upper() == "R2" else ""
    return v if v in ("lifecycle", "measure") else ""


def _src() -> str:
    return (ROOT / "data" / "paper" / "fig1.html").read_text(encoding="utf-8")


def ring(site: Site, cls: str = "") -> str:
    """The ring with the agent hub in its centre; scales with its box (font sizes in container units)."""
    s = _src()
    svg = re.search(r'<svg class="loop".*?</svg>', s, re.S).group(0)
    hub = re.search(r'<div class="hub">.*?</span></span></div>', s, re.S).group(0)
    syms = "".join(re.findall(r'<symbol id="chip[AB]".*?</symbol>', s, re.S))
    for a, b in DARK.items():
        svg = svg.replace(a, b)
    svg = re.sub(r'id="tp(\d)"', r'id="rg-tp\1"', svg).replace('href="#tp', 'href="#rg-tp')
    svg = svg.replace('<svg class="loop"', '<svg class="rg-loop" role="img" aria-label="The agent loop: Code, Train (on a GPU), '
                      'Play match, Review &amp; fix, around the agent"')
    syms = syms.replace('id="chipA"', 'id="rg-chipA"').replace('id="chipB"', 'id="rg-chipB"')
    hub = (hub.replace('class="hub"', 'class="rg-hub"').replace('href="#chipA"', 'href="#rg-chipA"')
           .replace('href="#chipB"', 'href="#rg-chipB"').replace('class="k"', 'class="rg-k"').replace('class="ab"', 'class="rg-ab"')
           .replace('class="more"', 'class="rg-more"'))
    return (f'<div class="rg{(" " + cls) if cls else ""}"><svg width="0" height="0" style="position:absolute" aria-hidden="true">'
            f'<defs>{syms}</defs></svg>{svg}{hub}</div>')


def caps(site: Site) -> str:
    """The teaser's four capabilities list (icons + names), recoloured."""
    s = _src()
    c = re.search(r'<div class="caps">.*?</span></div>', s, re.S).group(0)
    return c.replace('stroke="#1F2328"', 'stroke="currentColor"').replace('class="caps"', 'class="rg-caps"').replace('class="cap"', 'class="rg-cap"')
