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
| Model parameter (home factor, decay, xG weight, ...) | challenger beats champion over at least 4 gameweeks out of sample: MAE at least 0.05 better on players with xP >= 3, no worse on our own 15; logged in `data/model_versions.csv` |
| New dashboard element | allowed at once when it is display-only (a warning or a column); it drives a decision only after the rule threshold |
| Remove a dashboard element | 6 gameweeks without use in a written rationale or without direction on the scoreboard |
| Erik's room to deviate | reviewed after 15 logged deviations (sign test and paired differences); until then: free inside the band, written reason and conviction score outside it |
| Recalibrate a stated probability | a probability class is more than 10 points off after 30 observations |

## Rule 21b (shadow): captain inside a tie band
Rule 21 stays binding until 21b passes the rule threshold. 21b is computed and logged every week next to it.
1. Candidates: outfield starters with tag nailed or likely.
2. Leader L = highest xP. Everyone within **1.0 xP** of L is tied with L (the band is a parameter under test).
3. Demoted inside the band: a player whose club has 3 or more of our starters, or whose club played in Europe within 3 days before kickoff (`data/europe_calendar.csv`).
4. Order inside the band: not demoted, then attacker over defender, then first penalty taker, then not the league leader's last captain (sword mode), then xP. P(>=10) becomes the first tie-break once `sim_points.py` exists.
5. Outside the band: captain L (rule 21).
State of the evidence (1 Dec, n=7 own gameweeks): rule 21 51 captain points, 21b 59 without penalty data, all of the
difference from GW12; with the penalty tie-break 21b picks Barry (2) in GW12, not Tavernier (10). Inconclusive.

## What the scoreboard tracks (`data/eval/scoreboard.csv`, one row per GW)
points v average v league mean · XI points left on the bench · captain points, loss against the best starter and
against the leader's captain · rule 21 v 21b · model MAE and bias v ep_next · model version.

## Backlog (order of work)
1. Done 1 Dec: pre-registration, evaluation, scoreboard, rule 21b shadow, Europe calendar file, skills and instructions.
2. Before GW16: `sim_points.py` (distribution per player: p10/p50/p90, P(>=10), P(<=2)); captain tab rebuilt with bands and warnings; decide board reads `data/forecasts`.
3. Before the TC decision (GW19 deadline, 1 Jan 2027): TC window ranked on P(>=10); 21b backtest on public history (vaastav archive).
4. January: xG-based team strength with time decay and a re-estimated home factor as challengers; opponent absences as a warning; calibration report; Weekly Board merged into the decide board; first 4-GW audit.
