# 12 — The learning loop: findings and plan (1 Dec 2026)

Erik's brief (1 Dec): keep the strategy, make the mechanism self-learning: what the dashboards show, how it is
computed, how each weekly decision is checked, and learn from what went right as well as wrong. Go given the same day.
The full research report is in the project chat "GW12" (1 Dec); this file keeps what we act on.

## Findings we act on
1. **GW12's captain was a thin edge plus bad luck, not a strong opponent.** Newcastle were 17th on xG difference after
   11 games (Squawka, Planet Football); in the match Brighton made 1.73 xG to 1.01, of which 0.79 was the penalty that
   decided it (ESPN). The process error: a defender captained on 0.59-1.08 xP, inside what the model cannot resolve,
   with three starters from the same club and a written rotation warning that had no consequence.
2. **The model is near what is achievable** (MAE 2.24 v ep_next 2.52 on GW2-12; a perfect model sits near 1.9-2.0 MAE
   per FPL Review's own analysis). The decision rule used a point estimate as if it were exact.
3. **We did not settle decisions automatically.** `decisions.csv` had the structure; nothing computed captain v best
   starter, XI points left, or model error per week. Now `scripts/learn.py eval` does.
4. **Erik's conviction calls are 5 from 5** (GW7, GW9, GW10 x2, GW12). Too few to call skill; logged from now with a
   conviction score and reviewed after 15. Forecasting research (Blattberg & Hoch 1990) favours model plus manager over either.
5. **Missing pieces, cheap to build:** a points distribution per player with P(>=10), a Europe/rest flag (the FPL API
   has no European fixtures: `data/europe_calendar.csv`), xG-based team strength, a home factor re-estimated on recent seasons.
6. **A warning without a rule is decoration.** Every warning on a board is tied to a gate or removed.

## Corrections to what Claude said earlier
- The 21b counterfactual for GW12 depends on the penalty tie-break: with it the rule picks Barry (2), without it
  Tavernier (10). So 21b is not shown to have saved GW12. It runs in shadow.
- Europe: the best recent study finds no team-level effect after European games; the effect runs through rotation.
  It is a minutes warning, not an xP correction.

## Done on 1 Dec
`scripts/learn.py` (prereg, eval, captain-backtest) · `strategy/learning-loop.md` (cycle, thresholds, rule 21b shadow,
backlog) · `data/forecasts/`, `data/eval/` (GW12 evaluated, GW13 pre-registered) · `data/model_versions.csv`,
`data/signals_log.csv`, `data/europe_calendar.csv`, `docs/dashboard/CHANGELOG.md` · five columns added to
`data/decisions.csv` · rules v3.3 · CLAUDE.md v3.2 · the three skills · the scheduled task "FPL learning loop".

## Second pass on 1 Dec (the rest of the plan)
Built: `scripts/sim_points.py`, `learn.py calibration`, `scripts/backtest_captain_history.py`, decide board v2
(`docs/dashboard/decide/`), `docs/learning-loop-runbook.md`, `docs/audits/2026-12.md`.
What the tests found, against expectation:
- No model challenger improved on the champion (the model already blended xG into team strength; the research assumed goals only).
- The attacker tie-break is not shown to add captain points on 159 past gameweeks; rule 21b stays shadow.
- A haul probability does not separate top captain candidates; it is shown, corrected, and not used to rank.
- The archive's xP column leaks the result; the history backtest uses a leak-free form forecast instead.
Open items: the backlog in strategy/learning-loop.md.
