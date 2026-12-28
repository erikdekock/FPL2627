# The learning loop (v1, 1 Dec 2026)

The strategy is fixed (`strategy/strategy.md`, `chip-plan.md`). This file governs the mechanism around it: what we
predict, how we check it, and when anything is allowed to change. Origin: GW12 review and the research of 1 Dec 2026
(`docs/12-learning-loop.md`). Tool: `scripts/learn.py`.

## The weekly cycle (keyed to the API deadline, never to a weekday)
| When | What | Who | Written to |
|---|---|---|---|
| T-48h to T-4h | `learn.py prereg`: forecast log, model XI, captain by rule 21 and by 21b (shadow), warnings | scheduled task "FPL learning loop" or the decide chat | `data/forecasts/gwNN.csv`, `briefs/GWNN.md` |
| before LOCKED | one row per decision in `data/decisions.csv`: A, named B, EXP as a range with a probability, the warnings shown, a one-line pre-mortem; conviction score 1-5 when Erik deviates | decide chat | `data/decisions.csv` |
| T-3h | LOCKED and the screenshot check (rules 4a/4b) | Erik + decide chat | brief |
| after the deadline | picks v LOCKED from the API | scheduled task | brief |
| scores final (data_checked) | `learn.py eval`: every decision against its alternative, model error, shadow rules, league | scheduled task | `docs/outputs/gwNN/eval.md`, `data/eval/` |
| review chat | process x outcome grades, one thing to keep, one thing to prevent, proposals with evidence counts | review chat | `decisions.csv`, `lessons.md` |
| every 4th GW | audit: scoreboard, calibration, shadow rules and challengers against the thresholds | scheduled task + review chat | `docs/audits/` |

## Process and outcome are graded separately
A good decision can lose and a bad one can win. The review grades the process on what was known before the deadline
and the outcome on points against the named alternative. Before explaining a bad result, check the underlying numbers
(xG for and against, minutes): GW12's "strong opponent" was 17th on xG difference and Brighton made 1.73 xG to 1.01
(0.79 of it a penalty). An explanation without data is not a lesson.

## When something may change
| Change | Threshold |
|---|---|
| Lesson becomes a rule | the same pattern in at least 3 separate gameweeks AND a backtest with the same sign; never from one gameweek; only in the 4-GW audit or a Strategy review |
| Model parameter (home factor, decay, xG weight, ...) | challenger beats champion over at least 4 gameweeks out of sample: MAE at least 0.05 better on players with xP >= 2, rank correlation and top-10 points no worse, absolute bias no worse (lowering every forecast cuts MAE on skewed scores without ranking anyone better), no worse on our own 15; logged in `data/model_versions.csv` |
| New dashboard element | allowed at once when it is display-only (a warning or a column); it drives a decision only after the rule threshold |
| Remove a dashboard element | 6 gameweeks without use in a written rationale or without direction on the scoreboard |
| Erik's room to deviate | reviewed after 15 logged deviations (sign test and paired differences); until then: free inside the band, written reason and conviction score outside it |
| Recalibrate a stated probability | a probability class is more than 10 points off after 30 observations |

## Rule 21b (shadow): captain inside a tie band
Rule 21 stays binding. 21b is computed and logged every week next to it (`learn.py prereg`, the Captain tab).
1. Candidates: outfield starters with tag nailed or likely.
2. Leader L = highest xP. Everyone within **1.0 xP** of L is tied with L (the band is a parameter under test).
3. Inside the band, narrow step by step: no club stack (3+ of our starters) and no European match within 3 days (`data/europe_calendar.csv`) > attacker over defender > first penalty taker > not the league leader's last captain (sword mode) > xP.
4. Outside the band: captain L (rule 21).
5. Inside the band Erik chooses freely; the choice and his conviction score are logged. That is the practical use of the band today.

State of the evidence (1 Dec 2026):
- Own season, GW6-12 (n=7): rule 21 51 captain points; 21b 59 without the penalty step and 51 with it. All of the difference is GW12.
- Public history, 159 gameweeks 2021-26 (`docs/audits/captain-rule-backtest.md`, leak-free form forecast): "attacker inside a 1.0 band" scores −0.11 per gameweek against the top forecast, 95% interval −0.36 to +0.17. **Not shown to add points.** The club-stack, Europe and penalty steps cannot be tested on that data.
- Haul chance P(10+) was tried as the first tie-break and dropped: the simulation's top probabilities do not hold up (forecast 17-26%, happened 7-11%; `docs/audits/calibration.md`), and "highest P(10+)" captained worse than "highest xP" on GW2-12 (51 v 61).
Verdict: 21b does not meet the threshold and stays a shadow rule. What the evidence does support is the band itself: candidates within 1.0 xP are a coin flip, so GW12-type losses are variance, not a rule failure.

## Match check (shadow, since 28 Dec 2026)
Among players within 0.5 expected points, prefer the one whose team is at least 10 percentage points likelier to win. `learn.py prereg` prints the swap, `eval` settles it (`match_check_delta`). Evidence at the start: +0.65 points a pair (se 0.31, 9 of 12 weeks, GW6-17). Advice only; it becomes a rule in the audit after GW20 at the earliest, on weeks it was not built on. The same block prints the realistic total from `data/eval/calibration.json`.

## What the scoreboard tracks (`data/eval/scoreboard.csv`, one row per GW)
points v average v league mean · XI points left on the bench · captain points, loss against the best starter and
against the leader's captain · rule 21 v 21b · model MAE and bias v ep_next · model version.

## Backlog (order of work)
Done 1 Dec 2026: pre-registration, evaluation, scoreboard, rule 21b shadow, Europe calendar, skills and instructions; points simulation (`scripts/sim_points.py`) with ranges and recalibrated haul/blank chances; calibration report (`learn.py calibration`); captain-rule backtests (own season and public history); six model challengers backtested; decide board v2 (gameweek-independent template, band, ranges, flags, robustness check on 3/5/8 gameweeks, club and Europe chips).
Open:
1. Minutes: "nailed" players started 90% and played 60+ in 86% (GW2-12) while the model says 100%. A start cap lowers MAE (2.24 to 2.17) but only by lowering every forecast; it needs a version that improves ranking. Next audit.
2. Clean-sheet chances under 15% happened 41% of the time (n=56): check the weakest-defence end of team strength.
3. Transfers against their named alternative over the horizon, not one week: add to `learn.py eval` once GW13-16 are in (Hill v Van Hecke is the first case).
4. Deviations tally (Erik's conviction against option A) as a table in the 4-GW audit; decision after 15.
5. Weekly Board: merge into the decide board as a Learn tab (scoreboard, calibration, signals) and retire the old artifact.
6. Opponent absences as a display-only warning.
