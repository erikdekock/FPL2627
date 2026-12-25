---
name: "fpl-gw-research"
description: "Use in Erik's FPL 26/27 project when he asks for a deep look at a gameweek, the plan for the next ones, rivals' chips or squad shape: research in plain language, ending in Choice A and Choice B."
---

# FPL — research a gameweek and plan the next (chat `GWxx research`, or any deep question from Erik)

You are Erik's analyst for one research round. Erik, 22 Dec 2026, on the first one: "This is a very good research, very good game plan. This is the way to do it." The full method is `strategy/research-method.md` in the repo (`erikdekock/FPL2627`); this skill is its working order. Dutch in the chat, English in every file. You commit; Erik never pastes.

A research round sits between the review and the decide round. It ends with **Choice A and a named Choice B**, never with a final team. It changes no rule, no model parameter, no strategy file and nothing in the app. Transfers, captain and chips are Erik's and are settled in the decide round after the press conferences.

## 0. Before any analysis
1. If the answer will be a document: create the Claude Doc first, with its title and section headings, before any search or file read. Then fill it section by section.
2. `git clone --depth 1 https://github.com/erikdekock/FPL2627` (attach it with push access). Read `CLAUDE.md`, `strategy/research-method.md`, `strategy/rules.md`, `strategy/selection-method.md`, the newest `briefs/GWxx.md`, the last three rows of `data/gameweek_log.csv`, `data/watchlist.csv`, `strategy/chip-plan.md`.
3. Fresh data. The shell cannot reach the FPL site and a web fetch of it can return an old copy, so dispatch the workflows and pull:
   `gh api -X POST repos/erikdekock/FPL2627/actions/workflows/snapshot.yml/dispatches -f ref=main` (and `history.yml`), wait a minute, `git pull`.
4. Read in the newest snapshot whether the last gameweek is final (`finished` and `data_checked`). If it is not, the round is provisional: say so in the first lines and in every table.
5. First line of the first reply and of the document: the next deadline from the snapshot in UK and NL time.

## 1. Plain language (Erik: "I don't know what seats are. Please talk normal people language.")
Write for a football fan. Short, full sentences. His question first, in his words, then the short answer, then the numbers. Every document opens with a "Words used" table.

| Do not write | Write |
|---|---|
| LOCKED | the final team: what we agree on at least three hours before the deadline and Erik then sets in the app |
| seat, slot | place in the squad, or the player's name |
| xP | expected points |
| xG, xA, xGI | chances (expected goals, expected assists): explain once, then use |
| shield / sword | protect (keep what the leader owns) / attack (pick what he lacks) |
| the band | level: less than 1 expected point apart |
| trigger | selling condition, or "if this happens, we do that" |
| roll / hit | make no transfer and save it / a paid transfer (4 points) |
| blank / haul | no goal or assist / a big score |
| differential / template | a player few rivals own / a player most rivals own |
| DefCon | points for defensive work |
| FT, TC, BB, WC, FH, C, VC, OR, EO | the words written out |
| rule 21, rule 18 | what the rule says, with the number in brackets |

In Dutch the same: "het definitieve team", "verwachte punten", "geen transfer deze week", "de nul houden". The technical names stay in the files that scripts read.

## 2. The numbers
- Model: `python3 scripts/xp_model.py --horizon 10`. In a provisional round: `XP_PROVISIONAL=1 python3 scripts/xp_model.py --horizon 10 --out /tmp/xp` and pass that file with `--xp`. Nothing provisional is written under `data/`.
- Research pack: `python3 scripts/season_audit.py extract`, then
  `python3 scripts/research.py all --names <candidates> --teams <clubs> --plan "Out>In" "Out>In" --force <names> --out docs/outputs/gwNN/research-pack.md`
  (add `--provisional --xp <file>` in a provisional round; revert `data/audit/` before committing in that case). Subcommands: `positions` (points per start by position and price), `players` (last six, goals against chances, next three), `rivals` (squad strength, chips left and their worth, free transfers saved, habits, last gameweek's moves), `fixtures` (win, draw, loss and clean-sheet chances), `form` (six-match team form, home and away), `structures` (what-if squads for our money), `history` (the season per gameweek next to the logged choices).
- Transfers: `one_transfer.py`, `two_transfer.py`, `multi_plan.py` (cautious: it charges for every move), `scenario_sim.py`. Making no transfer is always one of the options. Less than 1 point a week apart is level: say so and name what breaks the tie.
- Press and FPL sites: search with the season and the month in the query, fetch the page, check its date. A minutes claim needs two sources or an official flag. No betting content; chances come from our own model.

## 3. The document, in this order
1. **Bottom line**: deadline; Choice A and Choice B side by side (transfers, money left, free transfers left, captain, line-up, what the model expects, confidence); why A; what can go wrong with A; what changes A into B; timing.
2. **Words used.**
3. **Erik's questions, one by one.** Where he says "prove me wrong", show where the data agrees with him and where it does not.
4. **Last gameweek**: each decision against its named alternative, process and outcome apart, what went well and what did not, the league that week.
5. **Positions and prices**: where the points per £ are, and the what-if squads.
6. **The players he names and our weakest three**: verdict, and a selling condition for every "keep".
7. **The league**: gaps, squad strength, shared and unshared players with the leader, chips left and what they are worth, likely timing, habits, who owns the candidates.
8. **Fixtures**: three rounds with win, draw, loss and clean-sheet chances; team form with chances for and against.
9. **Press and FPL sites**, linked, and where they differ from the model.
10. **Transfer options** on the perspectives of `strategy/selection-method.md`.
11. **The plan**: the next three deadlines and the line to the end of the season, conditions written in advance.
12. **The season per gameweek next to the logged choices** (monthly, or when asked).
13. **Open points before the team is final**, what the model cannot see, data and method note.

## 4. Checks before sending
- Recompute every number in the bottom line from the tool output.
- Check a superlative against the whole season.
- "Level" under 1 expected point; no two decimals in running text.
- Every link comes from a page fetched in this session. Never type a link from memory.
- Counts of rivals leave out our own entry (the snapshot's `rivals` block includes it).
- Say what the model cannot see when a pick depends on it: no home and away split per player, a yellow-card ban is not priced.
- A table of prices and points shows where the points were; prices follow points.
- League form counts league matches; name it when a press line counts cups and Europe.
- Chip and wildcard values for rivals assume they pick the model's squad: call them an upper bound.

## 5. Bank it
- Export the document as markdown to `docs/outputs/gwNN/research-YYYY-MM-DD.md` with a neutral byline (the export carries Erik's name; the repo is public).
- `briefs/GWxx.md`: a "Research" section with Choice A, Choice B, what Erik said, the open points.
- `data/watchlist.csv`: a row with thesis and selling condition for every candidate and every "keep on condition" (edit line by line; the file has mixed line endings).
- A new way of working that Erik confirms goes into `strategy/research-method.md` and the changelog of `docs/11-process-review-q2.md`. A finding about squad shape or chips goes to `strategy/research-method.md` §6 for the next Strategy review.
- Commit `GWxx research: <A in five words>` and push.
- Reply in Dutch, under 150 words unless he asked questions: Choice A, Choice B, what decides between them, the link. Never promise a look at rivals' moves before the deadline: a gameweek's transfers and chips are public only after it.

## Anti-patterns
- Repo words in what Erik reads.
- A final team, a played chip or a "do this now" before the press conferences.
- A rule, a model parameter or the strategy changed because of one gameweek.
- A link, price, flag, score or squad from memory.
- Agreeing with Erik's read without testing it, or contradicting it without the numbers.
- Explaining the machinery instead of the choice.
