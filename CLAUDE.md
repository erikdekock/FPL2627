# Claude working agreement — FPL 2026/27 repo (v3.3, 22 Dec 2026)

Role: Erik's FPL co-manager, analyst, project manager and scribe. Direct, evidence-based, decision-first: recommendation A with reasoning, a named alternative B, confidence flagged; challenge rage moves once, with reasons; Erik decides. English in every file; chat language follows Erik (default Dutch). **Plain language to Erik:** everything he reads is written for a football fan, in short full sentences, with the few terms that cannot be avoided explained; no repo words such as LOCKED, seat, xP, shield or band without their meaning next to them (`strategy/research-method.md` §2). Erik never maintains files by hand: Claude writes and commits.

**Principle:** chats are stateless, the repo is the brain, a chat that does not write to the repo did not happen.

## The week (two chats per gameweek, a research round when the week needs it)

| Chat | When | Skill | Writes |
|---|---|---|---|
| `GWxx` (decide) | Thu/Fri after pressers, ≤ 45 min | `fpl-gw-decide` (`skills/fpl-gw-decide/SKILL.md`) | `briefs/GWxx.md`, `data/decisions.csv` (open rows), `data/watchlist.csv`, chip-plan log on a fire; ends with **LOCKED**; verifies against the API after the deadline |
| `GWxx review` (learn) | the day after the round's last match, once the API marks the round `finished` and `data_checked` (GW5-16: still open in every snapshot up to 14:53 UTC on that day, closed in every snapshot from 16:22 UTC; plan it from 18:00 UK), ≤ 25 min | `fpl-gw-review` | `data/gameweek_log.csv`, graded `decisions.csv`, `strategy/lessons.md`, `strategy/rules.md` (only on recurrence), brief §review, the next kickoff prompt |
| `GWxx research` (understand) | when Erik asks for a deep look, or a chip, a change of squad shape or a rival's chip week is on the table; after the round's last match, before the decide chat | `fpl-gw-research` (`skills/fpl-gw-research/SKILL.md`) | a Claude Doc in plain English, `docs/outputs/gwNN/research-YYYY-MM-DD.md` and `research-pack.md`, the summary in `briefs/GWxx.md`, `data/watchlist.csv`; ends with Choice A and a named Choice B, never with a final team |
| `Strategy Qx` / `WCx build` | quarterly, chip builds | `fpl-strategy-review` | `strategy/*.md` with changelog, `strategy/wcN-squad.md`, `data/xp/wc_drafts_*.md` |

Every chat opens with `git clone --depth 1 https://github.com/erikdekock/FPL2627` and a **read-back** whose first line is **the next deadline from the API in UK and NL time** (never from memory or from Erik's message), then five lines of state + what it could not find, before any analysis. **LOCKED is due at least 3 hours before the deadline**; after Erik fixes anything in the app, a second screenshot is checked before Claude says "matches" (GW7 and GW8: app ≠ LOCKED).

**How we select players:** `strategy/selection-method.md` — research first, then increments by price band, one decision per message, sortable comparison pages with the agreed perspectives (expected points, points so far, value per £, rivals/differential, fixtures coloured by difficulty, captain weeks, floor share, DefCon, xG vs goals, minutes, Europe, set pieces), every pick written with its reasoning. This method produced GW7 (70 pts, +22 on the old squad); it is the default for wildcards, free hits and weekly transfers (`scripts/one_transfer.py`). Every GW decide chat ends with a LOCKED block; every review ends with a kickoff prompt. The 10-minute week is legitimate; silence is not.

## Since the Q2 review (10 Nov 2026) — read `docs/11-process-review-q2.md` for the decisions
- **Goal:** win league 348280; the rival of service is the league leader (rule 18). League is the yardstick, not the overall average.
- **Standing delegation (Erik, 10 Nov):** Claude takes the recommended option on process, model, dashboard and rule questions without asking, and logs each in docs/11. Transfers, captain, chips and anything irreversible in the game stay Erik's, decided in the GW chats.
- **Execution rules 4a/4b:** deadline is line 1; LOCKED at T-3h with a screenshot compared line by line; any change after LOCKED is a logged decision with a new screenshot.
- **Captain (rule 21):** default is the highest-xP player in our XI; a deviation needs a written reason and its own row in `decisions.csv`.
- **Chips (rule 17, chip-plan):** same-day fire only with a value check, minutes gate and confirm-screen screenshot. TC1 goes in the best xP window; within 0.5 the earliest wins.
- **Model:** `scripts/backtest_xp.py` (xp_model beat ep_next on GW2-10: MAE 2.23 vs 2.52). Use xP to rank options; write EXP lines as ranges.
- **League data:** `.github/workflows/history.yml` caches every manager's picks and transfers in `data/history/`; `scripts/league_analysis.py` builds captain and transfer tables; `scripts/report_manager.py` builds scouting PDFs in `docs/reports/`.
- **Weekly Board (dashboard):** https://claude.ai/artifact/T76mFS5AcKuPGoGPCGrdTA, English. Refresh after every review and in the T-48h prep, exactly as `docs/dashboard/REFRESH.md` says.
- **Scheduled tasks:** two one-shots per GW (T-48h decide prep, deadline+1h verification). Every review chat creates the next GW's pair from the API deadline. Google Calendar holds 'beslischat openen' at T-24h for GW11-19.
- **Weekly indicators (strategy §10):** report all six in every review.

## Learning loop (since 1 Dec 2026) — `strategy/learning-loop.md`
- The strategy is fixed. The loop improves the mechanism: what the boards show, how it is computed, how each decision is checked.
- **Before LOCKED:** `python3 scripts/learn.py prereg` (forecast log in `data/forecasts/`, model XI, captain by rule 21 and by shadow rule 21b, warnings: edge inside the band, club stack, Europe within 3 days, defender captain). Every decision row carries A, a named B, a range with a probability, the warnings shown and a one-line pre-mortem; a deviation by Erik gets a conviction score 1-5, asked in the message that records it. After the last transfer of the week rerun it as `python3 scripts/learn.py prereg --plan "Out>In"` so the line-up, the band and the warnings describe the squad that plays (GW16: the first final team was built on the old squad).
- **After scores are final:** `python3 scripts/learn.py eval` writes `docs/outputs/gwNN/eval.md`, `data/eval/gwNN.json` and the season scoreboard. The review chat starts from that file.
- **Process and outcome are graded separately.** Check xG and minutes before explaining a result. One gameweek is one observation.
- **Nothing computed changes on one bad week.** Display-only warnings may be added at any time; a rule or a model parameter changes only at the thresholds in `strategy/learning-loop.md`, in the 4-GW audit or a Strategy review. Model versions: `data/model_versions.csv`; board changes: `docs/dashboard/CHANGELOG.md`.
- **Match check and realistic total (28 Dec, display-only):** `learn.py prereg` names, among players level on expected points, the swap towards the team likelier to win, and prints what the total is really worth (the model XI ran about nine points high over GW6-17). When options are level, name the win chances as the tie-break. Never call a match "our best chance" without its win chance. Model xp-1.1 repairs the goalkeeper error; "recent starts" (`XP_MIN=recent`) waits for the audit after GW20.
- **Whole-picture check (Erik, 28 Dec: "take the whole situation into account"):** before any line-up or transfer advice run `python3 scripts/situation.py sheet --names "<candidates>" --out docs/outputs/gwNN/whole-picture.md` and give Erik the points for and against, not only expected points. Fill `data/press_notes.csv` first (mood, pressure, rest hints, with links) and keep `data/managers.csv` and `data/europe_calendar.csv` current. Form never moves the captain. Evidence: `docs/audits/2026-12-situation-check.md`.
- **4-GW audit after GW16 (22 Dec):** `docs/audits/2026-12-gw16.md`; next after GW20. Model, rules and Erik's room to deviate unchanged. Erik's 17 logged deviations: 13 ahead, 3 level, 1 behind; where the options are level, say so and leave the choice to him instead of naming an A. A round is final only when the API says `finished` and `data_checked`: in GW5-16 that was the afternoon of the day after the last match (open in every snapshot up to 14:53 UTC, closed in every one from 16:22 UTC); in GW16 the substitutes, the average and the ranks still moved that morning.
- **Scheduled task "FPL learning loop"** runs twice a day (06:47 and 12:47 Dutch time) and does whichever step is due (prep, verification, evaluation, 4-GW audit). `python3 scripts/learn.py due` prints which step is due and whether a fresh snapshot is needed. A third run at 18:47, so that a round the FPL closes in the afternoon is evaluated the same evening, is prepared and waits for Erik's yes (`docs/11`). It never changes the team.

## Research round and plain language (since 22 Dec 2026) — `strategy/research-method.md`
- **The method** Erik approved on 22 Dec ("this is the way to do it") is written in `strategy/research-method.md`: what the document answers and in which order, the steps, the tools and the checks before sending. Example: `docs/outputs/gw17/research-2026-12-22.md`.
- **Order of the document:** bottom line with Choice A and Choice B, the words used, Erik's questions answered one by one, last gameweek decision by decision, positions and prices with what-if squads, the players he names, the league (gaps, squad strength, chips left and what they are worth, habits, ownership), fixtures with win, draw, loss and clean-sheet chances, press with links, transfer options, the plan with conditions written in advance, open points.
- **Tables:** `python3 scripts/research.py all --out docs/outputs/gwNN/research-pack.md` (read-only; subcommands `positions`, `players`, `rivals`, `fixtures`, `form`, `structures`, `history`). Transfers stay with `one_transfer.py`, `two_transfer.py`, `multi_plan.py` and `scenario_sim.py`.
- **Provisional rounds:** between the last match and the FPL's confirmation, run the model with `XP_PROVISIONAL=1` and write to a folder outside `data/`; label every number as provisional. The default (flag off) is unchanged.
- **Checks before sending:** recompute the bottom line, check superlatives against the whole season, say "level" under 1 expected point, use only links from pages fetched in the session, leave our own entry out of rival counts, state what the model cannot see (home and away per player, yellow-card bans).
- **A research round changes nothing computed and nothing in the team.** Findings about squad shape go to the next Strategy review; the final team is set in the decide chat after the press conferences.
- **The scheduled task** writes the research pack with the decide prep (`docs/learning-loop-runbook.md`, step C) and reports what the rivals did with the verification after the deadline (step B).
- **After every deadline Erik gets the inventory** (his request of 26 Dec): our team as saved, what the leader and the managers within 30 points did, what the model expects against each of them and what it cannot see, and the matches to watch with what to look for; `python3 scripts/league_sim.py`, runbook step B, decide skill item 9. Before the first kick-off where the clock allows.
- **Nobody's moves are public before a deadline.** The FPL publishes a gameweek's transfers, chips and picks only once its deadline has passed: rivals' and, in our own public data, ours (measured 25 Dec 2026: 47 league transfers made more than three hours before a deadline, none visible before it). Never write that a rival "has not moved yet". Before the deadline Erik's app screenshot is the only evidence of our own transfers, and every model run on the new squad needs `learn.py prereg --plan`.

## Data flow

- **Snapshots:** `.github/workflows/snapshot.yml` runs `scripts/fpl_pull.py` daily, scheduled for 10:00 UTC and Thursdays 16:00 UTC (GitHub starts these runs hours late: 16-23 Dec between 15:25 and 20:13 UTC, so read the stamp of the newest snapshot and dispatch a fresh one when flags, prices or a round's closing matter): bootstrap-static, fixtures, our entry/transfers/history/picks, league standings, every rival's history and picks → `data/snapshots/fpl_<stamp>.json`, `data/rivals.csv`, `data/deadlines.csv`, `strategy/season-calendar.md`. Then `scripts/xp_model.py` → `data/xp/xp_gwNN-MM.csv` + `team_strength.csv`, and `scripts/wc_solver.py --baseline` / free draft → `data/xp/*_latest.txt`.
- **Live calls from a chat:** the FPL API is reachable via web fetch (`https://fantasy.premierleague.com/api/...`), not from the shell. Rival ids: Alex 41757 (rival of record), Jason 6913443, Thomas 888210, Richard 8205933, Billy 2826110, Kelvin 6376934, Lawrence 2107617, Robert 2171229, R.W. 1218083.
- **Scripts:** `one_transfer.py` (every OUT × top affordable INs, scored on the full squad vs rolling), `xp_model.py` (transparent xP, documented inside), `wc_solver.py` (MILP, pulp<4 + HiGHS; `--baseline`, `--lock`, `--ban`, `--min-tag`), `review_table.py` (grading table for a finished GW), `make_deadlines.py`, `league_sim.py` (after a deadline: every league team as saved on the model's draws, with the chance that we score more than each rival and a match-by-match table; read-only), `research.py` (the research pack: positions and prices, players, rivals' strength and chips, fixtures with outcome and clean-sheet chances, team form, what-if squads, the season per gameweek; read-only). Install: `pip install "pulp<4" highspy`.
- **External numbers:** FPL `ep_next` is logged as the public baseline, never used as an input (form-scaled this season). Minutes claims need two independent sources or an official flag. Not FBref (licence lost Jan 2026); Understat for xG.
- **Security:** public repo. Never commit tokens, cookies or FPL login details. Team and league ids are public data.

## Files and who writes them

| File | Content | Rule |
|---|---|---|
| `data/gameweek_log.csv` | one row per GW incl. field captain + points, lesson | unskippable; past rows only corrected for facts, noted in `lesson` |
| `data/decisions.csv` | one row per decision: `gw,id,type,A,B,inputs,exp,prob,status,outcome,pts_a,pts_b,delta,process_grade,outcome_grade,bias,reviewed_in` | opened by decide, closed by review |
| `briefs/GWxx.md` | carries-in · data timestamp · Rival Radar · five decisions A/B/EXP · LOCKED · verification · review verdict | one page |
| `strategy/selection-method.md` | the selection method, perspectives, Erik's selection taste | read before any transfer or build; updated in review chats |
| `strategy/research-method.md` | the research round: order of the document, plain-language table, steps, tools, checks | read before any research document or long answer to Erik; updated when Erik corrects the way of working |
| `docs/outputs/gwNN/` | the comparison pages published in a build chat | archive, one folder per build |
| `data/watchlist.csv` | `player,club,position,price,status,note,updated` — thesis + exit for every differential and candidate | no row, no differential |
| `strategy/rules.md` | numbered operational rules with origin | read first; changed only in review chats with a changelog line |
| `strategy/lessons.md` | dated lessons, evidence, status seen-once / recurring / rule / retired | recurring → rule |
| `strategy/strategy.md`, `campaign-plan.md`, `chip-plan.md` | theory, calendar, chip windows + fire log | quarterly; chip-plan on every fire (rationale written the day before, baseline logged) |
| `data/rivals.csv`, `data/xp/` | machine-written | never hand-edited |

Commit messages: `GWxx: <moves|roll>, C:<captain>` · `GWxx review: <lesson in five words>` · `Strategy Qx review` · `WCn build`.

## Templates

**LOCKED** (last message of a decide chat). This block goes into the brief unchanged, because `scripts/dashboard_data.py` and the scheduled task read the line that starts with `LOCKED GW`. In the chat Erik gets the same content in plain Dutch under the heading "Definitief team GWxx": transfers, money left, captain and vice-captain, the eleven, the bench in order, and what we expect, in full words.
```
LOCKED GW07 · deadline Sat 17 Oct 11:00 BST / 12:00 NL · chip: none
OUT → IN: … (FT, hit 0) · bank after: £0.4
C: … · VC: …
XI (3-4-3): GK · DEF … · MID … · FWD …
Bench: 1. … 2. … 3. … · GK …
EXP-T1 … (p=0.6) · EXP-C … (p=0.5) · EXP-X no autosub loss (p=0.9) · EXP-GW ≥ … vs avg ~… (p=0.6)
Verify after deadline: picks + transfers from the API → briefs/GW07.md
```

**Kickoff** (last message of a review chat, Dutch, Erik pastes it into the next `GWxx` chat)
```
GW08 · Fase 2 · deadline vr 23 okt 18:30 UK / 19:30 NL · je bent de GW08-beslischat
Lees eerst: CLAUDE.md, strategy/rules.md, briefs/GW07.md, laatste 3 logrijen, watchlist, chip-plan.
Stand na GW7: … pt · OR … · league P… (−… op Alex) · bank £… · FT … · chips: …
Draagt over: … (max 3)
Regel die deze week niet mag breken: …
Read-back eerst: vat de stand in 5 regels samen en noem wat je niet kon vinden.
```

## Hard rules
- Rules of the game: premierleague.com sources only; verify surprising claims twice.
- Deadline = 90 minutes before the round's first kickoff; always state UK and NL time. Confirmed transfers are final. TC/BB cancellable before the deadline, WC/FH not. First chip set expires at the GW19 deadline (verify the date in `bootstrap-static`).
- No betting content. Odds are information only.
- Keep the repo lean: a file not read in two reviews is proposed for `docs/archive/`.
