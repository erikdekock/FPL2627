# Year-end plan GW16-19 (written Mon 14 Dec 2026, 22:00 UTC)
> **Superseded on transfers by `h1-review-and-plan.md` (15 Dec): two moves in GW16 (Wirtz -> Gibbs-White, Hall -> Silva) and 5-6 FTs over GW16-19. TC part unchanged.**

Written in the "Plan the final 2026 gameweeks" thread for Erik's question: which matches are left this year, what to do with 3 free transfers and Triple Captain before set 1 expires. The strategy is unchanged; this is the plan for the four deadlines inside it. Every decision below is still Erik's, made in the GWxx decide chat with LOCKED.

**Data:** snapshot `fpl_2026-12-14T212730Z` (dispatched in this thread, HUL-TOT GW15 still in play) for deadlines, flags and prices; models (`xp_model.py` horizon 5 and 10, `two_transfer.py`, `tc_windows.py`, 40,000 draws) on `fpl_2026-12-14T014152Z` (all GW15 matches except HUL-TOT). Free transfers: 3 in GW16, derived (2 FT in GW15, rolled; the FT count is not in the public API).

## 1. Where we stand (GW15 provisional)
- Brobbeytrap 61 in GW15 (Haaland C 6, Ødegaard 15, Groß 10), 29 points left on the bench (Trafford 11, Hill 8, Muharemović 8). Total 910.
- League: Jason 946 · **Erik 910 (-36)** · Richard 904 · Alex 897 · Billy 884 · Kelvin 883. Rule 18: **sword** (more than 20 behind the leader).
- Our 15: all status a, no news (API 21:27 UTC). Bank £0.9. Chips left: **TC1 only** (expires at the GW19 deadline).
- Chips the league still holds in set 1: **Jason WC + FH** (must use them by 1 Jan), Richard all four, Alex WC + FH, Thomas TC + FH, Robert FH + BB, Billy BB, R.W. BB, Kelvin FH, Lawrence none (API chip history). Only Richard and Thomas can answer our TC. Expect Jason to gain roughly 15-25 points from his two chips in GW16-19 (rule of thumb from chip-plan v2). Closing 36 on him before GW19 is unlikely; the realistic goal for 2026 is to bank our own points and enter set 2 within reach.
- Overlap with Jason (7 of our 15): Haaland, De Cuyper, Groß, Ødegaard, Wirtz, Tavernier (and he owns Silva). Points from those players do not move us on Jason; points from Isak, Barry, Vuskovic, Hall, Hill, the keepers and the bench do.

## 2. The calendar (API deadlines; UK / NL)
| GW | Deadline | Gap | Midweek before it that touches our clubs |
|---|---|---|---|
| 16 | **Sat 19 Dec 11:00 UK / 12:00 NL** | 7 days | EFL Cup QF: MCI v Bradford Tue 15 Dec 20:00; LIV v BOU Wed 16 Dec 20:00 (Isak, Wirtz, Tavernier, Hill); Fleetwood v EVE (Barry). UECL: Panathinaikos v BHA Thu 17 Dec 20:00 (De Cuyper, Groß, Vuskovic; BHA play Sun 14:00) |
| 17 | **Sat 26 Dec 11:00 UK / 12:00 NL** (Boxing Day) | 7 days | none |
| 18 | **Tue 29 Dec 18:00 UK / 19:00 NL** | 3 days | league only; 2-3 days' rest for everyone |
| 19 | **Fri 1 Jan 18:30 UK / 19:30 NL** | 3 days | league only. **TC1 dies at this deadline** |
| 20 | Tue 5 Jan 18:00 UK / 19:00 NL | 4 days | set 2 opens |

Sources: FPL API events 16-20; Liverpool FC and Man City fixture pages (cup dates); 101greatgoals Brighton UECL schedule.

## 3. Our 15 over GW16-19 (model xP, `xp_gw16-25`)
| Player | Club | GW16 | GW17 | GW18 | GW19 | Sum | Jason owns |
|---|---|---|---|---|---|---|---|
| Haaland | MCI | HUL(H) 6.7 | NEW(A) 6.4 | EVE(A) 6.4 | TOT(H) 6.2 | 25.7 | yes |
| Tavernier | BOU | COV(H) 6.8 | TOT(A) 4.9 | CRY(A) 6.1 | AVL(H) 6.2 | 23.9 | yes |
| Groß | BHA | IPS(H) 6.2 | FUL(A) 5.1 | TOT(A) 4.6 | MUN(H) 6.7 | 22.5 | yes |
| Ødegaard | ARS | MUN(H) 6.2 | CRY(A) 5.4 | FUL(A) 4.9 | IPS(H) 5.9 | 22.4 | yes |
| De Cuyper | BHA | IPS(H) 6.3 | FUL(A) 4.9 | TOT(A) 4.5 | MUN(H) 6.3 | 22.0 | yes |
| Isak | LIV | TOT(H) 5.2 | HUL(A) 4.9 | AVL(A) 5.3 | COV(H) 6.5 | 21.9 | no |
| Hill | BOU | COV(H) 6.0 | TOT(A) 4.9 | CRY(A) 5.1 | AVL(H) 5.3 | 21.3 | no |
| Barry | EVE | NFO(A) 5.0 | SUN(H) 6.0 | MCI(H) 5.5 | LEE(A) 4.6 | 21.0 | no |
| Vuskovic | BHA | IPS(H) 5.5 | FUL(A) 4.6 | TOT(A) 4.5 | MUN(H) 5.3 | 19.8 | no |
| Wirtz | LIV | TOT(H) 4.8 | HUL(A) 4.5 | AVL(A) 4.7 | COV(H) 5.8 | 19.8 | yes |
| Trafford | LEE | FUL(H) 5.3 | AVL(A) 4.5 | HUL(A) 4.8 | EVE(H) 5.3 | 19.8 | no |
| Muharemović | LEE | FUL(H) 5.3 | AVL(A) 4.4 | HUL(A) 4.7 | EVE(H) 5.3 | 19.7 | no |
| Tzolakis | HUL | MCI(A) 4.1 | LIV(H) 4.9 | LEE(H) 5.1 | SUN(A) 5.0 | 19.1 | no |
| Hall | NEW | BRE(A) 3.4 | MCI(H) 3.9 | NFO(H) 4.5 | CHE(A) 3.5 | 15.3 | no |
| Iwobi | FUL | LEE(A) 3.6 | BHA(H) 3.9 | ARS(H) 3.8 | NFO(A) 3.9 | 15.2 | no |
| *Gibbs-White (target)* | NFO | EVE(H) 6.1 | MUN(A) 6.0 | NEW(A) 5.4 | FUL(H) 6.0 | 23.5 | no |

Keeper by week (model): GW16 Trafford, GW17 Tzolakis, GW18 Tzolakis (they play each other), GW19 Trafford. All within 1.0: level, the minutes news decides.
Weakest links: Hall and Iwobi (15.2-15.3 over four weeks). Rotation risk the model does not price: the BHA trio (Athens Thursday, then 26/29 Dec and 2 Jan), BOU and LIV after Wednesday's cup tie, and everyone in GW18-19 (2-3 days' rest).

## 4. Transfers: 3 FT, four deadlines in 14 days
`two_transfer.py`, 10-GW objective v roll (350.1), bank floor £0.3:
| Option | Moves | 10-GW | GW16 | Bank | FT next | League effect v Jason |
|---|---|---|---|---|---|---|
| Roll | - | 0 | 0 | £0.9 | 4 | none |
| **A: 1 move** | **Wirtz -> Gibbs-White** | **+3.5** | **+1.2** | £0.5 | **3** | sword: sells a Jason player for a non-Jason player |
| B: 2 moves | + Hall -> Silva | +5.3 | +1.7 | £0.4 | 2 | the second move is neutral: Jason owns Silva, Hall is ours alone |
| C: 3 moves | + Iwobi -> Rudoni | +5.7 | +1.7 | £0.7 | 1 | third move is bench only (+0.4) |
With Jason's 15 banned from the IN list, the best second move adds only +0.4 (Iwobi -> Rudoni / Lewis-Potter). So the only move with a clear league case is Wirtz -> Gibbs-White, the same move the model has ranked first since 9 Dec. Gibbs-White: Forest's first penalty taker, 14/14 starts, 0 of 9 rivals; Wirtz: 7 of 9 rivals, Erik's conviction pick (3 in GW15, 2-14 in the last six).

**Recommendation (confidence: medium):** A in GW16, keep 2 FT so GW17 starts with 3. GW17-19 are three deadlines in seven days with 2-3 days' rest: that is where injuries and rotation will cost points, and a hit then is worse than a rolled FT now. FTs cap at 5, so nothing is lost by holding 2-3; spend them in GW17-19 on flags first, then Hall or Iwobi (weakest four-week sums) for non-Jason players.
B is the model's best squad and costs no points; it is level on the league line. If Erik picks B, accept it as level.

## 5. Triple Captain: GW16 stays the window
`tc_windows.py` (all players, 40,000 draws, mean / P>=10 / P<=2):
- GW16: **Tavernier COV(H) 6.30 / 23% / 19%** · **Haaland HUL(H) 6.27 / 20% / 31%** · Groß, De Cuyper 5.72
- GW17: Haaland NEW(A) 6.01 · GW18: Haaland EVE(A) 5.98 · GW19: Isak COV(H) 6.13, Groß MUN(H) 6.09, Haaland 5.82
All windows are within 0.5: level, and the earliest wins (chip-plan D-S1 amended). Nobody outside our 15 beats these, so no transfer is needed for the chip. Erik already chose GW16 on 11 Dec; this check confirms it.

**Haaland v Tavernier in GW16 is level (0.03).** What breaks the tie:
1. Minutes after the cup: Haaland is likely rested or short v Bradford (Tue) and plays at home Saturday; Tavernier and Hill face Liverpool away on Wed and BOU left them out in Europe last week. A minutes doubt on the captain is a red warning.
2. League: Jason owns both and captains Haaland. TC Haaland gains +1x Haaland on him; TC Tavernier gains 3x Tavernier minus Haaland: more variance, which is the sword side.
**A: TC Haaland v HUL (H)** (rule 21 tie on xP; the minutes gate is surer). **B: TC Tavernier v COV (H)** only if Iraola's Thursday presser and two predicted XIs have him starting after a rest at Anfield.
Gate on Friday 18 Dec (rule 17): no API flag; no rest signal from Maresca after the cup; two predicted XIs with him starting; confirm-screen screenshot naming the chip. **If the gate fails:** Tavernier in GW16 if he passes it, else GW17 Haaland NEW(A). GW19 is the last resort, not a plan (2-day rest, rotation).

## 6. Week by week
| GW | Transfer plan | Captain (model) | Chip | Watch |
|---|---|---|---|---|
| 16 | A: Wirtz -> Gibbs-White, keep 2 | Haaland (TC) | **TC1** | cup minutes Tue/Wed, BHA in Athens Thu |
| 17 | 0-2 FT on flags; else Hall/Iwobi -> non-Jason starter | Haaland NEW(A) 6.4 | - | Boxing Day: lineups after deadline, bench order matters |
| 18 | flags only (3-day turnaround) | Haaland EVE(A) 6.4 | - | rotation: start players with low minutes on 26 Dec |
| 19 | flags; set up GW20+ | Haaland / Isak COV(H) level | (TC fallback only) | Jason's last chip week |
The scheduled "FPL learning loop" writes the decide prep and the pre-LOCKED check for each week into `briefs/GWxx.md`; the GW16 decide chat takes this plan as its carry-in.

## 7. Pre-mortem
If 2026 ends badly it will most likely be (1) a bench of 20+ again (GW15 left 29): the keeper and DEF choice each week goes by fixture and minutes, not habit; (2) a festive rotation blank in GW18-19 with no FT left: hence holding 2-3; (3) TC on a captain who is benched after the cup: hence the Friday gate.
