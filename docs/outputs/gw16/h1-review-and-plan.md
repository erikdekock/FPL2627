# First-half review and plan to the chip reset (GW16-20)
Written Tue 15 Dec 2026, 06:30 UTC, for Erik's question of 15 Dec: what did the rest do, what did we do, what went right and wrong, what was knowable and what was luck, what the rivals will do with their FTs and chips, when the new chips arrive, and the whole plan up to that point. **Supersedes `year-end-plan.md` (14 Dec) on transfers; the TC part is unchanged.**

Data: snapshot `fpl_2026-12-14T212730Z` (GW15 provisional, HUL-TOT in play at the time), `scripts/h1_review.py` (new) → `data/plan/h1_league.json`, `data/audit/*` (`season_audit.py`, `league_analysis.py`), `data/decisions.csv` grades, models `xp_model.py` (horizon 5 and 10), `two_transfer.py` (n = 1-5), `tc_windows.py`. Dashboard feed: `data/dashboard/season_plan.json`.

## 1. When the new chips arrive
Set 2 (WC, FH, BB, TC) opens at **GW20: Tue 5 Jan 2027, 18:00 UK / 19:00 NL** (API `chips[].start_event = 20`, `events[20].deadline_time 2027-01-05T18:00:00Z`). Set 1 closes at the **GW19 deadline, Fri 1 Jan 18:30 UK / 19:30 NL** (`stop_event = 19`). Free transfers: +1 per gameweek, at most 5 banked (`max_extra_free_transfers = 4`). A Wildcard or Free Hit week resets the bank to 1 FT for the next week: this is what our own verified counts show (GW8 1, GW10 1, GW14 1, now 3).

## 2. The league after GW15 (provisional)
| Manager | Total | Transfers | Hits | FT now (est.) | Captain pts | v always-Haaland | Transfer net | Set-1 chips left | XI xP GW16-19 |
|---|---|---|---|---|---|---|---|---|---|
| Jason | 946 | 12 | 0 | 3 | 184 | -8 | +149 | **WC, FH** | 219 |
| **Erik** | **910** | **10** | 0 | **3** | **198** | **+8** | +105 | **TC** | **234** |
| Richard | 905 | 13 | 8 | 4 | 216 | +26 | +112 | **WC, FH, BB, TC** | 200 |
| Alex | 897 | 15 | 8 | 2 | 207 | +8 | +155 | WC, FH | 220 |
| Billy | 884 | 12 | 0 | 1 | 236 | +44 | +97 | BB | 207 |
| Kelvin | 883 | 11 | 0 | 3 | 161 | -38 | +129 | FH | 212 |
| Thomas | 844 | 12 | 0 | 2 | 150 | -40 | -41 | FH, TC | 211 |
| Robert | 837 | 18 | 20 | 1 | 201 | -2 | +58 | FH, BB | 211 |
| R.W. | 814 | 12 | 0 | 1 | 143 | -56 | +132 | BB | 185 |
| Lawrence | 796 | 11 | 0 | 1 | 119 | -84 | +46 | none | (FH squad) |
FT now is an estimate (the API has no FT count): it replays every manager's transfers and chips with the rule above. "Transfer net" = points of the player bought minus the player sold over the weeks he was kept, after hits (`league_analysis.py`). "XI xP" = model points of each manager's current XI over GW16-19, before transfers and chips.

**Where the 36 points to Jason went (cumulative, v the league mean each week):** GW4 -30 (we had ten men twice in GW4-5: four non-players worth £24.7), GW6 -14 (Free Hit fired instead of the Wildcard), GW11 -16, GW15 -15, GW2/8/9 -7 each. Back: GW10 +33 (Bench Boost, 123 points), GW13 +15, GW12 +8. Lines: captaincy **+14 on Jason** (198 v 184), transfers **-44** (105 v 149), chips: our BB +51 v the mean, FH -10, WC +1; his TC +18, BB +18.

## 3. What went right, wrong, knowable, luck
**Right (keep doing)**
- Bench Boost GW10: 123 points, +51 on the league mean, the best chip week in the league this season.
- Wildcard GW7 built with the selection method: 70 points, and today our XI has the **highest model xP in the league for GW16-19 (234 v Jason 219, Alex 220)**.
- Captaincy: 198 points, +8 on always-Haaland and +14 on Jason (Barry C in GW10: 32).
- Transfers: zero hits, net +105; Erik's Wirtz call (14, 13 in his first weeks).
- Written deviations with their own row before acting (GW12 Wirtz for Ødegaard, +6). 11 decisions graded good process and good outcome.

**Wrong**
- GW1-5: four non-players (£24.7) gave two ten-man gameweeks: -30 on Jason in GW4 alone.
- GW6: the Free Hit was played instead of the Wildcard: -10 on the mean, and the reset slipped a week, which also cost the planned TC week (Haaland 13 in GW7).
- GW8: the plan was not executed (deadline read as Saturday): Tavernier (10) and the XI change missed.
- GW12: a defender captained after a Thursday Europa start on a 1.08 xP edge: -8 v Tavernier.
- Fewest transfers in the league (10 against 12-18). The transfers we made were good; the count was low because the FH and WC weeks reset our FTs and because GW8 did not happen. Jason's and Alex's transfers outscored ours by 44-50 points.

**Knowable at the time (process):** the non-players, the wrong chip, the missed deadline, Europe rotation before a captaincy, same-day chips (GW6, GW10: three in a row). All four "plan not executed" weeks (GW6, 7, 8, 11) are covered now by LOCKED at T-3h with a screenshot (rule 4a).
**Not knowable (luck):** the BB bench scoring 27 against 18 modelled (+9); Haaland 2, 2, 2 in GW9-11 (holding TC1 in GW11 saved a blank); the GW15 bench 29 (every XI choice was within ±0.4 xP of the alternative); Wirtz running hot (G+A 10 on xG+xA 5.6); Jason's +18 in GW4.
**Keep (evidence 11 good/good rows):** decide with the model and write a deviation before acting. **Prevent (evidence 4 weeks):** a plan that is not executed: LOCKED at T-3h plus a screenshot, no exceptions over Christmas.

## 4. What the rivals will do (GW16-19)
Set-1 chips that are still in the league must be used by 1 Jan or are lost. Rough values per chip (chip-plan v2): WC ~15, FH ~10, BB ~15, TC ~6.
- **Jason (946, leader):** WC + FH, 3 FT, bank £2.5. Expect one of them in the festive block (FH or WC in GW17-19 is the classic). Weakest: Van Hecke (doubtful, 11 xP), Jacquet, Verbruggen. Expected chip gain ~+20-25. Shares 7 of our 15 (Haaland, De Cuyper, Groß, Ødegaard, Wirtz, Tavernier, plus Silva).
- **Richard (905, -5 on us):** all four chips, 4 FT, bank £3.9, the weakest XI on the model (200). He must fire one chip per week from GW16 to use them all: expected +40-45. **The biggest threat to P2.**
- **Alex (897):** WC + FH, 2 FT. Same pattern as Jason, ~+20-25.
- Thomas: FH + TC (+15). Robert: FH + BB (+25). Billy, R.W.: BB (+15). Kelvin: FH (+10). Lawrence: none.
- Van Hecke (doubtful) sits in six squads, Ajer in two, King in one: those managers spend an FT on it first.
**Our expectation:** XI xP +15 on Jason over GW16-19 plus TC ~+6, against his chips ~+20-25: roughly level. The gap of 36 is unlikely to close before GW20; P2 is under pressure from Richard. Everyone starts set 2 with all four chips at GW20, so the second half starts even on chips.

## 5. More transfers? Checked against the data
- League: the number of transfers does not predict the result. Robert made the most (18, -20 in hits) and has the third-lowest transfer net (+58); Alex (15) and Jason (12) the highest. What separates them is the quality and the timing.
- Model: our 15 is close to the best squad reachable. Best gains over 10 GWs with free moves: 1 move +3.5, 2 moves +5.3, 3 moves +5.7, 4-5 moves +5.7. A -4 hit is never worth it now (rule 14).
- FT economics: we have 3 FT and get +1 a week, so by GW19 we would sit on 5-6 with nothing done, and anything above 5 is lost. Holding FTs past GW19 only makes sense if no Wildcard is planned early in set 2.
**Verdict:** Erik is right that we should spend more FTs than we did, but for flexibility and differentials, not because the model sees big gains. Plan: **5-6 free transfers over GW16-19, zero hits** unless a starter is ruled out and the 4-GW gain is clearly above 4.

## 6. The plan, week by week
| GW | Deadline (UK / NL) | Transfers | FT used / after | Captain | Chip | Watch |
|---|---|---|---|---|---|---|
| 16 | Sat 19 Dec 11:00 / 12:00 | **Wirtz -> Gibbs-White** and **Hall -> Silva** | 2 / 2 | **Haaland (TC)** · B Tavernier | **TC1** | cup minutes Tue/Wed (MCI-Bradford, LIV-BOU), BHA in Athens Thu |
| 17 | Sat 26 Dec 11:00 / 12:00 | flags first; else Iwobi -> a nailed starter (Rudoni, McGinn, Lewis-Potter) | 1-2 / 1-2 | Haaland NEW(A) | - | Boxing Day: bench order matters |
| 18 | Tue 29 Dec 18:00 / 19:00 | flags and rotation only | 1 / 1-2 | Haaland EVE(A) | - | 3 days' rest; Jason/Richard chips |
| 19 | Fri 1 Jan 18:30 / 19:30 | flags; set up GW20+ (top fixtures, non-Jason players) | 1-2 / 1 | Haaland / Isak COV(H) / Groß (level) | TC only as a fallback | last week of set 1 |
| 20 | Tue 5 Jan 18:00 / 19:00 | normal week; set 2 opens | - | rule 21 | chip-plan v2 (WC2 default GW31) | rivals' chip plans reset |

Options for GW16 (`two_transfer.py`, 10-GW objective v roll):
- **A (recommended, medium confidence): Wirtz -> Gibbs-White + Hall -> Silva**, +5.3 over 10 GWs, +1.7 in GW16, bank £0.4, 2 FT left. Gibbs-White is the sword (0 rivals, penalties, 14/14 starts); Silva is Jason-neutral (he owns him) but gains on Richard and Alex, who are the threat to P2. Amber: BOU x3 (Tavernier, Hill, Silva) after Anfield on Wednesday.
- **B: Wirtz -> Gibbs-White only**, +3.5 / +1.2, 3 FT left (my 14 Dec advice). Choose this if Iraola rotates after the cup.
- C: A plus Iwobi -> Rudoni (+5.7): the third move is bench-only (+0.4); better saved for a flag in GW17.

TC1: GW16 stays (all windows within 0.5, earliest wins; Erik decided 11 Dec). Haaland HUL(H) 6.27 v Tavernier COV(H) 6.30 is level; the minutes after the midweek cup decide it. Gate Friday: no flag, no rest signal, two predicted XIs, confirm screen. Fallback: Tavernier GW16, then Haaland GW17.

## 7. Another strategy, considered and parked
**Early Wildcard 2 in GW20 or 21:** would make every FT spent in GW16-19 "free" (the WC resets them anyway) and lets us rebuild for January. Not taken now: the model already rates our XI best in the league, and the strategy keeps WC2 for GW31 (blank and double weeks). Revisit in the GW19 review if four or more of our 15 are broken.

## 8. Pre-mortem
If this ends badly it will most likely be (1) a festive week not executed as LOCKED; (2) the TC on a captain who is rested after the cup; (3) Richard's four chips taking P2 while we chase Jason. The first two have gates; the third is not in our control.
