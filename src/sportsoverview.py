"""The Sports page's Overview table (Chi 12-03): the paper's two sports tables as one native table.

Source: the paper at Overleaf main (2120be0, 2026-12-03): Table 1 "The 18 sports" (arxiv/sec/3_benchmark.tex,
tab:sports: Event, Sport, Body, Demands, GPU) and the appendix table "Match rules and seat conditions"
(arxiv/sec/9_appendix.tex, tab:sports-rules: Sport, Match rule, Prep, GPU, Timing). Rows, order and grouping follow
Table 1; every value is copied from the paper. Sport names are the site's (each links to its sport page)."""
from __future__ import annotations

from layout import E, Site, icon

# (event, sport id, body, demands, match rule, prep, gpu, timing)
ROWS = [
    ("Solo", "sprint", "G1", "Locomotion", "3 races", "2 h", True, "real time"),
    ("Solo", "hurdles", "G1", "Locomotion", "3 races", "2 h", True, "real time"),
    ("Solo", "javelin", "G1", "Throwing", "6 trials, the best valid mark counts", "2 h", True, "real time"),
    ("Solo", "stuntcar", "Stunt car", "Vehicle dynamics", "2 practice runs, then 3 scored runs", "0.5 h", False, "real time"),
    ("Duel", "badminton", "G1", "Interception", "One game to 11 points; a 2-point lead from 10–10, at most 15", "2 h", True, "real time"),
    ("Duel", "tabletennis", "G1", "Interception", "One game to 11 points with a lead of 2, or first to 15", "2 h", True, "real time"),
    ("Duel", "curling", "G1", "Friction (ice)", "4 ends of 5 stones per side, up to 3 extra ends; 1 h chess clock per side", "2 h", False, "turn-based"),
    ("Duel", "billiards", "G1", "Friction (cloth)", "One rack of eight-ball, at most 60 shots per side; 2 h chess clock per side", "2 h", False, "turn-based"),
    ("Duel", "tennis", "G1", "Interception, locomotion", "One tie-break game: first to 7 points with a lead of 2", "2 h", True, "real time"),
    ("Team", "soccer_hsl", "T1 ×3", "Locomotion, team play", "Two halves of 10 min; penalty shoot-out when a winner is needed", "2 h", True, "real time"),
    ("Team", "soccer_hsl_team", "T1 ×3", "Multi-agent team", "As humanoid soccer, with one agent per robot", "2 h", True, "real time"),
    ("Team", "soccer_ssl", "SSL ×11", "Team play", "Two halves of 5 min of playing time", "1 h", False, "real time"),
    ("Team", "basketball", "G1 ×3", "Throwing, contact", "16 check balls, 8 per team, within 8 min", "2 h", True, "real time"),
    ("Team", "amfootball", "T1 ×8", "Contact, team play", "Two halves of 10 min, 25 s play clock", "2 h", True, "real time"),
    ("Team", "baseball", "G1 ×5", "Interception, throwing", "2 innings, up to 2 extra innings", "2 h", True, "real time"),
    ("Team", "beachvolleyball", "G1 ×2", "Interception, team play", "One set to 15 points with a lead of 2; at 16–16 the next point wins", "2 h", True, "real time"),
    ("Race", "drone", "Quadrotor", "Flight dynamics", "Flights of 3 laps: a time trial of 3 rounds, heats of three drones, a four-drone final", "1 h", False, "real time"),
    ("Race", "racing", "Race car", "Vehicle dynamics", "One race of 10 laps, all players on the track together (7 cars); "
     "Continual: a series of three races of 6 cars, ranked by total points", "1 h", False, "real time"),
    # racing: the paper's row (arxiv/sec/9_appendix.tex:58) gives the Episodic race only; the Continual series is the
    # release's persistent task (sports/racing_full/sport.toml:11, 137, 178; data/sport_pages/racing.json championship)
]
EVENTS = ("Solo", "Duel", "Team", "Race")
# GPU column (Chi 12-03 evening): a check mark in the table's text colour where the seat has a GPU (inline SVG, so no
# font turns it into an emoji); CPU-only sports get an empty cell or a very faint dash (site.json so_cpu_mark: "" | "dash")
GPU_MARK = ('<svg class="so-g so-g--y" viewBox="0 0 12 12" role="img" aria-label="GPU">'
            '<path d="M2.4 6.4 4.9 8.9 9.8 3.3"/></svg>')
DASH_MARK = '<svg class="so-g so-g--n" viewBox="0 0 12 12" role="img" aria-label="CPU only"><path d="M3.6 6h4.8"/></svg>'
EMPTY_MARK = '<span class="so-cpu">CPU only</span>'   # read by screen readers only


def table(site: Site) -> str:
    dash = str(site.cfg.get("so_cpu_mark") or "").strip().lower() == "dash"
    CPU_MARK = DASH_MARK if dash else EMPTY_MARK
    import home  # noqa: PLC0415  (the paper's format marks)
    head = ('<thead><tr><th scope="col" class="so-sp">Sport</th><th scope="col">Robots</th><th scope="col">Demands</th>'
            '<th scope="col" class="so-match">Match</th><th scope="col">Timing</th><th scope="col" class="so-c so-prep">Prep</th>'
            '<th scope="col" class="so-c">GPU</th></tr></thead>')
    body = []
    for ev in EVENTS:
        rows = [r for r in ROWS if r[0] == ev]
        body.append(f'<tr class="so-ev"><th colspan="7" scope="colgroup"><span class="so-evl">{home.fmt_mark(ev.lower(), "fm so-fm")}{E(ev)} '
                    f'<small>{len(rows)}</small></span></th></tr>')
        for _, sid, bod, dem, rule, prep, gpu, timing in rows:
            s = site.sport_by_id.get(sid)
            if not s:
                continue
            name = (f'<a href="{site.sport_url(s)}">{icon(sid, "so-ic")}<span>{E(s["name"])}</span></a>')
            body.append(f'<tr><th scope="row" class="so-sp">{name}</th><td>{E(bod)}</td><td>{E(dem)}</td>'
                        f'<td class="so-match">{E(rule)}</td><td class="so-t">{E(timing)}</td>'
                        f'<td class="so-c so-prep">{E(prep)}</td><td class="so-c">{GPU_MARK if gpu else CPU_MARK}</td></tr>')
    cap = ("G1, T1: Unitree G1 and Booster T1 humanoids; SSL: Small Size League robot; the count is the robots of one player. "
           "Real time: the world advances at 1/1 speed. Prep: preparation time. ")
    cap = E(cap) + (f'<span class="so-key">{GPU_MARK.replace("so-g ", "so-g so-g--i ")} the seat has a GPU</span> '
                    + (f'<span class="so-key">{DASH_MARK.replace("so-g ", "so-g so-g--i ")} CPU only</span>' if dash
                       else '<span class="so-key">no mark: CPU only</span>'))
    return (f'<section class="so" id="overview" aria-labelledby="so-h"><h2 class="h3 so-h" id="so-h">Overview</h2>'
            f'<p class="so-hint" aria-hidden="true">Scroll sideways for all columns →</p>'
            f'<div class="so-tw" tabindex="0" role="region" aria-labelledby="so-h"><table class="so-tab">'
            f'<caption class="so-cap-sr">The 18 sports: robots, demands, match rule, timing, preparation time and GPU</caption>'
            f'{head}<tbody>{"".join(body)}</tbody></table></div><p class="so-cap">{cap}</p></section>' + STUCK_JS)


# while the header row is stuck under the nav, it masks the strip above it up to the top of the viewport (Chi 12-03)
STUCK_JS = ("<script>(()=>{const t=document.querySelector('.so-tab');if(!t)return;const h=t.querySelector('thead th');"
            "const f=()=>{const top=parseFloat(getComputedStyle(h).top)||0,r=h.getBoundingClientRect(),b=t.getBoundingClientRect();"
            "t.classList.toggle('is-stuck',getComputedStyle(h).position==='sticky'&&r.top<=top+1&&b.bottom>r.bottom+4)};"
            "addEventListener('scroll',f,{passive:true});addEventListener('resize',f);f()})()</script>")
