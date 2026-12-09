# GW14 evaluation (auto) · model xp-1.0 · xp_gw14-18.csv · scores from fpl_2026-12-09T132214Z.json

**44 pts** v average 48 v league mean 47.1 · GW rank 6,542,283 · OR 597,822 · bench 23

## Decisions
| Decision | What we did | Result | Against the alternative |
|---|---|---|---|
| XI | 11 starters | 38 raw | 55 was possible from the 15: **17 left** |
| Captain | Haaland | 6 (x2) | best in XI Barry 8: **+2 missed**; leader's C Haaland 6: +0; field C Haaland 6 |
| Captain rules (shadow) | rule 21 → Tavernier · rule 21b → Barry (band of 7; decided by: attacker over defender > first penalty taker > not the leader's captain) | 2 v 8 | 21b minus 21: +6 |
| Bench | order as played | 23 on the bench | autosubs: 0 |

## Decision log rows for this GW (process and outcome are graded in the review chat)
| id | type | A | status | outcome |
|---|---|---|---|---|
| D1 | transfer | Roll (2 FT in GW15) | decided: roll (Erik, 5 Dec 07: | open |
| D2 | captain | Tavernier (rule 21, 5.87 HUL H), VC Haaland | decided (Erik): Haaland C / Is | open |
| D3 | xi | 4-3-3: Trafford; Hill, Muharemovic, Hall, De Cuyper; Tavernier, Gross, | decided: XI as A | open |
| D4 | bench | 1 Vuskovic 2 Odegaard 3 Iwobi, GK Tzolakis | decided (Erik): 1 Vuskovic 2 I | open |
| D5 | chip | No chip; TC1 held (GW15 Haaland CHE H is the model window) | decided: no chip | open |

## Our 15: forecast v actual
| Player | Role | xP | ep_next | Pts | Miss |
|---|---|---|---|---|---|
| Trafford (LEE) | XI | 5.34 | 5.0 | 2 | -3.3 |
| Hill (BOU) | XI | 5.66 | 7.5 | 1 | -4.7 |
| De Cuyper (BHA) | XI | 4.7 | 3.5 | 6 | +1.3 |
| Hall (NEW) | XI | 4.94 | 4.5 | 2 | -2.9 |
| Muharemović (LEE) | XI | 5.41 | 5.2 | 4 | -1.4 |
| Groß (BHA) | XI | 4.73 | 4.8 | 3 | -1.7 |
| Tavernier (BOU) | XI | 5.87 | 5.5 | 2 | -3.9 |
| Wirtz (LIV) | XI | 4.64 | 11.0 | 2 | -2.6 |
| Isak (LIV) | V | 5.27 | 4.2 | 2 | -3.3 |
| Haaland (MCI) | C | 5.87 | 5.2 | 6 | +0.1 |
| Barry (EVE) | XI | 5.58 | 6.2 | 8 | +2.4 |
| Tzolakis (HUL) | bench | 4.06 | 5.0 | 11 | +6.9 |
| Vuskovic (BHA) | bench | 4.31 | 4.5 | 9 | +4.7 |
| Iwobi (FUL) | bench | 3.89 | 1.8 | 1 | -2.9 |
| Ødegaard (ARS) | bench | 4.21 | 4.8 | 2 | -2.2 |

## Model check
- MAE on 94 players with xP ≥ 3: model 2.83 v ep_next 3.02; bias +0.25 (positive = too optimistic).
- Our 15: model 2.96 v ep_next 3.26.
- By position (MAE, bias, n): GK 2.64/-0.29/15 · DEF 2.75/+0.86/29 · MID 2.89/+0.1/40 · FWD 3.14/-0.1/10
- Clubs most over-forecast: BOU +3.23, FUL +2.61, NEW +2.35 · most under-forecast: BHA -1.31, NFO -2.73, MUN -3.82

## League
| Manager | GW | Total | Captain | Chip | Transfers (hit) | Bench |
|---|---|---|---|---|---|---|
| Jason Milton-Barker | 45 | 870 | Haaland 6 | – | 1 (0) | 14 |
| Erik de Kock | 44 | 849 | Haaland 6 | – | 0 (0) | 23 |
| Alex Imam | 64 | 849 | Calvert-Lewin 13 | – | 2 (0) | 22 |
| Richard Loveridge | 43 | 830 | Haaland 6 | – | 0 (0) | 13 |
| Billy Jeffries | 72 | 826 | B.Fernandes 16 | freehit | 0 (0) | 4 |
| Kelvin Muturi | 30 | 813 | Silva 1 | – | 1 (0) | 18 |
| R.W. de Kock | 56 | 766 | Calvert-Lewin 13 | – | 1 (0) | 20 |
| Thomas Holmes | 39 | 762 | Haaland 6 | – | 1 (0) | 17 |
| Lawrence al-Hafez | 31 | 747 | Ødegaard 2 | – | 0 (0) | 18 |
| Robert Gold | 47 | 737 | Calvert-Lewin 13 | – | 2 (4) | 13 |

One week is one observation. Lessons go to strategy/lessons.md with their evidence count; rules and model parameters change only at the thresholds in strategy/learning-loop.md.
