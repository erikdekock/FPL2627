# Research method — how we analyse a gameweek and plan the next (v1.0, 22 Dec 2026)

**Origin: the GW16 review and GW17 game plan of 22 Dec 2026** (`docs/outputs/gw17/research-2026-12-22.md`). Erik: "This is a very good research, very good game plan. This is the way to do it." This file is that way of working, so the next round does not depend on memory. The selection of players still runs through `strategy/selection-method.md`; this file is the research that comes before it.

## 1. What a research round is
- **When:** Erik asks for a deep look at a gameweek; a chip or a change of squad shape is on the table; a rival's chip week matters; or the review leaves a question the numbers can answer. The 10-minute week stays legitimate. A research round is for the weeks that need it.
- **Where it sits:** after the gameweek's last match and before the decide round. It can start on provisional scores if it says so; the formal review still waits for the FPL to confirm the round.
- **Output:** one document in plain English (a Claude Doc), a markdown copy in `docs/outputs/gwNN/research-YYYY-MM-DD.md`, a summary and pointer in `briefs/GWxx.md`, watchlist rows for every candidate, and a short Dutch reply with Choice A, Choice B and the link.
- **What it never does:** change a rule, a model parameter, the strategy or the team. It ends with Choice A and a named Choice B. Erik decides, and the final team is set in the decide round after the press conferences.

## 2. Plain language
Erik, 22 Dec 2026: "I don't know what seats are. Please talk normal people language. What does locked mean?" From that day every message and every document for Erik is written for a football fan, not for the repo.

- Short, full sentences. Numbers with their unit. One idea per sentence.
- Every document opens with a "Words used" table for the few terms it cannot avoid.
- His question first, in his words, then the short answer, then the numbers.

| Do not write | Write |
|---|---|
| LOCKED | the final team: what we agree on at least three hours before the deadline and Erik then sets in the app |
| seat, slot | place in the squad, or simply the player |
| xP | expected points |
| xG, xA, xGI | chances: expected goals, expected assists. Explain once, then use. |
| shield / sword | protect (keep what the leader owns) / attack (pick what he lacks) |
| the band, inside the band | level: less than 1 expected point apart |
| trigger | selling condition, or "if this happens, we do that" |
| roll | make no transfer and save the free transfer |
| hit | a paid transfer (4 points) |
| blank / haul | no goal or assist / a big score |
| differential / template | a player few rivals own / a player most rivals own |
| DefCon | points for defensive work |
| FT, TC, BB, WC, FH, C, VC, OR, EO | the words written out |
| planner, solver, sim | our planning tool, the model's best squad, our simulation |
| rule 21, rule 18 | what the rule says, with the number in brackets |
| amber, red warning | a warning we wrote down, and what it asks for |

The technical names stay inside the files that scripts and the scheduled task read (`data/decisions.csv`, the LOCKED block in a brief, `strategy/rules.md`). They do not appear in what Erik reads without their meaning next to them. The same holds in Dutch: "het definitieve team", "verwachte punten", "geen transfer deze week", "de nul houden".

## 3. What the document answers, in this order
1. **Bottom line.** The next deadline from the API in UK and NL time. Choice A and Choice B side by side: transfers, money left, free transfers left, captain, line-up, what the model expects, confidence. Why A. What can go wrong with A. What changes A into B. Timing.
2. **Words used.**
3. **Erik's questions, one by one.** Where he says "prove me wrong", say where the data agrees with him and where it does not.
4. **Last gameweek.** What happened, each decision against its named alternative, process and outcome apart, what went well and what did not, the league that week.
5. **Positions and prices.** Points per start by position and price group, and what-if squads for our money. This is where a change of squad shape is tested before anyone believes it.
6. **The players Erik names and our weakest three.** Last six scores, goals against chances, minutes, next three fixtures, verdict, and a selling condition for every "keep".
7. **The league.** Table and gaps, squad strength per manager, the players we share with the leader and the ones we do not, chips left and what they are worth, how many free transfers each has saved, when each manager usually moves, who owns the candidates.
8. **Fixtures.** The next three rounds with win, draw and loss and clean-sheet chances from our model; team form over six matches with chances for and against; home and away records.
9. **Press and FPL sites.** What they say, with links, and where they agree and disagree with the model.
10. **Transfer options.** Candidates on the perspectives of `selection-method.md`, the scores of the tools, the money left. Making no transfer is always one of the options.
11. **The plan.** The next three deadlines and the line to the end of the season, with conditions written down in advance.
12. **The season per gameweek next to the logged choices.** Once a month, or when Erik asks.
13. **Open points before the team is final**, what the model cannot see, and a data and method note.

## 4. Steps and tools
| Step | What | How |
|---|---|---|
| 1 | Fresh data | Dispatch `snapshot.yml` and `history.yml` (`gh api -X POST repos/erikdekock/FPL2627/actions/workflows/<file>/dispatches -f ref=main`), wait a minute, `git pull`. Read in the snapshot whether the last round is final (`finished`, `data_checked`). |
| 2 | The model | `python3 scripts/xp_model.py --horizon 10`. If the round is played but not confirmed: `XP_PROVISIONAL=1 python3 scripts/xp_model.py --horizon 10 --out /tmp/xp` and pass that file with `--xp`. Nothing provisional goes into `data/xp/`. |
| 3 | The research pack | `python3 scripts/season_audit.py extract`, then `python3 scripts/research.py all --names <candidates> --teams <clubs> --plan "Out>In" --force <names> --out docs/outputs/gwNN/research-pack.md` (add `--provisional` and `--xp` in a provisional round). Tables: positions, players, rivals, fixtures, form, structures, history. |
| 4 | Transfers | `one_transfer.py`, `two_transfer.py`, `multi_plan.py` (the cautious one: it charges for every move), `scenario_sim.py`. When they disagree by less than 1 point a week, the options are level: say so and name what breaks the tie. |
| 5 | Press | Web search with the season and the month in the query, then fetch the page and check its date. A minutes claim needs two sources or an official flag. |
| 5b | The whole picture | `data/press_notes.csv` first, then `python3 scripts/situation.py sheet`: home or away, form of both teams, rest, Europe and cups, new manager, missing regulars, press mood, per match and per player (since 28 Dec 2026, Erik's request). |
| 6 | Write | Create the document first with its section headings, then fill it section by section. |
| 7 | Check | The list in section 5. |
| 8 | Bank | Export the document as markdown with a neutral byline to `docs/outputs/gwNN/`, add the summary to the brief, update `data/watchlist.csv`, commit and push, reply in Dutch. |

## 5. Checks before sending
Each of these caught a real slip on 22 Dec 2026.
- Every number in the bottom line is recomputed from the tool output, not copied from an earlier draft.
- A superlative is checked against the whole season ("our best week" was the second best).
- "Level" when the gap is under 1 expected point. No two decimals in running text.
- Every link comes from a page fetched in this session. A link is never typed from memory.
- Counts of rivals leave out our own entry (the snapshot's `rivals` block includes it).
- A gameweek's transfers, chips and picks are public only after its deadline. Never write that a rival has, or has not, moved for the coming gameweek, and promise no check of it before the deadline (the document of 22 Dec did both; corrected 25 Dec). What can be said: chips left, free transfers saved, when he usually moves, what he did last week.
- Provisional numbers are labelled, and nothing provisional is committed under `data/`.
- Home and away: the model has no split per player. Say so when a pick depends on it.
- Yellow cards: a player one card from a ban carries a risk the model does not price.
- Cause and effect: a table of prices and points shows where the points were. Prices follow points.
- League form counts league matches. A press line may count cups and Europe: name which one is meant.
- Chip and wildcard values assume the manager picks the model's squad: call them an upper bound.
- No betting content. Chances come from our own model.

## 6. Findings to test again (Strategy Q3 review, after GW20)
These came out of the first round. They are observations, not rules. The strategy changes only in a Strategy review.
- This season defenders and keepers give the most points per £. The best defenders cost £5.2m to £5.9m; above £6.0m there are three regular starters in the league. A squad of defenders under £5.0m scores about 3 points a week less on the model.
- One expensive forward (Haaland) and two forwards of about £6m who start. A second expensive forward costs about 4 points over eight gameweeks.
- Midfielders of £6.0m to £7.4m score as much per start as those of £7.5m to £9.4m.
- On the model our squad was the strongest in the league on 22 Dec (about 2 points a week ahead of the leader). A rival's wildcard closes that gap, because the model's best squad for his money is ours.
- A week with no clean-sheet chance above one in three favours a third forward or a fourth midfielder over a fourth defender.
