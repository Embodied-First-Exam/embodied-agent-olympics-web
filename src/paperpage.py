"""/paper/ (Chi 12-04): the paper hosted on the site until it has a public archive page: title, authors and affiliations
as on its first page, the abstract (from the PDF), Open PDF / Download, an inline viewer (on phones the first page as an
image), and the BibTeX entry of the code repository's Citation. site.json paper_page; the PDF is assets/paper/."""
from __future__ import annotations

import os

from layout import E, Site, page

PDF = "paper/embodied-olympics.pdf"
P1 = "paper/embodied-olympics-p1.jpg"
TITLE = "Embodied Olympics: Benchmarking Agentic Robots in Real-Time Competition"
# the author block of the paper's first page (Overleaf main adf3db4): name, affiliation numbers, marks
AUTHORS = [("Chi Gui", "1", "*"), ("Pingyue Zhang", "1", "*"), ("Kangrui Wang", "1", "*"), ("Changhe Chen", "1", "*"),
           ("Qineng Wang", "1", "§"), ("Zihan Wang", "1", ""), ("Yining Hong", "2", ""), ("Yuejiang Liu", "2", ""),
           ("Jiajun Wu", "2", ""), ("Guanya Shi", "3", ""), ("Ruohan Zhang", "1", ""), ("Manling Li", "1", "")]
AFFIL = [("1", "Northwestern University"), ("2", "Stanford University"), ("3", "Carnegie Mellon University")]
ABSTRACT = (
    "Coding agents show potential to control robots, yet existing evaluations score a single attempt at a fixed task. "
    "They leave open whether agents can do so in real-time competition against adapting opponents and improve their "
    "systems through play. We introduce Embodied Olympics, a benchmark in which coding agents build, run, and revise "
    "robot control systems in 18 sports, 16 of them played in real time, on six simulated embodiments. Agents command "
    "the robots at the low level and must engineer everything above it themselves, from perception to decisions, within "
    "fixed time and compute budgets. They compete in two formats: Episodic, where every match starts from a fresh "
    "workspace, and Continual, where code, trained weights and experience carry over from match to match. Checkpoint "
    "Evaluation replays saved programs against fixed opponents to separate an agent’s own improvement from its "
    "opponents’ changes. Fable 5.2 leads seven frontier agents with 12 of the 16 Episodic gold medals, and its "
    "programs win 43% of games against our strongest scripted opponent. Agents often read their opponents, but few act "
    "on it: they analyze the opponent correctly in 66% of seat-matches, change their program in 26%, and field a change "
    "that wins more points in 4%. Agents can improve their systems across matches: three of six improve over a "
    "Continual season, and against the RoboCup champions’ software GPT-6.2 Astra loses its first five matches and "
    "then wins the last two. They co-adapt: in seven-match series among three strong agents, both sides of every pair "
    "gain from their own updates. Their self-assessment is weak: they claim gains after 78% of 321 updates, but only "
    "13% are measured better. Embodied Olympics provides a standing test of autonomous engineering and "
    "self-improvement in real-time competition.")
# the code repository's README, section Citation
BIBTEX = ("@misc{embodiedolympics2026,\n"
          "  title   = {Embodied Olympics: Benchmarking Agentic Robots in Real-Time Competition},\n"
          "  author  = {Chi Gui and Pingyue Zhang and Kangrui Wang and Changhe Chen and Qineng Wang and Zihan Wang and "
          "Yining Hong and Yuejiang Liu and Jiajun Wu and Guanya Shi and Ruohan Zhang and Manling Li},\n"
          "  year    = {2026}\n"
          "}")


def on(site: Site) -> bool:
    v = os.environ.get("EO_PAPER_PAGE", str(site.cfg.get("paper_page") or ""))
    return v.strip().lower() in ("1", "true", "on", "yes")


def href(site: Site) -> str:
    """Where a Paper link goes: site.json hero_buttons.paper.href when set (a later public archive page), else /paper/."""
    h = ((site.cfg.get("hero_buttons") or {}).get("paper") or {}).get("href")
    return h or (site.url("paper/") if on(site) else "")


def paper_page(site: Site):
    pdf = site.asset(PDF)
    authors = ", ".join(f'<span class="pp-au">{E(n)}<sup>{E(a)}{E(m)}</sup></span>' for n, a, m in AUTHORS)
    affil = "".join(f'<span><sup>{E(k)}</sup>{E(v)}</span>' for k, v in AFFIL)
    body = f"""
<section class="phead pp-head"><div class="wrap">
  <p class="kicker">Paper (PDF)</p>
  <h1 class="pp-title">{E(TITLE)}</h1>
  <p class="pp-authors">{authors}</p>
  <p class="pp-affil">{affil}</p>
  <p class="pp-marks"><span><sup>*</sup> Equal contribution</span> <span><sup>§</sup> Core contributor</span></p>
  <div class="pp-btns"><a class="btn pp-b pp-b--pri" href="{pdf}" target="_blank" rel="noopener">Open PDF</a>
    <a class="btn pp-b" href="{pdf}" download="embodied-olympics.pdf">Download</a></div>
</div></section>
<section class="band pp-band"><div class="wrap">
  <h2 class="pp-h">Abstract</h2>
  <p class="pp-abs">{E(ABSTRACT)}</p>
  <div class="pp-viewer">
    <object class="pp-obj" data="{pdf}#view=FitH" type="application/pdf" aria-label="The paper (PDF)">
      <p class="pp-fallback">This browser does not show the PDF inline. <a href="{pdf}" target="_blank" rel="noopener">Open PDF</a></p>
    </object>
    <a class="pp-p1" href="{pdf}" target="_blank" rel="noopener"><img src="{site.asset(P1)}" alt="First page of the paper" width="1000" height="1415" loading="lazy">
      <span class="btn pp-b pp-b--pri">Open PDF</span></a>
  </div>
  <h2 class="pp-h">BibTeX</h2>
  <div class="pp-bib"><pre id="pp-bibtex">{E(BIBTEX)}</pre><button type="button" class="btn pp-b pp-copy" data-copy="pp-bibtex">Copy</button></div>
</div></section>
<script>document.querySelectorAll("[data-copy]").forEach(function(b){{b.addEventListener("click",function(){{var t=document.getElementById(b.dataset.copy).textContent;
(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){{b.textContent="Copied";setTimeout(function(){{b.textContent="Copy"}},1600)}},function(){{var r=document.createRange();r.selectNodeContents(document.getElementById(b.dataset.copy));var s=getSelection();s.removeAllRanges();s.addRange(r)}})}})}});</script>"""
    return "paper/", page(site, path="paper/", title="Agentic Robots in Real-Time Competition", body=body,
                          description="Paper: Embodied Olympics, Benchmarking Agentic Robots in Real-Time Competition. "
                                      "Abstract, authors, PDF and BibTeX for the real-time embodied agent benchmark.")
