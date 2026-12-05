# GW13 evaluation (auto) · model xp-1.0 · xp_gw13-17.csv · scores from fpl_2026-12-05T043725Z.json

**52 pts** v average 43 v league mean 45.6 · GW rank 2,409,537 · OR 496,014 · bench 9

## Decisions
| Decision | What we did | Result | Against the alternative |
|---|---|---|---|
| XI | 11 starters | 50 raw | 54 was possible from the 15: **4 left** |
| Captain | Isak | 2 (x2) | best in XI Wirtz 10: **+8 missed**; leader's C Haaland 8: -6; field C Haaland 8 |
| Captain rules (shadow) | rule 21 → Isak · rule 21b → Haaland (band of 4; decided by: first penalty taker) | 2 v 8 | 21b minus 21: +6 |
| Transfer | Bogle → Hall | Hall 3 v Bogle 0 | this GW +3 (judge over the horizon, not one week) |
| Bench | order as played | 9 on the bench | autosubs: 0 |

## Decision log rows for this GW (process and outcome are graded in the review chat)
| id | type | A | status | outcome |
|---|---|---|---|---|
| D1 | transfer | Bogle -> Van Hecke (TOT £5.3, bank £0.7) | decided (Erik, off-menu: Bogle | open |
| D2 | captain | Isak (rule 21, 6.12 SUN H), VC Haaland | open | open |
| D3 | xi | 3-4-3: Tzolakis; Van Hecke, Hill, De Cuyper; Tavernier, Wirtz, Gross,  | open | open |
| D4 | bench | 1 Muharemovic 2 Iwobi 3 Vuskovic, GK Trafford | open | open |
| D5 | chip | No chip; TC1 held (window GW15 Haaland CHE H 7.10 on this run) | open | open |

## Our 15: forecast v actual
| Player | Role | xP | ep_next | Pts | Miss |
|---|---|---|---|---|---|
| Tzolakis (HUL) | XI | 5.03 | 5.7 | 3 | -2.0 |
| Hill (BOU) | XI | 4.75 | 7.3 | 8 | +3.2 |
| De Cuyper (BHA) | XI | 4.26 | 3.0 | 5 | +0.7 |
| Hall (NEW) | XI | 4.76 | 4.2 | 3 | -1.8 |
| Groß (BHA) | XI | 4.59 | 5.3 | 3 | -1.6 |
| Tavernier (BOU) | XI | 5.92 | 7.0 | 1 | -4.9 |
| Wirtz (LIV) | XI | 5.18 | 9.0 | 10 | +4.8 |
| Ødegaard (ARS) | XI | 4.25 | 5.0 | 2 | -2.2 |
| Isak (LIV) | C | 6.12 | 4.2 | 2 | -4.1 |
| Haaland (MCI) | V | 6.04 | 4.3 | 8 | +2.0 |
| Barry (EVE) | XI | 5.08 | 7.2 | 5 | -0.1 |
| Trafford (LEE) | bench | 4.33 | 6.3 | 1 | -3.3 |
| Muharemović (LEE) | bench | 4.18 | 6.7 | 1 | -3.2 |
| Iwobi (FUL) | bench | 3.68 | 1.7 | 2 | -1.7 |
| Vuskovic (BHA) | bench | 2.54 | 3.2 | 5 | +2.5 |

## Model check
- MAE on 99 players with xP ≥ 3: model 2.35 v ep_next 2.63; bias +0.79 (positive = too optimistic).
- Our 15: model 2.54 v ep_next 2.67.
- By position (MAE, bias, n): GK 2.27/+0.74/15 · DEF 2.46/+0.78/34 · MID 2.32/+0.67/40 · FWD 2.19/+1.39/10
- Clubs most over-forecast: ARS +2.49, LEE +2.33, AVL +1.99 · most under-forecast: NEW -0.65, MCI -1.4, COV -2.52

## League
| Manager | GW | Total | Captain | Chip | Transfers (hit) | Bench |
|---|---|---|---|---|---|---|
| Jason Milton-Barker | 37 | 825 | Haaland 8 | – | 1 (0) | 26 |
| Erik de Kock | 52 | 805 | Isak 2 | – | 1 (0) | 9 |
| Richard Loveridge | 53 | 787 | Haaland 8 | – | 0 (0) | 3 |
| Alex Imam | 42 | 785 | Haaland 8 | – | 0 (0) | 13 |
| Kelvin Muturi | 58 | 783 | N.Jackson 2 | – | 1 (0) | 19 |
| Billy Jeffries | 33 | 754 | Evanilson 2 | – | 0 (0) | 10 |
| Thomas Holmes | 49 | 723 | Haaland 8 | – | 1 (0) | 2 |
| Lawrence al-Hafez | 47 | 716 | Ødegaard 2 | – | 2 (0) | 12 |
| R.W. de Kock | 28 | 710 | Van Hecke 0 | – | 1 (0) | 2 |
| Robert Gold | 57 | 694 | Haaland 8 | – | 3 (4) | 11 |

One week is one observation. Lessons go to strategy/lessons.md with their evidence count; rules and model parameters change only at the thresholds in strategy/learning-loop.md.

## Proposed outcomes (auto, for the review chat)
Written into `data/decisions.csv` (outcome, pts_a, pts_b, delta); process_grade is left empty.
| id | A | Named B | Proposed result |
|---|---|---|---|
| D1 transfer | Van Hecke 0 | Silva 9 | A −9 against B in GW13. Executed off-menu: Hall 3 (+3 on A, −6 on B, +3 on Bogle). One week of a five-week judgement. |
| D2 captain | Isak 2 (x2 = 4) | Haaland 8 | −6 raw, −12 as captain; −6 on the leader's captain. Shadow 21b picked Haaland. |
| D3 XI | Tzolakis 3 | Trafford 1 | +2. XI 50 raw of a possible 54 (Vuskovic 5 over Tavernier 1). |
| D4 bench | Muharemović first | Iwobi first | 0: no autosub. |
| D5 chip | none | - | TC on Isak would have added 2. TC1 held. |

## Match facts
The two biggest misses below forecast in our 15. Player numbers are FPL's own (difference between the snapshots after GW12 and GW13); match numbers from the reports named.

**Tavernier (BOU 0-0 BHA, Wed 2 Dec): 1 pt on 5.92 xP, −4.9.**
- Minutes: **28, no start**. Benched for illness; Rose after the match: "Tav was a little bit sick in the morning but he did well when he came in" (football-ecology.org match notes; a fan report on vitalfootball.co.uk also gives illness). He came on shortly after the hour.
- In those 28 minutes: 0.00 xG, 0.12 xA, no booking. Goals 0-0, no penalty, no red card found in either report. Shots 13 (4 on target) v 15 (3 on target) per a fan comment on vitalfootball.co.uk, not confirmed. **Match xG for and against was not found on this run** (Flashscore's stats page did not load).
- Reading: a minutes miss, not a rate miss. The model had him nailed (xmins about 81). The pre-LOCKED check of 1 Dec wrote "knocks and some illness reported, no names read" for Bournemouth and nobody read the names.

**Isak (LIV 2-1 SUN, Wed 2 Dec; captain): 2 pts on 6.12 xP, −4.1.**
- Minutes: **90, started**. 0 goals on 0.60 xG (FPL); ESPN's shot map gives him one shot, a header from inside the six-yard box at 30' worth 0.68 xG. Sky: Sunderland "had kept Alexander Isak remarkably quiet".
- Match: Liverpool 2.79 xG v Sunderland 0.76, 27 shots (7 on target) v 10 (2) (ESPN). Wirtz 9', Isidor 33', Barcola 90+5'. No penalty, no red card.
- Reading: the team chance volume was there (2.79 xG) and one big chance fell to him; he had a single shot. One miss on a good chance, on full minutes. The pre-mortem ("Liverpool rotate or Isak blanks while Haaland scores") described exactly this, and the edge to Haaland was 0.08.

For the record, the biggest miss above forecast: Wirtz 10 on 5.18 (goal on 0.23 xG, 3 bonus).

Sources: ESPN match page Liverpool 2-1 Sunderland (gameId 401879219); Sky Sports report Liverpool 2-1 Sunderland; football-ecology.org "De Cuyper nears FPL ban after goalless Bournemouth-Brighton draw"; vitalfootball.co.uk "Highlights & reaction from Bournemouth v Brighton"; `data/audit/player_gw.csv`.

## Board audit
**1. Numbers shown before the deadline: used in the written rationale or not**
| Shown (brief pre-registration, decide board) | Used? |
|---|---|
| xP per player, model XI | yes: XI, bench order, row D3 |
| Captain band (rule 21 next to 21b, edge 0.08) | yes: row D2 and the proposal named the band and both picks |
| `one_transfer.py` objective and the 3/5/8-gameweek check | yes for A and B; Erik's buy (Hall) was fourth on that scan and went through off-menu |
| Rival ownership (shield or sword) | yes: transfer and captain notes |
| Range, haul chance and blank chance per captain candidate | **no**: the same for every candidate (11% haul, 44% blank), so they separated nobody. Second gameweek without use. |
| ep_next | logged only, as designed |

**2. Warnings** (appended to `data/signals_log.csv`)
| Warning | Shown | Answered | Pointed the right way? |
|---|---|---|---|
| Captain edge inside the band (0.08) | yes | not in writing: no LOCKED block, and the screenshot proposal (Haaland) differed from the app (Isak) | yes: the candidates were level and the other one scored 6 more. One observation. |
| Liverpool pair on a single source (no presser) | yes | no | no: Isak and Wirtz both played 90 |
| BOU v BHA holds four of our starters | yes | no | no: 0-0, the four scored 17 on 19.5 xP, inside the noise |
| Bournemouth "knocks and illness", no names (pre-LOCKED check) | yes | no | **yes**: Tavernier was the ill player, 28 minutes, −4.9 on forecast |
| Europe within 3 days | nothing to show | - | - |

**3. Wrong or inconsistent numbers**
- Captain: `data/decisions.csv` D2 names Isak as A, the brief's screenshot-check proposal names Haaland / VC Isak, the app went out with Isak. Brief and log disagree on what was proposed last.
- Row D3 still lists Van Hecke in the XI although Hall was bought two hours earlier; the brief has the right XI.
- The transfer line of this file compares Hall with Bogle, not with the named A and B of row D1 (Van Hecke 0, Silva 9): added above by hand. Backlog item 3 covers it.
- This file's header says `xp_gw13-17.csv`, the pre-registration says `xp_gw13-22.csv`. The xP values agree (Isak 6.12, Haaland 6.04, Tavernier 5.92): a label difference only.
- The GW14 prep brief carried provisional GW13 numbers (average 39, Richard 786); final are average 43 and Richard 787. The decide chat's final check of 5 Dec has the final ones.
- `data/eval/scoreboard.csv` holds GW12-13 only, so "running" totals there cover two gameweeks: rule 21 4 v rule 21b 10. On the GW6-13 count of `strategy/learning-loop.md`: 53 v 59 (n = 8), all of it from this one gameweek.

**4. Proposal (one, in `strategy/lessons.md`)**
An unnamed illness or knock report at a club where we have a starter is an open question, not a note: the pre-LOCKED check should list it as amber until the names are read, and as red when the club holds a captain candidate. Display-only. Evidence count: 1 (GW13, Tavernier −4.9).
