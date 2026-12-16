# GW15 evaluation (auto) · model xp-1.0 · xp_gw15-19.csv · scores from fpl_2026-12-16T044239Z.json

**71 pts** v average 55 v league mean 72.6 · GW rank 2,000,115 · OR 498,717 · bench 29

## Decisions
| Decision | What we did | Result | Against the alternative |
|---|---|---|---|
| XI | 11 starters | 65 raw | 78 was possible from the 15: **13 left** |
| Captain | Haaland | 6 (x2) | best in XI Ødegaard 15: **+9 missed**; leader's C Haaland 6: +0; field C Haaland 6 |
| Captain rules (shadow) | rule 21 → Haaland · rule 21b → Haaland (band of 2; decided by: no club stack, no Europe within 3 days) | 6 v 6 | 21b minus 21: +0 |
| Bench | order as played | 29 on the bench | autosubs: 0 |

## Decision log rows for this GW (process and outcome are graded in the review chat)
| id | type | A | status | outcome |
|---|---|---|---|---|
| D1 | transfer | One FT: Wirtz -> Gibbs-White (NFO £8.0), bank £0.5, 2 FT in GW16 | decided (Erik, 11 Dec): roll,  | open |
| D2 | captain | Haaland (rule 21, 6.84 CHE H), VC De Cuyper | decided (Erik, 11 Dec): Haalan | open |
| D3 | xi | 3-4-3: Tzolakis; De Cuyper, Vuskovic, Hill; Gross, Odegaard, Wirtz, Ta | decided (Erik, 11 Dec): model  | open |
| D4 | bench | 1 Muharemovic 2 Hall 3 Iwobi, GK Trafford | decided (Erik, 11 Dec): 1 Hill | open |
| D5 | chip | Hold TC1 to GW16: Haaland HUL (H) (advice changed 11 Dec after the all | decided (Erik, 11 Dec): no chi | open |

## Our 15: forecast v actual
| Player | Role | xP | ep_next | Pts | Miss |
|---|---|---|---|---|---|
| Tzolakis (HUL) | XI | 5.29 | 6.2 | 10 | +4.7 |
| Vuskovic (BHA) | XI | 5.2 | 3.8 | 4 | -1.2 |
| De Cuyper (BHA) | XI | 5.95 | 3.5 | 2 | -4.0 |
| Hall (NEW) | XI | 4.11 | 4.0 | 9 | +4.9 |
| Groß (BHA) | XI | 5.43 | 3.0 | 10 | +4.6 |
| Tavernier (BOU) | XI | 4.51 | 5.2 | 2 | -2.5 |
| Wirtz (LIV) | XI | 4.55 | 8.2 | 3 | -1.6 |
| Ødegaard (ARS) | XI | 4.64 | 2.5 | 15 | +10.4 |
| Isak (LIV) | V | 4.95 | 2.8 | 2 | -3.0 |
| Haaland (MCI) | C | 6.84 | 6.2 | 6 | -0.8 |
| Barry (EVE) | XI | 4.72 | 4.2 | 2 | -2.7 |
| Trafford (LEE) | bench | 4.27 | 3.0 | 11 | +6.7 |
| Hill (BOU) | bench | 4.49 | 6.8 | 8 | +3.5 |
| Iwobi (FUL) | bench | 3.9 | 1.5 | 2 | -1.9 |
| Muharemović (LEE) | bench | 4.3 | 3.8 | 8 | +3.7 |

## Model check
- MAE on 96 players with xP ≥ 3: model 3.13 v ep_next 3.31; bias -0.23 (positive = too optimistic).
- Our 15: model 3.74 v ep_next 3.7.
- By position (MAE, bias, n): GK 3.52/-0.08/14 · DEF 2.98/+0.3/31 · MID 3.05/-0.64/41 · FWD 3.36/-0.43/10
- Clubs most over-forecast: IPS +3.41, MUN +1.43, CRY +1.08 · most under-forecast: LEE -2.48, HUL -2.71, AVL -7.0

## League
| Manager | GW | Total | Captain | Chip | Transfers (hit) | Bench |
|---|---|---|---|---|---|---|
| Jason Milton-Barker | 78 | 948 | Haaland 6 | – | 0 (0) | 5 |
| Erik de Kock | 71 | 920 | Haaland 6 | – | 0 (0) | 29 |
| Richard Loveridge | 82 | 912 | Haaland 6 | – | 1 (0) | 18 |
| Alex Imam | 54 | 903 | Haaland 6 | – | 0 (0) | 11 |
| Billy Jeffries | 65 | 891 | Haaland 6 | – | 2 (0) | 20 |
| Kelvin Muturi | 70 | 883 | Haaland 6 | – | 0 (0) | 6 |
| Thomas Holmes | 91 | 853 | Haaland 6 | – | 0 (0) | 3 |
| Robert Gold | 100 | 837 | N.Jackson 20 | – | 1 (0) | 8 |
| R.W. de Kock | 66 | 832 | De Cuyper 2 | – | 1 (0) | 4 |
| Lawrence al-Hafez | 49 | 796 | B.Fernandes 3 | freehit | 0 (0) | 6 |

One week is one observation. Lessons go to strategy/lessons.md with their evidence count; rules and model parameters change only at the thresholds in strategy/learning-loop.md.

## Match facts (auto, Wed 16 Dec)
The two biggest misses of our 15 (actual minus xP), numbers from the FPL API (`data/audit/player_gw.csv`, GW15 deltas) and match reports.
- **Ødegaard +10.4 (15 on 4.64; XI).** ARS 4-1 BOU (Sun 13 Dec). 90 min, 2 goals on 1.06 xG + 0.28 xA, 3 bonus, DefCon 6. Finishing above xG on a high-xG day; not a role change. Sources: [Irish Examiner](https://www.irishexaminer.com/sport/soccer/arid-41949967.html), [The Analyst](https://theanalyst.com/articles/arsenal-vs-bournemouth-stats-premier-league-12-2026).
- **Trafford +6.7 (11 on 4.27; bench GK).** LIV 0-0 LEE (Sat 12 Dec). 90 min, clean sheet on 2.4 xGC faced, 6 saves, 3 bonus. Liverpool 18 shots, 2.35 xG: a goalkeeper outperformance, not a defensive one. Same match: Isak 79 min, 0.15 xG, 2 pts; Wirtz 3 pts. Sources: [LiverpoolFC.com](https://www.liverpoolfc.com/news/match-report-liverpool-0-0-leeds-united-premier-league), [CaughtOffside via LiveScore](https://www.livescore.com/en/news/football/premier-league/18-shots-235-xg-no-goals-how-leeds-united-held-liverpool-at-anfield-caughtoffside/).
- Biggest negative miss for reference: De Cuyper -4.0 (2 on 5.95), 90 min, 0.23 xG + 0.13 xA, 1 conceded on 0.73 xGC: a thin game, not a minutes problem.

## Board audit (auto, Wed 16 Dec)
1. **Numbers used in the written rationale:** prereg captain xP and edge (Haaland 6.84, De Cuyper 5.95, edge 0.89) were used for D2; `one_transfer.py` / `two_transfer.py` GW15 and 5/10-GW gains (+0.6, +2.5, +2.7, +3.8) for D1; the model XI and `scenario_sim.py` (+0.2 Hill v Hall, "level") for D3; `tc_windows.py` (GW15 6.4 v GW16 6.1) for D5. **Not used:** ep_next, the haul and blank chances in the 21b band, the decide-board start shares.
2. **Warnings:** four shown, all answered in the LOCKED block (rows appended to `data/signals_log.csv`). Edge inside the band pointed the right way (21b agreed; Haaland 6 v De Cuyper 2). Europe within 3 days pointed the right way in sum (Europe-week starters 23 on 30.6 xP), driven by Liverpool's 0-0. Club stack BHA x3 and the single-source rotation claims had no effect.
3. **Inconsistencies:** the brief's "Decide screen" (9 Dec) still lists D1 A = roll and D5 A = TC1 this week, while `decisions.csv` carries D1 A = Wirtz -> Gibbs-White (10 Dec recheck) and D5 A = hold to GW16 (11 Dec). The D2 row says VC De Cuyper; LOCKED and the API have VC Isak. The D4 row's A (Muharemović first) differs from LOCKED (Hill first) without a deviation note. No number differed between the brief, the board and `data/forecasts/gw15.csv` (prereg identical on 9, 11 and 12 Dec snapshots).
4. **Proposal (one, display-only, appended to `strategy/lessons.md`):** when A changes after a decision row is opened, rewrite the brief's decide screen in the same commit and keep the superseded A in `inputs`, so the eval settles against the A shown at LOCKED. Evidence count 1 gameweek (3 rows: D1, D2 VC, D5).

