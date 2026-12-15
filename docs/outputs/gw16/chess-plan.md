# Chess plan GW16-20: scenarios, budget, Isak (15 Dec 2026)
Erik, 15 Dec 06:07 UTC: "the decisions look good, but research it deeper and wider. Isak has performed badly and costs over £9m. Play more with the budget, we have many free transfers, the competition is murderous: be the chess player, go deep into the scenarios." This page answers that. It refines `h1-review-and-plan.md`; that page's review and rival map still stand.

**New tools (committed):**
- `scripts/multi_plan.py`: plans transfers, FT banking, hits, budget and the TC week together over GW16-25 in one MILP. It applies a 10% haircut on incoming players (optimisers chase overrated players) and a 0.75-point charge per move, so a move must beat model noise.
- `scripts/plan_eval.py`: plays every plan on the same 20,000 simulated GW16-19s (`sim_points.py`, team-mates correlated) against Jason's, Richard's and Alex's current XIs.

Outputs: `data/plan/scenarios/*.json`, `data/plan/scenario_eval.json`. Snapshot `fpl_2026-12-14T212730Z`, `xp_gw16-25`.

## 1. How far is our squad from the best squad? (the wildcard test)
`wc_solver.py` on GW16-25 (decay 0.84): **our current 15 scores 350.1; the best squad money can buy scores 356.5.**
- That is +6.4 over ten gameweeks, so we sit at 98% of the model optimum.
- The free wildcard draft keeps 11 of our 15. It changes only Wirtz, Hall, Iwobi and Vuskovic (to Gibbs-White, Mbeumo, Silva and Thomas).
- No combination of transfers can find big points, because they are not there in the model. The edge has to come from timing, captaincy, the TC and not losing points to execution.

## 2. Isak: bad, or expensive?
| | Price | Pts | Mins | G / xG | xGI per 90 | Pts per £m | xP GW16-19 | Rivals (Jason) |
|---|---|---|---|---|---|---|---|---|
| **Isak** LIV | 9.3 | 74 | 1153 | 7 / 7.65 | 0.65 | 8.0 | 22.0 | 1/9 (no) |
| N.Jackson AVL | 7.1 | 81 | 1098 | 9 / 6.46 | 0.63 | 11.4 | 19.7 | 7/9 (yes) |
| Evanilson BOU | 6.7 | 80 | 1250 | 6 / 6.07 | 0.54 | 11.9 | 19.8 | 5/9 (yes) |
| Calvert-Lewin LEE | 6.4 | 72 | 1299 | 7 / 7.57 | 0.58 | 11.3 | 19.0 | 3/9 (no) |
| Barry EVE (ours) | 5.7 | 74 | 1242 | 7 / 9.24 | 0.71 | 13.0 | 21.0 | 0/9 |
Sources: FPL API (snapshot above). xG and xGI are the API's Opta figures.

- **Isak is not underperforming his chances:** 7 goals on 7.65 xG, the third-best xGI per 90 among strikers. He is expensive: 8.0 points per £m against 11-13 for the cheaper strikers, and his form is 2.6.
- **Selling him is a lateral move:**
  - Isak → Evanilson alone scores -1.7 on the planner and ≈0 in the simulation. With the haircut and per-move charge on, the planner even buys him back for GW19-22 (COV home, then SUN and CRY).
  - The best use of the £2.2 it frees is Iwobi → Gibbs-White (with Isak → N.Jackson and Hall → Silva): **+1.4 over GW16-19 in the simulation**. Wirtz → Gibbs-White alone gives +2.8.
- **League angle:** Isak is ours alone, while N.Jackson and Evanilson are Jason's. Selling Isak turns points that gain on Jason into points he also gets.
- **Verdict:** keep Isak now, with a pre-written trigger (section 5). The budget play is a real option (C below), just not the best one.

## 3. Thirteen plans, one simulation (GW16-19, 20,000 draws)
Rivals keep their current XI and captain every week. Their transfers and chips are not modelled, so the "v" columns flatter us by roughly their chip value (Jason ~20-25).
| Plan | GW16 moves (later moves) | Our mean | v Jason | P(+20 on Jason) | v Richard |
|---|---|---|---|---|---|
| Roll (no moves) | - | 253.3 | +27.7 | 0.60 | +42.3 |
| **A: two moves** | Wirtz → Gibbs-White, Hall → Silva | **256.1** | **+30.5** | **0.64** | +45.1 |
| B: one move | Wirtz → Gibbs-White | 256.1 | +30.5 | 0.64 | +45.1 |
| C: budget play | Isak → N.Jackson, Iwobi → Gibbs-White, Hall → Silva (Wirtz kept) | 254.7 | +29.1 | 0.62 | +43.7 |
| Isak out | Isak → Evanilson (planner buys him back GW17) | 253.6 | +27.9 | 0.60 | +42.6 |
| Isak + Wirtz out | Isak → Evanilson, Wirtz → Gibbs-White | 256.4 | +30.7 | 0.64 | +45.4 |
| Pure model (no noise guard) | Hall → Silva, Isak → N.Jackson, Iwobi → Gibbs-White, then 8 more moves to GW25 | 258.7 | +33.1 | 0.66 | +47.7 |
| Haaland out | Haaland → Evanilson | 252.2 | +26.6 | 0.58 | +41.2 |
| Sword (Jason's players count half) | Haaland → Calvert-Lewin, Wirtz → B.Fernandes, Groß → Gibbs-White, then Tavernier, Ødegaard out | 232.0 | +6.4 | 0.37 | +21.0 |
What the table says:
- **Every sensible plan is within 5 points over four weeks.** A and B are the best guarded plans (+2.8 on rolling).
- **The pure model plan wins most on paper (+5.4), but it needs 11 moves to GW25 and swaps players back and forth.** That is the model chasing its own noise (MAE ~2.6 a player-week).
- **Selling shared players to "attack" Jason is a losing line.** It costs ~22 expected points and lowers the chance of gaining 20 on him from 0.64 to 0.37. Our XI has the higher model xP than his (234 v 219), so we win on expectation, not on variance. Rule 18's sword applies to the captaincy and to new buys (prefer a non-Jason player when two are level), not to selling Haaland or Groß.
- **Hits:** in 13 scenarios the planner never took one. Rule 14 stands.

## 4. The line (recommendation, confidence medium)
**GW16 (Sat 19 Dec 11:00 UK / 12:00 NL)**
- **Transfers:** Wirtz → Gibbs-White, plus Hall → Silva (A). A and B are level in the simulation. What breaks the tie is the FT bank: A leaves 2 → GW17 3, B leaves 3 → GW17 4 and hits the cap of 5 by GW19 without a flag. Pick B if Iraola rotates Bournemouth after Anfield (Silva would make BOU x3).
- **TC on Haaland v Hull** (planner and simulation: Tavernier by 0.07, level). What breaks the tie is minutes after the cup (MCI-Bradford Tue, LIV-BOU Wed). Gate on Friday.

**GW17-19: three deadlines in seven days. Hold 2-3 FT as options and use them in this order:**
1. A flagged or rotated starter (1 FT, same position, the best non-Jason player when two are level).
2. The Isak trigger (below): Isak → N.Jackson or Calvert-Lewin, and spend the £2.2 to upgrade Iwobi.
3. Iwobi → a nailed starter (Rudoni, Lewis-Potter) when an FT would otherwise hit the cap.

**GW20 (Tue 5 Jan 18:00 UK / 19:00 NL), set 2 opens:** the wildcard test says an early WC2 is worth ~+6 over ten weeks, so the default stays WC2 in GW31 (blank and double weeks). The GW19 review re-runs `multi_plan.py`; FTs carried into GW20 are not lost (the cap is 5).

## 5. Pre-written triggers (if this, then that; written now so nobody decides it in a panic)
| If | Then | Why |
|---|---|---|
| Isak under 60 minutes in two of three starts, benched, or Ekitiké starts ahead of him | Isak → N.Jackson (or Calvert-Lewin if Jason still owns Jackson) + Iwobi → Gibbs-White / Mbeumo | watchlist exit rule; the lateral move becomes a positive one |
| Haaland flagged or rested by Maresca | TC Tavernier GW16 if he started on Wednesday and is fit, else TC Haaland GW17 (NEW A) | chip-plan fallback |
| A starter is out and we have 0 FT | -4 only if the 4-GW gain is above 4 on `multi_plan.py` | rule 14 |
| Jason plays WC or FH | no change for us; log his new squad overlap | our edge is EV |
| Richard fires a chip every week | no change; P2 depends on our captaincy and execution | 4 chips in 4 weeks are expected |
| Brighton rotate after Athens (Thu) | De Cuyper, Groß, Vuskovic start only with two predicted XIs | rule 8 |

## 6. What to expect (honest)
- Our 4-week mean is about 256.
- Against Jason's static XI that is +30. His WC and FH are worth ~20-25, so **the gap goes from 36 to about 25-30 by GW20.**
- Against Richard (+45 on a static XI, four chips worth ~40) we are about level.
- The league is decided in set 2, where everyone has four chips again. Our structural advantages are the best XI on the model, captaincy at +14 on Jason, and a process that now executes. They carry into that half.
