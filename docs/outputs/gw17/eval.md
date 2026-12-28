# GW17 evaluation (auto) · model xp-1.0 · xp_gw17-22.csv · scores from fpl_2026-12-28T172052Z.json

**61 pts** v average 60 v league mean 66.2 · GW rank 5,927,624 · OR 398,543 · bench 13

## Decisions
| Decision | What we did | Result | Against the alternative |
|---|---|---|---|
| XI | 11 starters | 49 raw | 55 was possible from the 15: **6 left** |
| Captain | Haaland | 12 (x2) | best in XI Haaland 12: **+0 missed**; leader's C Haaland 12: +0; field C Haaland 12 |
| Captain rules (shadow) | rule 21 → Haaland · rule 21b → Barry (band of 3; decided by: attacker over defender > not the leader's captain) | 12 v 2 | 21b minus 21: -10 |
| Match check (shadow) | Vuskovic for Hill | 8 v 4 | +4 |
| Transfer | Iwobi → Barnes | Barnes 2 v Iwobi 2 | this GW +0 (judge over the horizon, not one week) |
| Transfer | Isak → Calvert-Lewin | Calvert-Lewin 2 v Isak 2 | this GW +0 (judge over the horizon, not one week) |
| Bench | order as played | 13 on the bench | autosubs: 0 |

## Decision log rows for this GW (process and outcome are graded in the review chat)
| id | type | A | status | outcome |
|---|---|---|---|---|
| D1 | transfer | Isak -> Calvert-Lewin (LEE £6.5) + Iwobi -> Barnes (NEW £6.6): 2 FT, n | decided (Erik): A, both transf | open |
| D2 | captain | Haaland (rule 21, 6.37, NEW A Sat 20:00 UK); vice: Barry 5.59 on the n | decided (Erik): A, C Haaland / | open |
| D3 | xi | 3-4-3: Tzolakis; De Cuyper, Silva, Hill; Gross, Barnes, Gibbs-White, O | decided (Erik): A (saved: Erik | open |
| D4 | bench | 1 Vuskovic 2 Tavernier 3 Muharemovic, GK Trafford (the model's order;  | decided (Erik): A, 1 Vuskovic  | open |

## Our 15: forecast v actual
| Player | Role | xP | ep_next | Pts | Miss |
|---|---|---|---|---|---|
| Tzolakis (HUL) | XI | 4.91 | 5.0 | 4 | -0.9 |
| De Cuyper (BHA) | XI | 5.42 | 5.8 | 10 | +4.6 |
| Silva (BOU) | XI | 4.83 | 5.2 | 2 | -2.8 |
| Hill (BOU) | XI | 4.79 | 5.2 | 4 | -0.8 |
| Groß (BHA) | XI | 5.1 | 5.2 | 3 | -2.1 |
| Barnes (NEW) | XI | 4.93 | 9.4 | 2 | -2.9 |
| Gibbs-White (NFO) | XI | 5.36 | 5.6 | 2 | -3.4 |
| Ødegaard (ARS) | XI | 5.08 | 4.4 | 6 | +0.9 |
| Haaland (MCI) | C | 6.37 | 8.4 | 12 | +5.6 |
| Calvert-Lewin (LEE) | XI | 5.0 | 7.0 | 2 | -3.0 |
| Barry (EVE) | V | 5.59 | 3.8 | 2 | -3.6 |
| Trafford (LEE) | bench | 4.44 | 5.4 | 2 | -2.4 |
| Vuskovic (BHA) | bench | 4.74 | 5.0 | 8 | +3.3 |
| Tavernier (BOU) | bench | 4.5 | 3.6 | 2 | -2.5 |
| Muharemović (LEE) | bench | 4.33 | 5.4 | 1 | -3.3 |

## Model check
- MAE on 86 players with xP ≥ 3: model 2.42 v ep_next 2.37; bias +0.56 (positive = too optimistic).
- Our 15: model 2.81 v ep_next 3.15.
- By position (MAE, bias, n): GK 2.27/-0.24/15 · DEF 2.53/+0.48/28 · MID 2.06/+1.04/33 · FWD 3.51/+0.41/10
- Clubs most over-forecast: EVE +2.64, NFO +2.58, LEE +2.4 · most under-forecast: BHA -1.13, TOT -1.62, AVL -3.28

## League
| Manager | GW | Total | Captain | Chip | Transfers (hit) | Bench |
|---|---|---|---|---|---|---|
| Jason Milton-Barker | 79 | 1111 | Haaland 12 | – | 4 (0) | 18 |
| Erik de Kock | 61 | 1082 | Haaland 12 | – | 2 (0) | 13 |
| Richard Loveridge | 61 | 1063 | Haaland 12 | – | 0 (0) | 27 |
| Alex Imam | 54 | 1051 | Thiago 2 | wildcard | 0 (0) | 7 |
| Billy Jeffries | 59 | 1031 | Groß 3 | – | 1 (0) | 6 |
| Kelvin Muturi | 57 | 1024 | Thiago 2 | freehit | 0 (0) | 12 |
| Thomas Holmes | 65 | 1009 | Haaland 12 | – | 3 (0) | 13 |
| Robert Gold | 87 | 1009 | Rogers 5 | bboost | 1 (0) | 0 |
| R.W. de Kock | 75 | 962 | Rogers 5 | bboost | 2 (4) | 0 |
| Lawrence al-Hafez | 64 | 921 | B.Fernandes 6 | – | 3 (0) | 13 |

One week is one observation. Lessons go to strategy/lessons.md with their evidence count; rules and model parameters change only at the thresholds in strategy/learning-loop.md.
