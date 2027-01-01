# GW18 evaluation (auto) · model xp-1.1 · xp_gw18-22.csv · scores from fpl_2027-01-01T055226Z.json

**53 pts** v average 56 v league mean 65.8 · GW rank 6,490,557 · OR 608,289 · bench 20

## Decisions
| Decision | What we did | Result | Against the alternative |
|---|---|---|---|
| XI | 11 starters | 51 raw | 68 was possible from the 15: **17 left** |
| Captain | Haaland | 2 (x2) | best in XI Barnes 15: **+13 missed**; leader's C Haaland 2: +0; field C Haaland 2 |
| Captain rules (shadow) | rule 21 → Haaland · rule 21b → Haaland (top xP, alone in the band) | 2 v 2 | 21b minus 21: +0 |
| Match check (shadow) | no swap | - | +0 |
| Transfer | Barry → N.Jackson | N.Jackson 2 v Barry 1 | this GW +1 (judge over the horizon, not one week) |
| Bench | order as played | 20 on the bench | autosubs: 0 |

## Decision log rows for this GW (process and outcome are graded in the review chat)
| id | type | A | status | outcome |
|---|---|---|---|---|
| D1 | transfer | Barry -> N.Jackson (AVL): 1 FT, bank £0.5, 1 FT into GW19 (recommended | decided (Erik): A, Barry -> N. | open |
| D2 | captain | Haaland (rule 21, 6.71, EVE A Tue 20:15 UK); vice: Tavernier 5.53 | decided (Erik): A, C Haaland / | open |
| D3 | xi | 4-3-3: Trafford; De Cuyper, Vuskovic, Silva, Hill; Tavernier, Barnes,  | decided (Erik): A, his own lin | open |
| D4 | bench | 1 Gross 2 Gibbs-White 3 Muharemovic, GK Tzolakis | decided (Erik): A, 1 Gross 2 G | open |

## Our 15: forecast v actual
| Player | Role | xP | ep_next | Pts | Miss |
|---|---|---|---|---|---|
| Trafford (LEE) | XI | 4.78 | 4.4 | 6 | +1.2 |
| De Cuyper (BHA) | XI | 4.93 | 7.4 | 2 | -2.9 |
| Silva (BOU) | XI | 5.18 | 4.8 | 9 | +3.8 |
| Hill (BOU) | XI | 4.98 | 5.2 | 0 | -5.0 |
| Vuskovic (BHA) | XI | 4.63 | 6.4 | 4 | -0.6 |
| Barnes (NEW) | XI | 5.13 | 8.0 | 15 | +9.9 |
| Tavernier (BOU) | V | 5.53 | 2.0 | 1 | -4.5 |
| Ødegaard (ARS) | XI | 4.89 | 5.4 | 4 | -0.9 |
| Haaland (MCI) | C | 6.71 | 9.0 | 2 | -4.7 |
| Calvert-Lewin (LEE) | XI | 4.77 | 6.0 | 6 | +1.2 |
| N.Jackson (AVL) | XI | 4.76 | 6.8 | 2 | -2.8 |
| Tzolakis (HUL) | bench | 5.01 | 5.6 | 0 | -5.0 |
| Groß (BHA) | bench | 4.62 | 5.4 | 5 | +0.4 |
| Gibbs-White (NFO) | bench | 4.91 | 3.4 | 9 | +4.1 |
| Muharemović (LEE) | bench | 4.59 | 4.0 | 6 | +1.4 |

## Model check
- MAE on 87 players with xP ≥ 3: model 3.06 v ep_next 3.09; bias -0.28 (positive = too optimistic).
- Our 15: model 3.23 v ep_next 3.57.
- By position (MAE, bias, n): GK 2.0/+0.59/17 · DEF 3.22/+0.52/26 · MID 3.29/-1.46/34 · FWD 3.67/+0.2/10
- Clubs most over-forecast: HUL +3.63, IPS +2.69, ARS +1.53 · most under-forecast: AVL -1.32, LIV -2.62, LEE -4.15

## Match facts
The two biggest misses of our 15 (GW18 minutes, xG and points from `data/audit/player_gw.csv`, differences GW17 to GW18).
- **Haaland (captain), EVE 0-0 MCI, Tue 29 Dec:** 90 minutes, 0.18 xG, 0 xA, 2 points (x2). City created 0.52 xG from nine shots, Everton 0.81 from eleven; no penalty, no red card. The rest doubt did not come true; the match was a low-chance draw. Source: [The Analyst, 29 Dec](https://theanalyst.com/articles/everton-0-0-man-city-stats-stalemate-offers-arsenal-chance-six-points-top).
- **Tavernier (vice-captain) and Hill, CRY 0-2 BOU, Wed 30 Dec:** Tavernier started on the bench and came on for Kroupi at 63' (27 min, 0.04 xG, 0.30 xA, 1 point); Hill was replaced by Diakité at 45' (44 min, a head clash with Disasi in the first half; 0 points, one yellow card). Bournemouth kept a clean sheet (Silva 9). Goals Brooks 72', Kluivert 90+2' (pen). Source: [Crystal Palace match report, 30 Dec](https://www.cpfc.co.uk/news/match-reports/report-palace-v-bournemouth/).
- For the record: Gibbs-White scored on our bench (9, 0.47 xG); Barnes 15 (two goals on 0.74 xG) was the best starter.

## Board audit
1. **Used in the written rationale:** the pre-registration captain (Haaland 6.71, alone in the band), the level band for the line-up swaps (-0.4 and -0.3), the transfer table (every move level) and the win chances of the match check. Not used: the realistic-total line (about 49 before the captain) was shown but the final block quoted "realistic about 55".
2. **Warnings:** red rest warning on Haaland was answered (five predicted line-ups) and pointed the right way on minutes (90). BOU x3 was accepted: 10 points from three, lost through minutes (bench start, half-time injury), not through a bad result. Four on 4 yellows: none booked. Logged in `data/signals_log.csv`.
3. **Inconsistent numbers:** the pre-LOCKED block of 29 Dec 11:55 UTC and this evaluation read `xp_gw18-22.csv`, the earlier blocks `xp_gw18-27.csv`; the GW18 numbers are the same in both. `learn.py` picks the newest xP file, not the one named in the brief: harmless here, a trap when horizons differ.
4. **Proposal (to `strategy/lessons.md`):** in a week with three matches in eight days, show the predicted start chance of each starter next to the minutes table and mark any starter under 85% amber. Evidence count 1 (Tavernier 80%, bench start).

## League
| Manager | GW | Total | Captain | Chip | Transfers (hit) | Bench |
|---|---|---|---|---|---|---|
| Jason Milton-Barker | 93 | 1204 | Haaland 2 | freehit | 0 (0) | 5 |
| Alex Imam | 85 | 1136 | Haaland 2 | – | 0 (0) | 22 |
| Erik de Kock | 53 | 1135 | Haaland 2 | – | 1 (0) | 20 |
| Richard Loveridge | 59 | 1122 | Haaland 2 | – | 2 (0) | 6 |
| Kelvin Muturi | 85 | 1109 | Haaland 2 | – | 2 (0) | 8 |
| Billy Jeffries | 65 | 1096 | Palmer 3 | bboost | 1 (0) | 0 |
| Thomas Holmes | 67 | 1076 | Haaland 2 | – | 0 (0) | 3 |
| Robert Gold | 55 | 1064 | N.Jackson 2 | – | 1 (0) | 8 |
| R.W. de Kock | 44 | 1006 | João Pedro 5 | – | 1 (0) | 9 |
| Lawrence al-Hafez | 52 | 973 | B.Fernandes 8 | – | 1 (0) | 7 |

One week is one observation. Lessons go to strategy/lessons.md with their evidence count; rules and model parameters change only at the thresholds in strategy/learning-loop.md.
