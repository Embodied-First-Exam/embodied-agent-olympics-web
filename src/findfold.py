"""Findings page: longer explanations inside the "More on this" folds of Part 3 (Chi 12-03), written from the paper at
Overleaf main 8152f41: sec/5_5_adaptive.tex (subsubsections 'Do agents improve ... across matches?', 'Do agents
co-adapt ...', 'How do agents improve their systems?'), sec/9_app_series.tex (Offline games, Update decomposition,
Level against the fixed references, Measured outcomes of updates) and sec/4_protocol.tex (Checkpoint Evaluation).
The worked example's cell values come from the paper's own data file for that series (the release folder's
cross-play games of GPT-6.2 Astra v Gemini 4 Carbon, read by figure_scripts/series1130/decomp.py, which reproduces
the paper's +0.8312 and +0.3968). The formula is MathML (rendered by the browser, no script)."""
from __future__ import annotations


def _m(x: str) -> str:
    return f'<math display="block" class="fd-math">{x}</math>'


def _S(a: str, b: str) -> str:
    """S(A_a, B_b) in MathML."""
    return (f'<mi>S</mi><mo stretchy="false">(</mo><msub><mi>A</mi><mrow>{a}</mrow></msub><mo>,</mo>'
            f'<msub><mi>B</mi><mrow>{b}</mrow></msub><mo stretchy="false">)</mo>')


I, I1 = "<mi>i</mi>", "<mi>i</mi><mo>+</mo><mn>1</mn>"
HALF = '<mfrac><mn>1</mn><mn>2</mn></mfrac>'
PHI = (_m(f'<msub><mi>&phi;</mi><mi>A</mi></msub><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo><mo>=</mo>'
          f'{HALF}<mo stretchy="false">[</mo>{_S(I1, I)}<mo>&minus;</mo>{_S(I, I)}<mo stretchy="false">]</mo><mo>+</mo>'
          f'{HALF}<mo stretchy="false">[</mo>{_S(I1, I1)}<mo>&minus;</mo>{_S(I, I1)}<mo stretchy="false">]</mo>'))
# phones: the same formula on two lines (MathML has no line breaking in browsers)
PHI_PH = (_m(f'<msub><mi>&phi;</mi><mi>A</mi></msub><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo><mo>=</mo>'
             f'{HALF}<mo stretchy="false">[</mo>{_S(I1, I)}<mo>&minus;</mo>{_S(I, I)}<mo stretchy="false">]</mo>')
          + _m(f'<mspace width="2.2em"></mspace><mo>+</mo>{HALF}<mo stretchy="false">[</mo>{_S(I1, I1)}<mo>&minus;</mo>{_S(I, I1)}<mo stretchy="false">]</mo>'))
PHI_BOTH = f'<div class="fd-math-w">{PHI}</div><div class="fd-math-p">{PHI_PH}</div>'
GAIN = _m('<mtext>gain of A from its own updates</mtext><mo>=</mo><munderover><mo movablelimits="false">&sum;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn>'
          '</mrow><mn>6</mn></munderover><msub><mi>&phi;</mi><mi>A</mi></msub><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo>')


def sec(title: str, body: str) -> str:
    return f'<h4 class="fd-fh">{title}</h4>{body}'


CO_ADAPTATION = (
    '<div class="fd-fold">'
    + sec("What the top row measures",
          '<p>Three agents play each other in seven-match series of wheeled soccer, and both agents of a series change their '
          'programs after every match. The program an agent carries from match <i>i</i> into match <i>i</i>+1 is its '
          '<b>version <i>i</i></b>, so each agent has versions 1 to 7. A result between two updating agents reflects the '
          'updates of both. The top row splits the change of the head-to-head score into the part each agent&rsquo;s own '
          'updates earn: an agent&rsquo;s curve at version <i>k</i> is what its updates 1 to <i>k</i> have earned, in goal '
          'share against the other agent. How the split is computed: under the Competitive Self-Improvement score above.</p>')
    + sec("Fixed references (bottom row)",
          '<p>Each agent&rsquo;s versions 1 to 7 of the series also play three opponents that never change: L2 and L3, two of the '
          'three scripted wheeled-soccer opponents of rising strength that we wrote (L1 &lt; L2 &lt; L3), and the software '
          'of the RoboCup Small Size League champions. Each curve is one agent&rsquo;s version against these three, never '
          'against the other agent of the series. Its level is the mean goal share over the three, with equal weight: 0.5 '
          'means as many goals as the opponent, 1 means every goal. Four games per reference and version, twelve per point.</p>'
          '<p>The two rows answer different questions. The top row is the gain against this particular opponent, which '
          'changes too; the bottom row is the level against opponents that stay the same. Against Gemini 4 Carbon, the '
          'versions of GPT-6.2 Astra also rise against the references, from 0.46 to 0.79 (+0.33 [0.13, 0.54]), and those of '
          'Carbon from 0.41 to 0.64 (+0.23 [0.13, 0.34]). In the series of Fable 5.2 and Gemini 4 Carbon the agents gain '
          '+0.81 and +0.45 against each other, and their level against the references shows no measurable change (+0.07 '
          '[&minus;0.12, 0.29] and 0.00 [&minus;0.11, 0.15]). The strongest versions are near the ceiling against L2 and L3.</p>')
    + sec("How to read the panels",
          '<p>One panel per pair of agents, each line in the colour of its agent: read the end of each top line as that '
          'agent&rsquo;s total gain against the other, then the bottom row to see whether its versions also got better '
          'against opponents that do not change.</p>')
    + '</div>')


# Competitive Self-Improvement score (Chi 12-04): the paper's numbers (sec/5_5_adaptive.tex, 'Agents improve against each
# other ...': 0.12 [0.08, 0.15], 0.09 [0.07, 0.13], 0.07 [0.03, 0.12] per update) and definition (sec/9_app_series.tex,
# sec:app-decomp, 'Competitive Self-Improvement score').
CSI = [("GPT-6.2 Astra", 0.12, 0.08, 0.15), ("Claude Fable 5.2", 0.09, 0.07, 0.13), ("Gemini 4 Carbon", 0.07, 0.03, 0.12)]
CSI_F = _m('<msub><mtext>CSI</mtext><mi>m</mi></msub><mo>=</mo><mfrac><mn>1</mn><mrow><mo stretchy="false">|</mo><msub><mi>&Oscr;</mi><mi>m</mi></msub><mo stretchy="false">|</mo></mrow></mfrac>'
           '<munder><mo movablelimits="false">&sum;</mo><mrow><mi>o</mi><mo>&isin;</mo><msub><mi>&Oscr;</mi><mi>m</mi></msub></mrow></munder>'
           '<mfrac><mn>1</mn><mrow><mi>K</mi><mo>&minus;</mo><mn>1</mn></mrow></mfrac>'
           '<munderover><mo movablelimits="false">&sum;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn></mrow><mrow><mi>K</mi><mo>&minus;</mo><mn>1</mn></mrow></munderover>'
           '<msub><mi>&phi;</mi><mrow><mi>m</mi><mo stretchy="false">|</mo><mi>o</mi></mrow></msub><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo>')


def _im(x: str) -> str:
    """Inline MathML (legends, table cells): the same glyphs and spacing as the display formulas."""
    return f'<math class="fd-im">{x}</math>'


def _cell(a: str, b: str) -> str:
    return _im(_S(a, b))


GRID = ('<table class="csi-grid" aria-label="The four pairings behind one update step">'
        '<thead><tr><th></th><th>B at version <i>i</i></th><th>B at version <i>i</i>+1</th></tr></thead><tbody>'
        f'<tr><th>A at version <i>i</i></th><td>{_cell(I, I)}</td><td>{_cell(I, I1)}</td></tr>'
        f'<tr><th>A at version <i>i</i>+1</th><td>{_cell(I1, I)}</td><td>{_cell(I1, I1)}</td></tr>'
        '</tbody></table>'
        '<p class="csi-gridcap">A&rsquo;s update <i>i</i> is the step down each column; B&rsquo;s update <i>i</i> is the step '
        'across each row. Each side&rsquo;s step is measured in both columns (or rows) and the two are averaged.</p>')



CSI_FOLD = (
    '<div class="fd-fold">'
    + sec("How the versions were replayed",
          '<p>The saved versions are replayed offline, without model access and on public seeds that no live match used. '
          'The versions of the two agents meet in the 19 pairings of the 7 &times; 7 grid whose version numbers differ by '
          'at most one, eight games per pairing (four seeds, both seat orders). Intervals are 95 % percentile bootstrap '
          'intervals over seeds and seat orders (10,000 draws). The decomposition was defined after the first offline games '
          'had been seen. B&rsquo;s update is scored the same way in A&rsquo;s score, so B&rsquo;s own gain is '
          '&minus;&phi;<sub>B</sub>(<i>i</i>); the gains of the two sides add up exactly to the change of the head-to-head score '
          'from S(A<sub>1</sub>, B<sub>1</sub>) to S(A<sub>7</sub>, B<sub>7</sub>).</p>')
    + '</div>')


def csi_block() -> str:
    """How we measure co-adaptation (Chi 12-04, second round): the Competitive Self-Improvement score written out in the
    default view (problem, step 1 the formula for one update with its legend and the 2 x 2 table of the four replayed
    pairings, step 2 the score, a worked number, the three values with their intervals, the status); only the replay
    details folded. Sources: sec/5_5_adaptive.tex (update decomposition, CSI values), sec/9_app_series.tex (sec:app-decomp,
    Competitive Self-Improvement score). Worked number: +0.83 over six updates against Gemini 4 Carbon (about 0.14 each)
    and +0.58 against Fable 5.2 (about 0.10 each); their mean is GPT-6.2 Astra's 0.12."""
    rows = "".join(f'<tr><th scope="row">{n}</th><td>{v:.2f}</td><td>[{lo:.2f}, {hi:.2f}]</td></tr>' for n, v, lo, hi in CSI)
    S_ij = _im(_S("<mi>i</mi>", "<mi>j</mi>"))
    A_up = _im('<msub><mi>A</mi><mi>i</mi></msub><mo>&rarr;</mo><msub><mi>A</mi><mrow><mi>i</mi><mo>+</mo><mn>1</mn></mrow></msub>')
    PHI_A = _im('<msub><mi>&phi;</mi><mi>A</mi></msub><mo stretchy="false">(</mo><mi>i</mi><mo stretchy="false">)</mo>')
    O_m, K, M = _im('<msub><mi>&Oscr;</mi><mi>m</mi></msub>'), _im('<mi>K</mi>'), _im('<mi>m</mi>')
    cite = ('<cite title="Lloyd S. Shapley, A Value for n-Person Games. Contributions to the Theory of Games, Volume II, '
            'Annals of Mathematics Studies 28, 1953.">Shapley, 1953</cite>')
    return (
        '<div class="csi" id="csi">'
        '<h4 class="csi-h">How we measure it: the Competitive Self-Improvement score (CSI)</h4>'
        '<p class="csi-p csi-kind">An exploratory metric. It credits each update with a two-factor Shapley decomposition.</p>'
        '<p class="csi-p">When both agents update between matches, a change in the score comes from both sides&rsquo; updates.</p>'
        '<p class="csi-step">Step 1 &middot; One update</p>' + PHI_BOTH
        + '<div class="csi-row csi-row--1"><ul class="csi-legend">'
          f'<li><b>{S_ij}</b>: mean goal share of A&rsquo;s version <i>i</i> against B&rsquo;s version <i>j</i>, replayed offline.</li>'
          f'<li><b>{A_up}</b>: A&rsquo;s update after match <i>i</i>.</li>'
          '<li><b>First bracket</b>: the effect of A&rsquo;s update, measured against B&rsquo;s old version.</li>'
          '<li><b>Second bracket</b>: the same, against B&rsquo;s new version.</li>'
          f'<li><b>{PHI_A}</b>: the average of the two: what A&rsquo;s own update contributed. It is the two-factor Shapley value '
          f'of A&rsquo;s update ({cite}): the average over the two orders in which the two updates can be applied.</li></ul>'
        + f'<div class="csi-gridbox">{GRID}</div></div>'
        + '<p class="csi-step">Step 2 &middot; The score</p>'
        + '<div class="csi-row csi-row--2"><div class="csi-col">' + CSI_F
        + '<ul class="csi-legend">'
          f'<li><b>{O_m}</b>: the opponents of agent {M} that also update.</li>'
          f'<li><b>{K}</b>: versions per series (7, so 6 updates).</li>'
          '<li>In words: the average contribution of one own update, in goal share, over all updates and opponents.</li></ul>'
        + '<p class="csi-p csi-ex">Example: against Gemini 4 Carbon, GPT-6.2 Astra&rsquo;s six updates earn +0.83 goal share in all, about '
          '0.14 per update; against Claude Fable 5.2 they earn +0.58, about 0.10 per update. The mean of the two, 0.12, is its CSI.</p></div>'
        + '<div class="csi-col csi-col--res"><p class="csi-p csi-res">All three are positive: each agent gains from its own updates. '
          'The intervals overlap.</p>'
        + f'<table class="csi-tab"><thead><tr><th scope="col">Agent</th><th scope="col">CSI per update</th><th scope="col">95 % interval</th></tr></thead><tbody>{rows}</tbody></table></div></div>'
        + '<p class="csi-p csi-status">The score is conditional: on the sport and its scoring, on the opponents an agent faces, and on '
          'the level it starts from. This edition has one sport, three agents and one series per pair, so we report it as an index, '
          'without treating it as a measure of ability.</p>'
        + f'<details class="fd-more"><summary>Replay details</summary>{CSI_FOLD}</details></div>')


UPDATE_LOOP = (
    '<div class="fd-fold">'
    + sec("What &ldquo;measured better&rdquo; means",
          '<p>An update is the step from the program an agent holds at the end of one match to its program at the end of '
          'the next. Checkpoint Evaluation replays both programs, without model access, against the same fixed opponents '
          '(the scripted opponents L1 to L3 and, where the sport has one, the practice player; in the wheeled-soccer series '
          'the fixed references above), or alone on the same seeds in solo and race sports. The update is measured better '
          'when the 95 % interval of the change excludes zero; in solo and race sports the change must also exceed 10 % of '
          'the sport&rsquo;s reference performance.</p>')
    + sec("Claims and measurements",
          '<p>The agent&rsquo;s claim comes from reading its notes and session for each update, by two LLM readers (a third '
          'on disagreements), with outcomes hidden from them. Of the 321 updates with a claim label and a measured change, '
          'the agent claims an improvement after 78 %; 16 % of the claimed ones and 4 % of the others are measured better '
          '(13 % of all 321).</p>')
    + '</div>')

ACROSS = (
    '<div class="fd-fold">'
    + sec("The two panels",
          '<p>(a) The level of each Continual agent&rsquo;s program after each match of its season: its share of points '
          'in replays against the same fixed opponents, with a 95 % band. (b) The three series against the champion '
          'software: each version an agent saves after a match plays the champion software in eight offline games; the '
          'score counts a win as 1 and a draw as 0.5, with 95 % intervals on the right.</p>')
    + '</div>')

AFTER = {"co-adaptation": csi_block}   # visible sub-blocks under a block's line (Chi 12-04)
FOLDS = {"co-adaptation": CO_ADAPTATION, "update-loop": UPDATE_LOOP, "across-matches": ACROSS}
