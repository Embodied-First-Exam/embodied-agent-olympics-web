#!/usr/bin/env python3
"""Write data/paper/replay_coverage.json: how many match-replay games the paper's replay Bradley-Terry fit counts.

    python3 tools/replay_coverage.py <rg_facts.json>

<rg_facts.json> is the output of the authors' analysis that fitted the replay ratings of the paper's Overall figure
(the 'replay' ratings in data/paper/overall_F2g.json). The script copies its coverage block for the two formats and
stops unless that file's ratings and match counts equal overall_F2g.json's, so the counts belong to the fit the site
draws. The paper states the same totals (appendix, Replay coverage)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "paper" / "replay_coverage.json"
F2G = ROOT / "data" / "paper" / "overall_F2g.json"
KEYS = {"episodic": "episodic_new", "continual": "continual_new"}  # the analysis' names for the final (re-run included) fit
NAMES = {"fable52-cc322": "Fable 5.2", "astra-sub": "GPT-6 Astra", "opus": "Opus 5.5", "gemini": "Gemini", "kimi": "Kimi",
         "deepseek-flash-sh": "DeepSeek", "glm-flash-sh": "GLM"}


def main(src: Path) -> None:
    facts = json.loads(src.read_text(encoding="utf-8"))
    f2g = json.loads(F2G.read_text(encoding="utf-8"))["strength_elo"]
    out = {"about": ("Match replays counted by the replay Bradley-Terry fit of the paper's Overall figure (the replay ratings "
                     "in overall_F2g.json): official matches with at least one counted replay game, the counted games, and "
                     "games per replayed match (six planned: three new seeds, each in both seat orders). Copied by "
                     "tools/replay_coverage.py from the analysis output that holds the fit (rg_facts.json, coverage."
                     "episodic_new / continual_new), after checking its ratings and match counts equal overall_F2g.json. "
                     "Paper: appendix 'Replay coverage' (162 of 210 and 156 of 190 matches; 1,833 games, 926 and 907; "
                     "all six count in 146 and 145).")}
    for mode, key in KEYS.items():
        cov, st, f = facts["coverage"][key], facts["strength"][key], f2g[mode]
        if cov["official_matches"] != f["official_matches"]:
            raise SystemExit(f"{mode}: {cov['official_matches']} official matches in the analysis v {f['official_matches']} in overall_F2g.json")
        for e, v in f["replay"]["cell"]["models"].items():
            a = st[NAMES[e]]
            if (a["replay"], a["replay_ci"]) != (v["elo"], v["elo_ci"]) or (a["official"], a["official_ci"]) != tuple(f["official"]["models"][e].values()):
                raise SystemExit(f"{mode} {e}: the analysis' ratings differ from overall_F2g.json: not the same fit")
        gpm = {int(k): v for k, v in cov["games_per_replayed_match"].items()}
        if sum(gpm.values()) != cov["matches_with_replays"] or sum(k * v for k, v in gpm.items()) != cov["replay_games"]:
            raise SystemExit(f"{mode}: games per match do not add up")
        out[mode] = {"official_matches": cov["official_matches"], "matches_with_replays": cov["matches_with_replays"],
                     "replay_games": cov["replay_games"], "games_planned_per_match": 6, "seeds_per_match": 3,
                     "games_per_replayed_match": {str(k): gpm[k] for k in sorted(gpm)},
                     "matches_all_six": gpm.get(6, 0),
                     "per_sport": {s: {k: v[k] for k in ("official_matches", "with_replays", "replay_games")} for s, v in cov["per_sport"].items()}}
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(OUT.relative_to(ROOT), {m: (out[m]["matches_with_replays"], out[m]["replay_games"]) for m in KEYS})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]))
