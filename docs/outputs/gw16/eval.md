# GW16 evaluation (auto) · model xp-1.0 · xp_gw16-25.csv · scores from fpl_2026-12-22T170057Z.json

**101 pts** v average 68 v league mean 83 · GW rank 470,428 · OR 324,555 · bench 7

## Decisions
| Decision | What we did | Result | Against the alternative |
|---|---|---|---|
| XI | 11 starters | 75 raw | 76 was possible from the 15: **1 left** |
| Captain | Haaland | 13 (x2) | best in XI De Cuyper 14: **+1 missed**; leader's C Haaland 13: +0; field C Haaland 13 |
| Captain rules (shadow) | rule 21 → Haaland · rule 21b → Gibbs-White (band of 8; decided by: no club stack, no Europe within 3 days > first penalty taker > not the leader's captain) | 13 v 2 | 21b minus 21: -11 |
| Transfer | Wirtz → Gibbs-White | Gibbs-White 2 v Wirtz 6 | this GW -4 (judge over the horizon, not one week) |
| Transfer | Hall → Silva | Silva 10 v Hall 7 | this GW +3 (judge over the horizon, not one week) |
| Bench | order as played | 7 on the bench | autosubs: 0 |

## Decision log rows for this GW (process and outcome are graded in the review chat)
| id | type | A | status | outcome |
|---|---|---|---|---|
| D1 | transfer | Wirtz -> Gibbs-White (1 FT; bank 0.5; 2 FT into GW17) | open | decided (Erik, 07:55 UTC): Wirtz -> Gibbs-White + Hall -> Silva (2 FT, bank 0.4) = A + B |
| D2 | chip | TC1 Haaland v HUL (H) | open | decided (Erik, 07:55 UTC): as A |
| D3 | captain | Haaland (TC) / VC Tavernier | open | decided (Erik, 07:55 UTC): as A |
| D4 | xi | 5-4-1 Trafford; Vuskovic, De Cuyper, Silva, Hill, Muharemovic; Gross,  | open | LOCKED 07:59 UTC, app matches (screenshot 07:58) |
| D5 | bench | 1 Barry 2 Isak 3 Iwobi, GK Tzolakis | open | LOCKED 07:59 UTC, app matches |

## Our 15: forecast v actual
| Player | Role | xP | ep_next | Pts | Miss |
|---|---|---|---|---|---|
| Trafford (LEE) | XI | 5.42 | 4.6 | 6 | +0.6 |
| Vuskovic (BHA) | XI | 5.57 | 3.8 | 6 | +0.4 |
| De Cuyper (BHA) | XI | 6.36 | 3.2 | 14 | +7.6 |
| Silva (BOU) | XI | 5.82 | 4.8 | 10 | +4.2 |
| Hill (BOU) | XI | 6.02 | 7.0 | 5 | -1.0 |
| Muharemović (LEE) | XI | 5.43 | 4.6 | 6 | +0.6 |
| Groß (BHA) | XI | 6.22 | 4.4 | 8 | +1.8 |
| Tavernier (BOU) | V | 6.39 | 4.6 | 3 | -3.4 |
| Gibbs-White (NFO) | XI | 5.63 | 5.6 | 2 | -3.6 |
| Ødegaard (ARS) | XI | 6.15 | 5.0 | 2 | -4.2 |
| Haaland (MCI) | C | 6.59 | 6.2 | 13 | +6.4 |
| Tzolakis (HUL) | bench | 4.33 | 7.0 | 0 | -4.3 |
| Barry (EVE) | bench | 4.9 | 3.8 | 2 | -2.9 |
| Isak (LIV) | bench | 4.87 | 2.6 | 2 | -2.9 |
| Iwobi (FUL) | bench | 3.33 | 1.6 | 3 | -0.3 |

## Model check
- MAE on 93 players with xP ≥ 3: model 2.81 v ep_next 2.77; bias -0.16 (positive = too optimistic).
- Our 15: model 2.95 v ep_next 3.49.
- By position (MAE, bias, n): GK 2.57/+1.55/14 · DEF 2.37/-0.31/32 · MID 3.03/-0.41/37 · FWD 3.76/-1.12/10
- Clubs most over-forecast: BRE +1.89, ARS +1.58, LIV +1.53 · most under-forecast: MCI -1.46, LEE -1.9, BHA -3.22

## League
| Manager | GW | Total | Captain | Chip | Transfers (hit) | Bench |
|---|---|---|---|---|---|---|
| Jason Milton-Barker | 84 | 1032 | Haaland 13 | – | 0 (0) | 10 |
| Erik de Kock | 101 | 1021 | Haaland 13 | 3xc | 2 (0) | 7 |
| Richard Loveridge | 90 | 1002 | Haaland 13 | – | 0 (0) | 14 |
| Alex Imam | 94 | 997 | De Cuyper 14 | – | 1 (0) | 27 |
| Billy Jeffries | 81 | 972 | Haaland 13 | – | 1 (0) | 4 |
| Kelvin Muturi | 84 | 967 | Haaland 13 | – | 0 (0) | 13 |
| Thomas Holmes | 91 | 944 | Haaland 13 | 3xc | 0 (0) | 4 |
| Robert Gold | 85 | 922 | Haaland 13 | – | 1 (0) | 22 |
| R.W. de Kock | 59 | 891 | Kluivert 2 | – | 1 (0) | 7 |
| Lawrence al-Hafez | 61 | 857 | Haaland 13 | – | 0 (0) | 8 |

One week is one observation. Lessons go to strategy/lessons.md with their evidence count; rules and model parameters change only at the thresholds in strategy/learning-loop.md.

## Match facts (GW16 review, Tue 22 Dec)
The two biggest misses of our 15 (actual minus xP), numbers from the FPL API (`data/audit/player_gw.csv`, GW16 deltas) and match reports.
- **De Cuyper +7.6 (14 on 6.36; XI).** BHA 4-0 IPS (Sun 20 Dec). 86 min, two assists on 0.28 xA, 0.55 xG of his own, clean sheet on 1.02 xGC, 2 bonus. More assists than the chances he created were worth, on a day Brighton scored four; he started three days after the Conference League game in Athens. Source: [FFScout notes, 20 Dec](https://www.fantasyfootballscout.co.uk/2026/12/20/fpl-notes-gomez-great-two-de-cuyper-assists-why-davis-was-subbed).
- **Haaland +6.4 (13 on 6.59; captain, tripled).** MCI 2-1 HUL (Sat 19 Dec). 90 min, two goals on 1.17 xG (a header from a Gvardiol cross on 42 minutes, a back-post finish 14 minutes from time), 3 bonus, no penalty. A normal home game with good chances, finished well; not a freak result. Source: [Irish Examiner](https://www.irishexaminer.com/sport/soccer/arid-41952544.html).
- Biggest negative misses for reference: Ødegaard -4.2 (2 on 6.15; 82 min, 0.00 xG + 0.10 xA in ARS 3-2 MUN), Gibbs-White -3.6 (2 on 5.63; 90 min, 0.06 xG + 0.33 xA in NFO 2-1 EVE), Tavernier -3.4 (3 on 6.39; 80 min, 0.11 xG + 0.14 xA in BOU 1-1 COV). All three played; all three had a thin game in front of goal. Tzolakis -4.3 was on the bench (0: two conceded and a yellow card at City).

## Board audit (GW16 review, Tue 22 Dec)
1. **Numbers used in the written rationale:** the prereg captain xP and edge (Haaland 6.59, Tavernier 6.39, edge 0.20, band of 6) for D2 and D3; `one_transfer.py` (+0.8 / +1.4 for Wirtz -> Gibbs-White, +1.0 / +2.0 for Hall -> Silva) and `multi_plan.py` (plain, and with the leader's squad weighted) for D1; rival ownership (Wirtz in 8 of 9 squads, Gibbs-White in none) for the tie-break; the model XI for D4; the chip-plan's window table for D2. **Not used:** ep_next, the haul and blank chances in the band, the Decide Board's start shares.
2. **Warnings:** five shown (edge inside the band, BHA x3, Europe within 3 days for BHA, BOU x3 after Silva came in, Barry's knock), all answered before the final team; six rows appended to `data/signals_log.csv`. Benching Barry pointed the right way (+4). The two Brighton warnings pointed the wrong way this week (28 on 18.2 xP). The Bournemouth stack was neutral (18 on 18.2).
3. **Inconsistencies:** (a) the prereg block in the brief (model XI 4-3-3 with Barry and Isak, band of 6, shadow pick Haaland) was computed before the two transfers and not rerun; on the final XI the band holds 8 and the shadow rule picks Gibbs-White (2), which is what this evaluation wrote to the scoreboard (rule 21b 2 v rule 21 13). (b) Claude's first final team (4-4-2 with Isak) did not come from a model run on the new 15; Erik's 5-4-1 matched it. (c) The brief's decide table still shows D4 as 4-4-2 and D5 with Hall on the bench, while the rows in `decisions.csv` were rewritten to the final team; the superseded options are in the brief's amendment line, not in `inputs`. Same pattern as the proposal of 16 Dec (evidence count now 2 gameweeks). (d) EXP-GW 60-90 was passed on the upside (101).
4. **Proposal (one, display-only, built in this review):** `python3 scripts/learn.py prereg --plan "Out>In"` reruns the model XI, the band, the shadow pick and the club count on the squad after the planned transfers; its block replaces the earlier one in the brief before the final team. Evidence count 1 gameweek.
