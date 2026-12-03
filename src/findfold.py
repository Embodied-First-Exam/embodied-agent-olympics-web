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
    return (f'<mi>S</mi><mo>(</mo><msub><mi>A</mi><mrow>{a}</mrow></msub><mo>,</mo>'
            f'<msub><mi>B</mi><mrow>{b}</mrow></msub><mo>)</mo>')


I, I1 = "<mi>i</mi>", "<mi>i</mi><mo>+</mo><mn>1</mn>"
HALF = '<mfrac><mn>1</mn><mn>2</mn></mfrac>'
PHI = (_m(f'<msub><mi>&phi;</mi><mi>A</mi></msub><mo>(</mo><mi>i</mi><mo>)</mo><mo>=</mo>'
          f'{HALF}<mo>[</mo>{_S(I1, I)}<mo>&minus;</mo>{_S(I, I)}<mo>]</mo><mo>+</mo>'
          f'{HALF}<mo>[</mo>{_S(I1, I1)}<mo>&minus;</mo>{_S(I, I1)}<mo>]</mo>'))
GAIN = _m('<mtext>gain of A from its own updates</mtext><mo>=</mo><munderover><mo>&sum;</mo><mrow><mi>i</mi><mo>=</mo><mn>1</mn>'
          '</mrow><mn>6</mn></munderover><msub><mi>&phi;</mi><mi>A</mi></msub><mo>(</mo><mi>i</mi><mo>)</mo>')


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
          'share against the other agent. This split is an exploratory analysis, defined after the first offline games '
          'had been seen.</p>')
    + sec("The formula",
          PHI
          + '<ul class="fd-defs">'
            '<li><b>A</b> and <b>B</b>: the two agents of a series; <b>A<sub><i>i</i></sub></b> is version <i>i</i> of A.</li>'
            '<li><b>S(A<sub><i>i</i></sub>, B<sub><i>j</i></sub>)</b>: A&rsquo;s mean goal share when its version <i>i</i> plays '
            'version <i>j</i> of B. Goal share is A&rsquo;s share of the regulation goals of a game (0.5 when no goal is '
            'scored); the mean is over the eight offline games of that pairing.</li>'
            '<li><b>&phi;<sub>A</sub>(<i>i</i>)</b>: what A&rsquo;s update <i>i</i> (from version <i>i</i> to <i>i</i>+1) earns. '
            'A&rsquo;s step is measured twice, once with B still at version <i>i</i> and once with B already at version '
            '<i>i</i>+1, and the two are averaged (a two-factor Shapley value).</li>'
            '<li><b>&phi;<sub>B</sub>(<i>i</i>)</b>: the same for B&rsquo;s update <i>i</i>, with A held at version <i>i</i> and '
            'at <i>i</i>+1. It is written in A&rsquo;s score, so B&rsquo;s own gain is &minus;&phi;<sub>B</sub>(<i>i</i>).</li></ul>'
          + GAIN
          + '<p>B&rsquo;s gain is the sum of &minus;&phi;<sub>B</sub>(<i>i</i>). The two sums add up exactly to the change of '
            'A&rsquo;s head-to-head score from S(A<sub>1</sub>, B<sub>1</sub>) to S(A<sub>7</sub>, B<sub>7</sub>).</p>')
    + sec("A worked example",
          '<p>GPT-6.2 Astra (A) against Gemini 4 Carbon (B), the middle panel. The first two versions of each side give '
          'S(A<sub>1</sub>, B<sub>1</sub>) = 0.482, S(A<sub>2</sub>, B<sub>1</sub>) = 0.870, S(A<sub>1</sub>, B<sub>2</sub>) = 0.415 '
          'and S(A<sub>2</sub>, B<sub>2</sub>) = 0.846. Astra&rsquo;s first update earns '
          '&frac12;(0.870 &minus; 0.482) + &frac12;(0.846 &minus; 0.415) = +0.409. Carbon&rsquo;s first update, in Astra&rsquo;s score, is '
          '&frac12;(0.415 &minus; 0.482) + &frac12;(0.846 &minus; 0.870) = &minus;0.046, a gain of +0.046 for Carbon. Over all six '
          'updates Astra earns +0.83 [0.44, 1.24] and Carbon +0.40 [0.08, 0.75]. Astra&rsquo;s head-to-head share goes from '
          '0.48 (version 1 against version 1) to 0.92 (version 7 against version 7): +0.83 &minus; 0.40 = +0.43, the same change '
          'up to rounding.</p>')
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
    + sec("How it was measured",
          '<p>The saved versions are replayed offline, without model access and on public seeds that no live match used. '
          'The versions of the two agents meet in the 19 pairings of the 7 &times; 7 grid whose version numbers differ by '
          'at most one, eight games per pairing (four seeds, both seat orders), and every version plays the fixed '
          'references. Intervals are 95 % percentile bootstrap intervals over seeds and seat orders (10,000 draws).</p>')
    + sec("How to read the panels",
          '<p>One panel per pair of agents, each line in the colour of its agent: read the end of each top line as that '
          'agent&rsquo;s total gain against the other, then the bottom row to see whether its versions also got better '
          'against opponents that do not change.</p>')
    + '</div>')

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

FOLDS = {"co-adaptation": CO_ADAPTATION, "update-loop": UPDATE_LOOP, "across-matches": ACROSS}
