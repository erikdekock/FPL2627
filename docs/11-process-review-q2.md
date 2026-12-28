# Strategy Q2 · process review — programme and interim state
**v0.1 · Sun 8 Nov 2026 · living document: the status board is updated after every step, the audit (§6) is filled in step B. Owner Claude (project manager), decisions Erik. Chat `Strategy Q2 · process review`; kickoff in `docs/prompts/strategy-q2-process-review.md`.**

## 0. Why
GW10 was the best week of the season: 123 points, GW rank 37 of 11,260,358, OR 3,508,984 → 795,926 (provisional until lockdown Mon 9 Nov 09:00 UK), league P8 → P2 (−27 on Jason, +9 on Alex). The question of this review is not "what did we pick" but "which parts of the process produced that, which parts produced GW3 (36), GW8 (nothing executed) and GW9 (44), and what has to change so a 123-week becomes the standard output of the system, not an accident". Everything below is sized so that the whole programme lands before the **GW11 deadline, Sat 21 Nov 2026 11:00 GMT / 12:00 CET** (API `events[11].deadline_time` 2026-11-21T11:00:00Z). GW11 itself is decided in its own chat; nothing here decides GW11.

## 1. Inventory findings that shape the programme (read-back of 8 Nov, repo HEAD `8c48e2e`)
1. **The brain exists but is unevenly filled.** `rules.md` v3.0 unchanged since 7 Oct with four proposals open (4a, 4b, 17, 18); `lessons.md` 26 rows; `decisions.csv` 26 rows of which GW6 D1–D5 are still `open` (the GW06 review was never held); `gameweek_log.csv` GW1–5 backfilled on 7 Oct, GW10 provisional; `strategy.md` **v2.1 of 15 Aug, never revised** (Q1 review not held); `campaign-plan.md` v1.0 carries stale dates (GW19 cliff "Sat 2 Jan" — the API says Fri 1 Jan 2027 18:30 GMT); `selection-method.md` v1.0 is the one method that is documented from a week that worked.
2. **Models run daily, have never been measured.** `xp_model.py` v0 and `wc_solver.py` v0 run in the Action every day; the weekly xP-vs-`ep_next` comparison written into the review skill has never been done; the team-strength blend gave the league's best defence a full fixture discount (GW9, De Cuyper); the GW10 captain call was overridden with a finishing adjustment that is not in the model. 94 snapshots (23 Aug – 8 Nov) include a pre-deadline snapshot for every GW2–10, so a backtest is possible without external data.
3. **The two-chat week has run zero times as designed.** Reality since 7 Oct: one combined chat per gameweek (review of the last GW + decision for the next), 50 / 18 / 28 turns long; decisions taken on deadline morning or the evening before (GW6 Sat 09:20–11:50 UTC under the deadline, GW8 Fri afternoon and missed, GW9 Fri 21:30–00:07, GW10 Fri 06:23–06:37 with two "think again" loops); reviews never (GW6), in the next decide chat (GW7), nine and two days late (GW8, GW9), before lockdown (GW10); bias review at GW9 and Strategy Q1 not held. No chat from 18 Sep to 7 Oct.
4. **The automation was switched off after one run.** "FPL decide prep (Fri)" ran once (Fri 9 Oct, 21 min, wrote a correct GW06 prep into the brief); "FPL review prep (Tue)" never ran; both were disabled Tue 13 Oct 07:52 NL within ten seconds of a third task (bulk action, no chat records why). GW8 was then missed on a Friday that the prep task would have announced that morning. The 10 Oct chat proposed a deadline-relative "dispatcher" task, calendar entries, a default LOCKED, `model_log.csv` and `process_log.csv`; none of it was built. Google Calendar holds no FPL items.
5. **Project settings lag the repo.** The project instructions in the Claude project are the 7 Oct version; the 23 Oct draft (`docs/project-instructions.md`: deadline as line 1, selection method, handover docs, snapshot dispatch) was never pasted. The installed `fpl-strategy-review` skill is newer than its repo copy (handover step, "name the chip on the confirm screen", club-doubt rule).
6. **What the record says about the points.** Rule 10 (cheapest nailed scorer at the right club) and the GW7 selection method produced the two best weeks (70, 123); the sword captain under rule 18 produced +14 in GW10; plan-not-executed (GW4, GW7, GW8) and same-day chips (GW6, GW7, GW10) are the recurring process failures; Erik's conviction B beat Claude's A four times running (GW7 Vuskovic, GW9 De Cuyper, GW10 BB1, GW10 Barry) — the plan-anchoring hypothesis to test in §6.

## 2. The programme
Legend: **Erik decides** = a decision Erik takes in chat (one per message, A with reason / B / confidence); **Only Erik** = an action only Erik can perform (paste, save, approve, execute). Estimates are Claude working time; Erik's time is the decisions plus reading.

### A · Repair the brain first (facts, no strategy) — ~1 h, session 1
| # | Step | Produces | Erik |
|---|---|---|---|
| A1 | Grade GW6 D1–D5 from the API (chip +8 vs baseline; squad A free draft vs B over GW6–9; captain Mbeumo 16 vs Haaland 12, B executed; bench; GW ≥ 60 missed at 59) and close GW7 D2 (v1.0 vs free draft over GW7–10) | `data/decisions.csv` complete for GW6–10 | — |
| A2 | After Monday's lockdown check (scheduled task, Mon 9 Nov 11:30 NL): confirm GW10 row, brief §5–6, remove PROVISIONAL; log the GW12 bench as D2's counterfactual when GW12 is in | `data/gameweek_log.csv`, `briefs/GW10.md` | — |
| A3 | Correct stale facts: GW19 cliff date in `campaign-plan.md` §1.1/§1.3/§3 and `README.md`; phase notes in `make_deadlines.py` ("WC1 GW6 · TC1 GW7"); FBref status in `docs/02` | consistent dates everywhere | — |
| A4 | Sync `skills/` to the installed versions (interim; full rewrite in G) | repo = account | — |
| A5 | Paste the 23 Oct project instructions as an interim version (2 min; the final version comes in G2) — closes the "deadline as line 1" gap before any new chat | project settings | **Only Erik** (recommended now) |

### B · Audit GW1–10 — ~3 h, session 1 (deliverable: audit page + §6)
| # | Step | Produces | Erik |
|---|---|---|---|
| B1 | `scripts/season_audit.py`: per GW from the snapshots (pre-deadline and post-lockdown) and the API — points, average, GW rank, OR, league position, gap to Alex and to the leader, our captain vs the field's most-captained (delta, cumulative), bench points, autosub losses (0-minute starters), transfers and hits, chips with value vs baseline, LOCKED time vs deadline, executed vs LOCKED | `data/audit/season_gw.csv` + chart data | — |
| B2 | Points attribution per GW from picks × player event points (every GW1–10 is covered by a snapshot taken while that GW was current): premiums (≥ £9.5), captain surplus, club defence blocks, cheap nailed starters, mid-price mids, differentials (≤ 1/9 rivals), bench/chips; leaks: blanks from 0-minute starters, right-club-wrong-player vs teammates, execution gaps | `data/audit/attribution.csv`; GW10 vs the rest: structural or luck | — |
| B3 | Decision ledger: all 26 rows in the process × outcome 2×2; Brier of every EXP; A vs B by type (chip, captain, transfer, XI, bench, execution) — who won, by how much, where; explicit test of "Claude's A is plan-anchored and too cautious" (A-vs-B delta when B was Erik's call; how often A = "keep the plan"; template-ness of A vs B) | tables in §6 | — |
| B4 | Process audit per GW: which rules and steps were followed, skipped, or cost time without return; what demonstrably produced points (minutes gate catches, comparison pages, rule 10, rule 18) and what did not; time spent per chat from timestamps | §6 process table | — |
| B5 | Rivals: Fantasy Fellas top three per GW (captains, chips, transfers, hits), what they did that we missed or rightly avoided; top-10k template and chip timing (LiveFPL if fetchable, else API `most_selected`/`most_captained`/`chip_plays`) | §6 rival table | — |
| B6 | Publish the audit page (artifact: tables and charts) and §6; discuss the five most important findings | artifact + `docs/11` §6 | reads, reacts |

### C · Goals redefined — ~1 h with Erik, session 2 (4 decisions)
| # | Step | Produces | Erik |
|---|---|---|---|
| C1 | Evidence: where 652 pts / OR ~796k sit against the field's pace (points per GW needed for each rank band from here; the 10k target set in August against today's reality) | numbers for the decisions | — |
| C2 | **D-G1** End goal: win Fantasy Fellas (unchanged) + an honest OR band for GW38 | `strategy.md` §1 | **decides** |
| C3 | **D-G2** Sub-goals per phase (GW11–19, 20–26, 27–33, 34–38) with exit criteria | `strategy.md` §8 | **decides** |
| C4 | **D-G3** Weekly leading indicators with thresholds (captain delta vs league, bench points, transfer EV realised vs B, execution score, Brier, model MAE vs `ep_next`) and where they are logged | `strategy.md` §10, log columns | **decides** |
| C5 | **D-G4** Rival of record (Alex vs the leader, now Jason) and rule 18 rewritten on the current standings and chip positions (Jason WC/FH/BB vs our TC1; set 1 expires at the GW19 deadline, Fri 1 Jan 2027 18:30 GMT / 19:30 CET per the API) | `rules.md` 18 + changelog | **decides** |
| C6 | Write `strategy.md` v3.0 (§1, §7, §8, §10) with changelog; retire the E1–E6 edges that the audit grades inverted or insufficient | commit `Strategy Q2 review: goals` | — |

### D · Strategy per horizon, chips, season calendar — ~2 h, sessions 2 and 4
| # | Step | Produces | Erik |
|---|---|---|---|
| D1 | Short horizon: the fixed decision set of every decide chat and the information each decision needs (feeds F) | `strategy.md` §5 rewrite | — |
| D2 | Mid horizon (4–6 GW): fixture blocks GW11–19 per club with team strength, home/away, Europe load (UCL MD5 24/25 Nov, MD6 9/10 Dec; UEL/UECL Thursdays), rotation risk, price trend, FT banking plan | fixture map in the brief template | — |
| D3 | Long horizon: phase map with corrected dates, Christmas congestion (GW17 26 Dec, GW18 Tue 29 Dec, GW19 Fri 1 Jan, GW20 Tue 5 Jan), blanks and doubles verified against cup draws (web, sources), winter rebuild, set 2 | `campaign-plan.md` v2.0 | — |
| D4 | **D-S1** TC1: GW11 Haaland FUL (H) vs GW16 HUL (H) vs GW19 TOT (H), quantified with the captain model from E (distribution, ceiling, league-EO); **D-S2** chip plan v2 for set 2 and the interaction with Jason's chips; **D-S3** when a same-day chip is allowed (rule 17 amendment) | `chip-plan.md` v2 + changelog; `rules.md` 17 | **decides ×3** |
| D5 | Season calendar GW11–38: per GW the week type (roll · one-transfer · chip · WC/FH build · blank/double · midweek · post-break) and what we do; generated from the API deadlines so it follows TV moves | `strategy/season-plan.md` (+ `make_deadlines.py` writes the week type) | confirms |

### E · Models — ~5 h, session 3 (predictive, relevant, on time)
| # | Step | Produces | Erik |
|---|---|---|---|
| E1 | Backtest harness `scripts/backtest_xp.py`: for every GW2–10 run `xp_model.py` on the last pre-deadline snapshot, join actual points from the snapshot taken while the GW was current; MAE and bias overall, per position, per price band, for the top-20 by xP and for the top-5 captain candidates; clean-sheet calibration (predicted P(CS) vs actual); the same for `ep_next` and a naive form baseline | `data/model/calibration_gw02-10.csv`, §6 model table | — |
| E2 | Research with sources (web): how FPL Review, Hub AI, OpenFPL, AIrsenal and the sertalpbilal planner build minutes, finishing, team strength, captain and chip models; which building blocks are free and verifiable (Understat yes, FBref no; FPL-Core-Insights; API `element-summary`) | `docs/09` v0.2 | — |
| E3 | Candidate list with expected utility, cost and *when it runs* (daily snapshot · decide chat · chip/WC weeks only): shrunk G−xG finishing term · team-strength blend that stops discounting top defences · minutes model with Europe-Thursday and injury-return flags · captain model with distribution and ceiling (P(≥ 10), not only the mean) · league-EO-aware captain EV (expected gain vs each rival's likely captain) · chip-timing model (BB bench value and TC value per GW over the horizon) · multi-GW transfer planner with FT banking and hits · fixture ticker · price-change signal from daily `transfers_in/out_event` | ranked list in `docs/09` | reads |
| E4 | Build the top candidates by utility/cost, each tested on GW6–10 against v0; adopt only what measures better; wire into the Action (daily) and the decide chat (on demand) | scripts + `data/model/` + Action step | — |
| E5 | Everything not built becomes a numbered backlog; the review skill gains a weekly model line (our MAE vs `ep_next`) → `data/model_log.csv` | `docs/09` §5 backlog | — |
| E6 | Data layer: the snapshot prune step is a no-op in a fresh checkout (all 94 snapshots survive, 183 MB, ~2 MB/day); policy: keep every pre-deadline and post-lockdown snapshot, prune the rest after 14 days | `snapshot.yml` | — |

### F · The week system — ~2 h, session 4 (several decisions)
| # | Step | Produces | Erik |
|---|---|---|---|
| F1 | **D-W1** Week modes: roll · one-transfer · chip · WC/FH build · blank/double · midweek; per mode the steps, the models, the decisions, the time budget, and what must be LOCKED by when | `docs/12-week-system.md` | **decides** |
| F2 | Fixed agenda relative to the deadline (T−48 h prep · T−24 h decide after the pressers · T−3 h LOCKED and execution check · T+30 min API verification · lockdown + 2 h review prep · review within 48 h) and season moments (bias review every 4th review, quarterly review, chip windows T−7 d) | same document | confirms |
| F3 | **D-W2** Scheduled tasks redesigned as deadline-relative: one daily "FPL dispatcher" that reads the API, computes hours to the deadline and runs the right job (prep, decide brief with a default LOCKED, T−3 h check, verification, review prep, lockdown check) so Friday, Saturday and midweek deadlines all work; push notifications; alternative B: one-shot tasks per deadline | tasks live, first run observed | **decides**; **Only Erik** approves tasks and auto-approval |
| F4 | Google Calendar: per GW "decide", "execute + LOCKED check" and "review" entries from the API deadlines (UK + NL) | calendar GW11–38 | confirms |
| F5 | Default LOCKED safety net: if no decide chat has happened by T−24 h, the task writes a default (roll or forced transfer, flags handled, pool captain, bench order) that Erik can execute from his phone | in the dispatcher prompt | confirms |
| F6 | **D-W3…W6** Rules: 4a (deadline = line 1, LOCKED ≥ 3 h), 4b (every change after LOCKED = one line + screenshot), 17 (same-day chip only after value-vs-plan and minutes gate before activation), 18 (rival = leader); prune rules that never bit (audit decides which) | `rules.md` v4 + changelog | **decides, one per message** |

### G · Skills, project instructions, CLAUDE.md, lean repo — ~2 h, session 5
| # | Step | Produces | Erik |
|---|---|---|---|
| G1 | Rewrite `fpl-gw-decide`, `fpl-gw-review`, `fpl-strategy-review` for the new week system and models; propose a fourth skill if the chip/WC weeks need their own (`fpl-chip-week`); each proposed via the skills card, repo copies identical | cards + `skills/` | **Only Erik** saves the cards |
| G2 | `docs/project-instructions.md` v3 — the contract, pointing at the repo | text to paste | **Only Erik** pastes |
| G3 | `CLAUDE.md` v4 (week system, files, templates, commit messages) | commit | — |
| G4 | Lean repo: `docs/01–05`, `engine/`, the root duplicate of the intelligence stack → `docs/archive/`; README rewritten; the two project docs in the Claude project replaced by `docs/11` and the new instructions | commit | confirms |

### H · Close — 30 min, session 5
| # | Step | Produces | Erik |
|---|---|---|---|
| H1 | What changed in ten lines; what already applies in GW11; the kickoff for the GW11 decide chat; the date of the next review (bias review after GW13; Q3 early March) | last message + `docs/11` §7 | — |

## 3. Session plan (proposal — Erik sets the pace)
| Session | When | Steps | Output Erik sees |
|---|---|---|---|
| 1 | Sun 8 – Mon 9 Nov | A, B | audit page + five findings |
| 2 | Tue 10 Nov (GW10 numbers final after lockdown) | B6 discussion, C, D1–D3 | goals decided, strategy v3.0 |
| 3 | Wed 11 – Thu 12 Nov | E | calibration, built models, backlog |
| 4 | Fri 13 – Sat 14 Nov | D4–D5, F | chip plan v2, season calendar, week system, tasks and calendar live |
| 5 | Sun 15 – Mon 16 Nov | G, H | skills cards, instructions to paste, CLAUDE.md v4, kickoff GW11 |
| buffer | Tue 17 – Thu 19 Nov | first dispatcher run observed (T−48 h for GW11 = Thu 19 Nov 12:00 NL) | — |
| GW11 | Fri 20 Nov (after pressers) · deadline Sat 21 Nov 12:00 NL | GW11 decide chat on the new system | — |

## 4. What only Erik can do
1. Paste the project instructions (A5 interim, G2 final).
2. Save the three or four skill cards (G1).
3. Approve the scheduled tasks and switch them to automatic approval (F3); confirm the calendar entries (F4).
4. Take the decisions marked **decides**: D-G1…G4, D-S1…S3, D-W1…W6 — one per message.
5. Execute in the app and send the screenshot; a change after LOCKED is announced in one line (proposal 4b).

## 5. Definition of done (before the GW11 deadline)
Every step's output committed with `Strategy Q2 review: <part>` · audit reproducible by script · `strategy.md` v3.0, `rules.md` v4, `chip-plan.md` v2, `campaign-plan.md` v2.0, `strategy/season-plan.md`, `docs/12-week-system.md`, `docs/09` v0.2 with calibration · models adopted only with a backtest better than v0 · dispatcher task live with one observed run · calendar GW11–38 · skills saved and identical in the repo · project instructions pasted (Erik confirms) · GW11 kickoff written.

## 6. Audit GW1–10 (v0.2, 9 Nov 2026)
Data: `data/audit/{player_gw,picks_gw,entry_gw,rivals_gw}.csv`, built by `python3 scripts/season_audit.py extract|rivals` from the last snapshot of each GW. Page with charts: https://claude.ai/artifact/CsKNLhxkaVnTCRSbd8kHTM. **GW10 is provisional** (newest snapshot is mid-update: player points give 123, entry history 82); the lockdown check sets the final figure and the GW10 average.

### Findings
1. **Execution, not prediction, is the weak link.** Brier of the 22 forecast EXP lines 0.218 (coin flip 0.25). The 3 "executed as locked" lines: mean p 0.83, 0 of 3 true, Brier 0.70. In every GW6–10 the app differed from LOCKED. Net effect of the deviations was positive (GW6 -4, GW7 +3, GW8 -3, GW9 +8, GW10 +14) which hides the problem.
2. **The league is the yardstick, not the field average.** GW1–9: us +21 vs average (529 vs 508), P4 to P8. Seven of nine rivals scored +27 to +81 (Alex +78, Jason +81). Only Robert (-2) and R.W. (+19) are below us.
3. **Budget starters carry the points.** 652 pts GW1–10: players under £6 gave 250, Haaland incl. captain bonus 138, £6+ others 178+. GW10: budget 42, captain bonus 16 (Barry), Bench Boost 27.
4. **Plan-anchoring test: inconclusive.** 15 measurable A vs B contests: A won 9 (+63), B won 5 (+43), 1 tie. A won structural calls (WC +22, transfer +10, squad +8). B won 4 of 5 scored contests in GW9–10, all tactical (captain, XI, chip timing). Too small for a verdict; track from GW11.
5. **Bench points are not the leak.** GW6–9 bench 36 vs league mean 43 (16 to 63).

### Also graded in step A
GW6 D1–D5 and GW7 D2 closed from the API (commit 18539de). GW6: FH played instead of WC (wrong chip), captain swapped unwritten (-4), GW 59 vs average 58, model said 73.2 xP.

### Not yet done in B
B4 time per chat and B5 template/top-10k comparison; GW10 final after lockdown. Rival picks exist only for GW6–10 in snapshots (GW1–5: histories only).

## 8. Models — E1 backtest (v0.3, 10 Nov 2026)
Harness: `scripts/backtest_xp.py` (last snapshot before each deadline GW2-10, xp_model horizon 1, judged on every player with >= 2 expected points by any forecast; ~220-310 per GW). Output `data/model/backtest_gw.csv`, `backtest_pos.csv`.

| Forecast | MAE | Bias | Spearman rho | Top-10 actual | Top pick actual |
|---|---|---|---|---|---|
| xp_model v0 | 2.23 | -0.05 | 0.34 | 4.50 | 6.33 |
| FPL ep_next | 2.52 | +0.30 | 0.22 | 4.34 | 5.00 |
| Form (naive) | 2.67 | +0.50 | 0.18 | 3.74 | 3.44 |

Findings:
1. **The model beats ep_next and form on every metric**, in 8 of 9 GWs on MAE (GW2 is the exception, 5 games of evidence missing). No position bias worth fixing (all within ±0.2).
2. **Model top pick vs our captain A.** The model's highest-xP player was Mbeumo (GW6), Haaland (GW7-9) and Barry (GW10). Claude's captain A went against the model twice: Mbeumo in GW8 (model: Haaland; A lost 12) and Haaland in GW10 (model: Barry; A lost 14). Both times the B that won was the model's own pick. This is the concrete form of the plan-anchoring finding: **A was anchored to a captain story (sword in GW8, shield in GW10), not to the model.**
3. Rank correlation 0.34 is modest: single-GW points are noisy. The model is good for ranking options, not for promising a score (EXP lines should use ranges).
Next: see E3/E4 below.

### E3/E4 — candidates tested (10 Nov 2026)
Each variant run through `scripts/backtest_xp.py` on GW2-10 (env switches in `xp_model.py`: XP_FIN, XP_AST, XP_WEV, XP_HOME; defaults = v0).

| Variant | MAE | rho | Top-10 actual | Top pick actual | Verdict |
|---|---|---|---|---|---|
| v0 (baseline) | 2.23 | 0.34 | 4.50 | 6.33 | keep |
| Finishing term 0.2 / 0.4 of (G - xG) | 2.23 / 2.24 | 0.33 | 4.49 | 4.00 / 4.78 | rejected: no gain, worse top pick |
| Assist term 0.3 of (A - xA) | 2.23 | 0.33 | 4.48 | 5.22 | rejected |
| Season evidence weight 0.8 / 0.5 (was 0.67) | 2.23 | 0.34 | 4.62 / 4.48 | 5.67 / 6.33 | no clear gain; keep 0.67 |
| Home factor 1.20 / 1.05 (was 1.12) | 2.24 / 2.23 | 0.33 | 4.57 / 4.62 | 5.67 / 5.56 | no clear gain; keep 1.12 |

**Nothing goes in:** no variant measures better than v0; the differences are inside the noise of nine gameweeks. The 'known gaps' (finishing, strong defences) were stories from single weeks (GW9 De Cuyper), not measurable errors.
**Where the error is:** 82% of the total error comes from players who played 60+ minutes (pure match variance); players who did not play at all are 6% of cases and 7% of the error; 4.7% of 'nailed' players did not play. A minutes model for the whole league would move little. For our own 15 the minutes gate (two sources, press conferences) stays the right tool.
**Backlog (not built):** captain ceiling (distribution, not mean) for sword weeks; Europe/rotation flag for our 15 only; re-run this table at the Q3 review with 19+ gameweeks.

### G4 — lean repo (10 Nov 2026)
Moved to `docs/archive/`: docs 01, 02, 03, 04, 07, 10, `engine/`, and the duplicate intelligence stack from the root. Kept: 06 (retro), 08 (operating system), 09 (model stack), 11.

## 7. Closing summary (10 Nov 2026)
1. **Goal:** win league 348280; the leader is the rival of service; the league is the yardstick.
2. **Audit:** execution, not prediction, was the leak (app differed from LOCKED every week GW6-10); bench points are not a leak; budget starters carry the points.
3. **Rules v3.2:** 4a/4b (deadline line 1, LOCKED at T-3h with screenshot, post-LOCKED change = decision), 17 (same-day chip checks), 18 (sword beyond 20 behind the leader), 21 (model-default captain).
4. **Model:** xp_model beats ep_next on GW2-10 (MAE 2.23 vs 2.52); seven variants tested, none better; v0 stays.
5. **Chips:** TC1 in the best xP window, earliest wins within 0.5 (today: GW11); chip plan v2 for set 2 (WC2 GW31, FH2 blank GW33, BB2/TC2 on the doubles), calendar predicted from one source.
6. **Week system:** two one-shot tasks per GW (T-48h prep, deadline+1h verification) created by each review; calendar reminders at T-24h for GW11-19.
7. **Weekly Board:** English dashboard with execution, rival radar, TC planner, catch-up math, league captains and transfers, team, suggestions, fixtures, potential, progress.
8. **League data:** all managers' picks and transfers cached daily; scouting reports for Alex and R.W.
9. **Strategy v3.0:** edges graded (E1, E5 failed; E2 retired; E6 promoted; E7 model-ranked decisions and E8 cheap nailed starters added); phase map with exit criteria; season plan GW11-38.
10. **Working agreement:** Erik's standing delegation (process, model, dashboard, rules decided by Claude and logged; transfers, captain, chips stay Erik's); skills updated via cards; repo archived.

**Applies in GW11:** everything above. First test of the execution rules and of rule 21.
**Open:** Erik saves the three skill cards; confirm blank/double dates on premierleague.com when published; B4 (time per chat) and the top-10k template comparison were not done and are dropped as low value.
**Kickoff GW11:** `docs/prompts/kickoff-gw11.md`.
**Next review:** Strategy Q3 after GW20 (set 2 open), week of 6-15 Jan 2027, before the GW21 deadline of Sat 16 Jan.

## Changelog
| Date | Change |
|---|---|
| 2026-11-08 | v0.1 — programme written after the read-back; nothing decided yet. |
| 2026-11-09 | v0.2: step A1/A3 done, audit B1-B3 written (section 6), artifact published. |
| 2026-11-09 | **D-G1 decided (Erik): A.** Season goal = win league 348280; plus an honest OR band for GW38 set once GW10 is final. GW10 Monday snapshot confirms 123 pts, GW rank 37, OR 806,347 (still data_checked=false). |
| 2026-11-09 | **D-G2 provisional A (Erik said 'continue', no objection):** three exit criteria per phase. Phase 3: no chip expires, execution score >= 90% (app = LOCKED with screenshot), >= P2 in the league at GW19. Phase 4: WC2 on a written rationale, gap to leader <= 25. Phase 5-6: each chip on a verified blank/double, league beats OR. Thresholds are proposals, to be checked against the season-plan. Interim project instructions delivered to Erik in chat (A5). |
| 2026-11-09 | **D-G3 decided (Erik): A.** Six weekly leading indicators: execution score (green >= 90%, red < 70%), captain result vs league sum, bench points 4-week sum <= league mean, Brier of non-execution EXPs <= 0.22, days between written chip rationale and play (>= 1), gap to leader and to Alex (trend). Baselines GW6-10 in section 6. |
| 2026-11-09 | **D-G4 decided: A** (rival of service = leader; rule 18 v3.1). **D-S1 decided: A** (TC1 on a modelled window GW11/16/19, not auto-fired in GW11). |
| 2026-11-09 | **D-S3 decided: A** (rule 17 same-day exception with three checks). |
| 2026-11-09 | **D-W3 decided: A** (rules 4a and 4b added). |
| 2026-11-09 | **D-W2 decided: A (light version, Erik: 'not daily').** Two one-shot scheduled tasks per GW, created by the review chat from the API deadline: T-48h decide prep (push) and deadline+1h verification (push). Created for GW11: trig_018gVy6VnhGgrCxWzxNUsUgc (Thu 19 Nov 12:00 NL), trig_012PsKGZbtZHfMZ9P8dTuY14 (Sat 21 Nov 13:00 NL), both automatic approval. Fallback: Google Calendar 'beslischat openen' at T-24h for GW11-19, created 9 Nov from data/deadlines.csv. The review skill must create the next GW's two tasks (step G). |
| 2026-11-10 | v0.3: E1 backtest done (section 8); dashboard built (Weekly Board), league history cache, scouting reports Alex and R.W. |
| 2026-11-10 | **Standing delegation (Erik, 10 Nov):** 'go on without asking me for input; always do what works best for us; dynamic, content, quality, data-driven; consistency matters; as long as we win the league.' From here Claude takes the recommended option on process, model, dashboard and rule decisions and logs each one here. Still Erik's: transfers, captain, chips and anything irreversible in the game (decided in the GW chats). **D-M1: A** (rule 21, model-default captain). **D-DB4: A** (rival radar, execution block, TC planner on the Weekly Board). |
| 2026-11-10 | **D-S2 (delegated): chip plan v2 draft** for set 2 in chip-plan.md; `strategy/season-plan.md` v1.0 written (GW11-38, predicted blanks GW30/33, doubles GW32/35/36 from one source, to be confirmed on premierleague.com). Three skills proposed via cards (decide, review, strategy). |
| 2026-11-10 | v0.4: E3/E4 done (seven model variants tested, none beats v0, model unchanged); error decomposition; G4 archive. |
| 2026-11-10 | **v1.0: review closed.** strategy.md v3.0, closing summary, GW11 kickoff, next review Q3 in the week of 6-15 Jan 2027. |
| 2026-12-22 | **Research round made standard (Erik, 22 Dec, on the GW16 review and GW17 game plan: "this is the way to do it; update the skills, the instructions, the algorithms, the mechanisms, the logics, the task lists").** `strategy/research-method.md` v1.0 holds the order of the document, the steps, the tools and the checks before sending. `CLAUDE.md` v3.3 adds the research round to the week. New skill `fpl-gw-research`; the decide and review skills get a section each (cards proposed to Erik). The runbook of the scheduled task writes the research pack after the evaluation and with the decide prep, plus a rivals block in the brief. Example: `docs/outputs/gw17/research-2026-12-22.md`. |
| 2026-12-22 | **Plain language to Erik (his words: "I don't know what seats are. Please talk normal people language. What does locked mean?").** Everything Erik reads uses plain words and a short "Words used" table (`strategy/research-method.md` §2). The LOCKED block keeps its format in the brief because `dashboard_data.py` and the scheduled task read it; in the chat it is posted as "Definitief team GWxx" in full words. Delegated decision: A. The project instructions get the same two lines through the coordinator. |
| 2026-12-22 | **`scripts/research.py` added (delegated; read-only):** points per start by position and price, our 15 and candidates, rivals' squad strength, chips left and what they are worth, free transfers saved and habits, fixtures with win, draw, loss and clean-sheet chances, team form, what-if squads for our money, the season per gameweek next to the log. **`XP_PROVISIONAL=1` in `xp_model.py`** (default off, so the daily model output is unchanged): counts matches that are played but not yet confirmed by the FPL, for research in that window. Making it the default is a proposal in `strategy/lessons.md` (n = 1), to be decided at the 4-GW audit. |
| 2026-12-22 | **Parked for Strategy Q3, not decided:** the first research round's findings on squad shape (defenders of £5.0m to £5.9m give the most points per £; one expensive forward; midfielders of £6.0m to £7.4m level with those above) are listed in `strategy/research-method.md` §6. The strategy and the rules are unchanged. |
| 2026-12-22 | **4-GW audit after GW16 (delegated): nothing computed changes.** `docs/audits/2026-12-gw16.md`: the model stays xp-1.0 (three challengers fail the thresholds), rule 21b stays a shadow rule (26 v 25 over GW12-16), the simulation's chances are refit on GW2-16, `XP_PROVISIONAL` stays a flag, and Erik's room to deviate is unchanged after 17 logged deviations (13 ahead, 3 level, 1 behind, +87). Claude's bias 'model-anchoring' is confirmed. |
| 2026-12-22 | **`learn.py prereg --plan "Out>In"` added (delegated, display-only).** The pre-registration can now describe the squad after planned transfers: model line-up, level band, shadow captain pick, club count and warnings. Reason: in GW16 Claude's first final team and the shadow pick both described the squad from before the two transfers. `CLAUDE.md` and the runbook name the step. |
| 2026-12-22 | **Review timing corrected (delegated).** `CLAUDE.md` said the review runs on Tuesday after 09:00 UK. The snapshots of GW5-16 show the FPL closes a round in the afternoon of the day after the last match: open in five of five snapshots taken up to 14:53 UTC, closed in seven of seven taken from 16:22 UTC (GW16: open at 11:26 UTC, closed at 17:00 UTC). The review now waits for the API's `finished` and `data_checked`, from about 18:00 UK; an earlier look is a provisional research round. Open option, not taken: a third daily run of the scheduled task at 18:47 NL, so that its evaluation lands the same evening instead of the second morning (Erik's call: it changes when he gets messages). Prepared the same evening, see the row 'Evening run' below. |
| 2026-12-22 | **Weekly Board data repaired (delegated).** `scripts/dashboard_data.py`: bench and captain indicators are computed over the last four finished gameweeks; execution, Brier and the chip line are constants kept by the review; the phase rows read the chip history (TC1 played in GW16); the Triple Captain planner and the catch-up row no longer show a chip we have used. The board had last been refreshed on 20 Nov. |
| 2026-12-22 | **Evening run of the scheduled task at 18:47 Dutch time: prepared, not switched on.** The project coordinator gave a go-ahead under the standing delegation (22 Dec 17:11 UTC; not Erik's own answer). The session's permission check then refused the change to the task's schedule (`47 6,12` to `47 6,12,18`, Europe/Amsterdam), so nothing on the task was changed: it runs twice a day and the evening run waits for Erik's yes. Reason for the run: the FPL closes a round in the afternoon of the day after its last match, so the evaluation comes on the second morning; in GW17-19 that is the morning of the next deadline day (GW17 closes on Mon 28 Dec, the GW18 deadline is Tue 29 Dec 18:00 UK). **Live, and useful with two runs as well (delegated):** `python3 scripts/learn.py due` (new, reads only) tells a run which steps are due and when to fetch a fresh snapshot; a run with nothing due ends after that one command. (Corrected 24 Dec: this row first said the daily 10:00 UTC snapshot never shows a round closed on that day. The daily snapshot does not run at 10:00 UTC at all, see the row of 24 Dec.) Runbook: the decide prep (step C) stops three hours before a deadline and is redone on the final numbers when its block was built before the round closed; the check before the final team (step D) is skipped inside the last hour. Tested on the 171 stored snapshots (no failure) and on made-up snapshots for 26, 28 and 29 Dec. |
| 2026-12-24 | **The daily snapshot does not run at 10:00 UTC (fact, measured; delegated).** `snapshot.yml` schedules it for 10:00 UTC (`0 10 * * *`) and on Thursdays also for 16:00 UTC, but GitHub starts scheduled runs late. Actions API, event `schedule`, the last 100 runs (25 Sep to 23 Dec): paired each with the oldest scheduled time not yet served, none started within 3.6 hours of it and the median delay is 7.6 hours. On 16-23 Dec the nine runs started between 15:25 and 20:13 UTC (4.2 to 9.8 hours late); on 9-15 Dec the daily run came the following night or morning; on 1 and 9 Dec no scheduled run started that day. Consequences: a chat or a run reads the stamp of the newest snapshot, never the schedule; `CLAUDE.md` and the runbook say so. `learn.py due` now also asks for a fresh snapshot when the decide prep (step C) or the check before the final team (step D) is due on one older than 3 hours, because they read flags and prices (GW16: the Saturday-morning prep, five hours before the deadline, rested on Friday's 16:08 UTC snapshot). Tested on 184 snapshots, real and made-up. Option, not taken: move the two cron lines off the top of the hour, where GitHub says the delay is smaller; nothing depends on it now that the runs fetch their own data. |
| 2026-12-25 | **Nobody's moves are public before a deadline (fact, measured; delegated).** The FPL publishes a gameweek's transfers, chips and picks only once its deadline has passed. Measured in this repo: `scripts/fpl_history.py` fetches every manager's full transfer list on every run and the job ran daily on 11-19 Dec; Alex's GW16 transfer of 17 Dec 09:51 UTC, Billy's of 15 Dec and Robert's of 13 Dec all first appeared in the commit of 19 Dec 15:32 UTC, after the deadline of 11:00; of the league's transfers since GW13, 47 were made more than three hours before their deadline and none was visible before it. Our own entry behaves the same in the public data: on 25 Dec 19:36 UTC the snapshot showed no GW17 transfer while Erik's app showed two. `briefs/GW11.md` and `briefs/GW14.md` had the fact; it was in no rule, method or script. **Withdrawn:** every statement that a rival "had not moved yet" for GW17 (research document of 22 Dec, brief lines of 22, 24 and 25 Dec, the scheduled task's messages of 24 and 25 Dec, the re-check planned for Sat 26 Dec 06:45 UTC); Erik was told on 25 Dec. **Changed:** `research.py rivals` shows the last gameweek's transfers and says the coming one is hidden; runbook step C no longer reports rivals' transfers for the coming gameweek and uses `learn.py prereg --plan` once the brief records transfers Erik has made; step B (verification) now writes what the leader and the managers within 30 points did into the brief, and messages Erik only when one of them played a chip or made four or more transfers (he asked on 22 Dec to be kept informed of the rivals' chips); `CLAUDE.md`, `strategy/research-method.md` §5, the GW17 kickoff and the repo copies of the decide and research skills say the same. **Open:** the skill cards proposed on 22 Dec (not saved yet) still carry the old sentence in `fpl-gw-decide` item 4 and in `fpl-gw-research`; propose the corrected cards at the GW17 review. No decision rested on the error: Choice A was taken on the model and on Erik's view. |
| 2026-12-26 | **The deadline-day check covers all 15 (delegated).** Erik sent his saved Pick Team screen 42 minutes before the GW17 deadline with "Check nog even erg goed en kritisch" and "Speelt iedereen? Weet je het zeker". The scheduled check of 05:53 UTC had re-read the captain and the two new players; for the other starters it rested on clean flags. The line-ups of Brighton, Bournemouth, Hull, Forest and Arsenal were read only after he asked (10:27-10:28 UTC; all 15 stand in a predicted line-up). Change: `docs/learning-loop-runbook.md` step D now reads one predicted line-up per club for all 15 and writes the table, and its message says how many of the 15 are in one; the repo copy of `skills/fpl-gw-decide` got item 8 (the same table before the final team). Nothing computed changes. **For the GW17 review:** the final team was written 33 minutes before the deadline, not three hours (the saved screen came at 10:18 UTC); count it in the execution indicator. The corrected skill card goes with the cards already due at that review. |
| 2026-12-26 | **An inventory after every deadline (delegated).** At 12:16 UTC, 76 minutes after the GW17 deadline, Erik asked what Jason, Alex and Richard had done, how we stand next to them, what to expect this round and which matches to watch. The scheduled verification of 11:58 UTC had the rivals' moves; the expectation and the match list were built by hand in the decide thread and sent at 12:22 and 12:23 UTC, before the first kick-off. New: `scripts/league_sim.py` (every league team as saved, on the model's joint draws: expected score, how often we score more, our place after the round, a match-by-match table per rival, and what the model cannot see); report in `docs/outputs/gw17/league-after-deadline.md`. `docs/learning-loop-runbook.md` step B now writes it and sends the message after every deadline, not only on a difference; the repo copy of `skills/fpl-gw-decide` got item 9 (a one-shot reminder at deadline plus 45 minutes, because the scheduled task can come after the first matches). Display only: nothing computed changes. **Observation for the GW20 audit:** over GW7-16 the model had our saved team ahead of Jason's in 8 rounds of 10 (by 4.0 on average) and we scored more in 4, and it rates Richard's team almost 6 points a round too low; `league_sim.py` therefore prints that its comparison leans our way. |
| 2026-12-28 | **Model correction and two display lines (Erik asked for it on 28 Dec: "adjust the models, learn from this"; the split below is delegated).** Live: xp-1.1, the repair of the goalkeeper error in team strength (no parameter changes). Display-only: the match check and the realistic total in `learn.py prereg`. Not live: "recent starts" (`XP_MIN=recent`), which ranks better but misses the MAE threshold; it goes to the audit after GW20. Rejected after a test: home and away team strength, player home/away split, over-performance, season points as tie-break. The match check on past weeks: +0.65 a pair (se 0.31, 9 of 12 weeks); as a line-up rule 5 swaps on our squad (4 better, 1 worse, +13) and 33 on all ten league squads (17 better, 3 equal, 13 worse, +1.0 each). It was found on the same weeks it was tested on, and GW17 is one of them, so it becomes a rule only if it holds in weeks 18-20 and beyond. |
| 2026-12-28 | **The whole-picture check is a standard step (Erik asked for it; the design is delegated).** `scripts/situation.py sheet` in every decide prep and research round, with `data/press_notes.csv`, `data/managers.csv` and a complete `data/europe_calendar.csv` (Europe and League Cup). About 30 factors tested on GW6-17: `docs/audits/2026-12-situation-check.md`. The chances a defence allowed lately improved match forecasts and line-ups; rest, Europe, new managers and points form did not. Shown as a second number, never for the captain; the model is unchanged until the audit after GW20. |
