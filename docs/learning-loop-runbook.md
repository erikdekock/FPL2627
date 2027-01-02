# Runbook for the scheduled task "FPL learning loop"

The task runs twice a day (06:47 and 12:47 Dutch time) and does whichever step is due. It never changes the team: transfers,
captain, XI and chips are Erik's. Messages to Erik are in Dutch, short and in plain language (see Rules); every file is in
English. Work silently and ask no questions.
If no step is due, end without a message.
An evening run at 18:47 Dutch time is prepared but not switched on: it waits for Erik's yes (docs/11-process-review-q2.md,
22 Dec 2026). The FPL closes a round in the afternoon of the day after its last match, so an evening run would find the round
closed and evaluate it the same day; without it the run of the next morning does. Nothing below depends on the number of runs.

## Setup
1. State of the game: `python3 scripts/learn.py due`. It reads the newest file in data/snapshots/ (bootstrap events:
   deadline_time, finished, data_checked; the fixtures of the round), the briefs and the clock, and prints which steps are
   due and whether a fresh snapshot is needed. It writes nothing and needs no extra package.
   - "Fresh snapshot needed: YES": dispatch one
     (`gh api -X POST repos/erikdekock/FPL2627/actions/workflows/snapshot.yml/dispatches -f ref=main`), wait a few minutes,
     git pull and run it again. It asks for one when the newest is older than 12 hours, when it was taken before a deadline
     that has passed since, when a round has been played but still shows as open after 16:30 UTC on the day after its last
     match, and when step C or D is due on a snapshot older than 3 hours (they read flags and prices).
   - Do not count on the daily snapshot for any of this. It is scheduled for 10:00 UTC, but GitHub starts it hours late:
     between 15:25 and 20:13 UTC on 16-23 Dec, and on 9-15 Dec not until the following night or morning. Read the stamp,
     not the schedule.
   - One dispatch per run. If no new snapshot arrives (the FPL API fails for 30 to 40 minutes after a deadline), steps A and
     B wait for the next run; steps C and D run on the snapshot at hand and say in the brief how old it is.
   - "Due now: nothing": end here, without a message.
   - The conditions written under each step decide. If the output and a condition disagree, follow the condition and say so
     in the commit message.
2. When a step is due, read CLAUDE.md, strategy/learning-loop.md, strategy/rules.md and the newest briefs/GWxx.md first.
3. The FPL API can also be read by web fetch (https://fantasy.premierleague.com/api/bootstrap-static/); the shell cannot
   reach it.
4. `pip install "pulp<4" highspy numpy --break-system-packages` when a script needs it.

## Step A — evaluation
Condition: the most recent gameweek is finished and data_checked, and docs/outputs/gwNN/eval.md does not exist for it.
The FPL sets those two flags in the afternoon of the day after the round's last match (GW5-16: still open in every snapshot
up to 14:53 UTC, closed in every one from 16:22 UTC), so this step falls to the first run after that: an evening run on that
day when there is one, otherwise the run of the next morning.
- `python3 scripts/season_audit.py extract ; python3 scripts/learn.py eval ; python3 scripts/backtest_xp.py`
- For each open decision row of that gameweek in data/decisions.csv write a proposed outcome (points of A against the named B)
  into outcome, pts_a, pts_b and delta. Leave process_grade empty for the review chat.
- For the two biggest misses of our own 15, look up the match facts (xG for and against, minutes, penalties, red cards) in a
  match report and add them to the eval file under "## Match facts", with the source. No explanation without those numbers.
- Board audit, added to the eval file under "## Board audit": (1) which numbers shown before the deadline (brief
  pre-registration block, decide board) were used in the written rationale and which were not; (2) which warnings were shown,
  whether they were answered and whether they pointed the right way: append to data/signals_log.csv; (3) any number that was
  wrong or inconsistent between the brief, the board and data/forecasts; (4) at most one proposal, with its evidence count,
  appended to strategy/lessons.md as a proposal.
- Research pack for the next gameweek (read-only tables for the review and for a research round, `strategy/research-method.md`):
  `python3 scripts/research.py all --out docs/outputs/gw<next>/research-pack.md`. If its last table ("Our season per
  gameweek") shows a finished gameweek without a log entry, say in the message that this review is still owed.
- Never change strategy/rules.md, a model parameter or the strategy files in this task.
- If the gameweek number is divisible by 4, also run the audit: `python3 scripts/learn.py calibration`;
  `python3 scripts/learn.py captain-backtest`; the challengers
  (`for c in XP_HOME=1.05 XP_XGW=1.0 XP_PSTART_CAP=0.90; do env $c BT_NOWRITE=1 python3 scripts/backtest_xp.py | grep model; done`);
  then write docs/audits/YYYY-MM.md in the shape of docs/audits/2026-12.md: running totals from data/eval/scoreboard.csv
  (captain against the best starter and against the leader, rule 21 against 21b, XI points left, model MAE against ep_next),
  Erik's deviations won and lost, and each open proposal against the thresholds with "meets" or "not yet (n = ...)".
- Commit "GWnn eval (auto)" and push.
- Message, five lines: points against the average and against Jason; best and worst decision with the alternative; one signal
  that worked and one that failed; the model's captain against the second method's captain (rule 21 against shadow rule 21b),
  this week and so far, in words; "open de chat 'GWnn review'".

## Step B — verification
Condition: the deadline of the current gameweek has passed and its brief has no "## Verification (auto" section.
- From the newest snapshot taken after the deadline (dispatch one if needed): picks, captain, vice, bench order, chip,
  transfers and the bank. Compare line by line with the LOCKED block in the brief. Write "## Verification (auto, <UTC time>)"
  with a table and the verdict "app = LOCKED" or the differences. A difference is a lesson, never fixed. No LOCKED block:
  say so, and compare with the draft or the chosen XI in the brief instead.
- What the rivals did: this is the first moment it can be read. The FPL publishes a gameweek's transfers, chips and picks only
  once its deadline has passed. Dispatch the history workflow
  (`gh api -X POST repos/erikdekock/FPL2627/actions/workflows/history.yml/dispatches -f ref=main`; only once the snapshot run
  has pushed: started in the same second, the later of the two pushes is refused and that run fails, as on 29 Dec 2026),
  git pull, run
  `python3 scripts/research.py rivals` (after a deadline its last column holds the transfers made for the gameweek that has
  just locked) and read the snapshot's `rivals` block (captain, chip, eleven). Write "### What the rivals did (auto)" under
  the verification: for the leader and every manager within 30 points of us the transfers made, a chip played, the
  captain, and the players in his eleven that we do not have. One sentence on what it
  means for protecting against or attacking the leader (rule 18).
- What to expect and what to watch: `python3 scripts/league_sim.py --out docs/outputs/gwNN/league-after-deadline.md`
  (every team in the league as saved, played out on the model's draws for this gameweek; it finds the last snapshot from
  before the deadline by itself and refuses a snapshot taken before the deadline). Write "### What to expect and what to
  watch (auto)" under the rivals: for us, the leader and every manager within 30 points the expected score, the range, "we
  minus him" and how often we score more; our place after the round; the match-by-match table against the leader. Copy the
  script's lines on what the model cannot see, and for every player it names there (somebody back from an injury) read the
  news on a page fetched in this run and say what it does to the comparison. Write the edge as small or large, never as
  points in the bank: over GW7-16 the model had us ahead of the leader in 8 rounds of 10 and we scored more in 4.
- Commit and push. Message after every deadline (since 26 Dec 2026, when Erik asked for exactly this within the hour): at
  most eight short lines in plain Dutch. Our team is in as agreed, or what differs. What the leader and each manager
  within 30 points did: transfers, chip, captain; "nothing, the same team as last week" when that is what the picks show.
  What the model expects for us and for them, with the one thing it cannot see. The two or three matches that move the gap
  most, with kick-off in Dutch time and what to look for in each. The time of the team sheet of our captain's match.
  Team sheets are published 75 minutes before kick-off: for a match that starts within that time, read the line-up on a
  page fetched in this run (check its date and time; club sites often return a page from an earlier season) and say
  whether our players start. A sheet that is only minutes old is often not findable yet: say that it was not read.
  When this run comes after the first matches of the round, say so and leave out the matches already played.

## Step C — decide prep
Condition: the next deadline is between 60 and 3 hours away (the final team is due three hours before it, so a later prep
comes too late), and briefs/GWnn.md has no "### Pre-registration (auto)" block, or its newest block rests on a snapshot that is
(a) older than 23 hours (a day, less the minutes a run takes); or (b) taken before the FPL closed the previous round, while the
newest snapshot shows that round closed (the block was built on provisional numbers: redo it on the final ones); or (c) older
than 11 hours when the deadline is within 9 hours (the last prep, on deadline day).
- `python3 scripts/xp_model.py --horizon 10 ; python3 scripts/one_transfer.py --xp <new file> --show 15 ; python3 scripts/learn.py prereg`
- If the brief records transfers Erik has already made for this gameweek (a "## Decide" section, a draft or a LOCKED block),
  the snapshot does not show them: its picks stay last gameweek's squad until the deadline. Run
  `python3 scripts/learn.py prereg --plan "Out>In" ["Out>In" ...]` instead of the plain prereg, skip the transfer table and
  say in the brief that the transfers are made. A plain run would rebuild the line-up on the old fifteen.
- Team news for our 15 from two independent sources (Fantasy Football Scout team news, Fantasy Football Pundit or RotoWire
  predicted line-ups) plus the API flags. A minutes claim needs two sources or an official flag.
- Add every European fixture of a club in our 15 in the last or next 4 days to data/europe_calendar.csv
  (club short name, competition, date, opponent, venue, source) and rerun prereg.
- Whole-picture check: add this week's press lines to data/press_notes.csv (gw, club, player or empty, tone + or -, note, link,
  date read) and any manager change to data/managers.csv, then
  `python3 scripts/situation.py sheet --names "<candidates>" --out docs/outputs/gwNN/whole-picture.md`. Copy the players whose
  order changes against the model into the brief. It is advice for level players; it never moves the captain.
- Rivals and research pack: dispatch the history workflow
  (`gh api -X POST repos/erikdekock/FPL2627/actions/workflows/history.yml/dispatches -f ref=main`), wait a few minutes, git pull,
  then `python3 scripts/research.py all --xp <new file> --out docs/outputs/gwNN/research-pack.md` (read-only). From its league
  table write "### Rivals this week (auto)" into the brief: for the leader and every manager within 30 points of us the
  chips left with what each is worth on the model, the free transfers saved, when he usually moves, and what he did last
  gameweek. Their transfers and chips for the coming gameweek are not public before its deadline (measured 25 Dec 2026:
  of 47 league transfers made more than three hours before a deadline, none was visible before it): never write that a
  rival has made no transfer yet. Step B reads their moves. One sentence on what it means for protecting against or
  attacking the leader (rule 18).
- If the brief has a "## Research" section: check each of its open points and selling conditions against the new data and
  write one line per item under "### Research follow-up (auto)". Never rewrite its Choice A or Choice B: say what moved.
- Board data: `python3 scripts/decide_board_data.py --xp <new file>` and copy the result to docs/dashboard/decide/data.json
  (docs/dashboard/REFRESH-decide.md). Republish the artifact only if artifact tools are available; otherwise the decide chat does.
- Create or update briefs/GWnn.md: line 1 the deadline from the API in UK and NL time and the LOCKED-by time (deadline minus
  3 hours); "## 0. Carried in" from the last review; the prereg block; the top five rows of one_transfer.py with roll as row
  zero; a minutes table for the 15; open warnings, red first (a starter below likely, a captain candidate with a minutes
  doubt) then amber (captain edge inside the band, three or more starters from one club, Europe within 3 days, single-source
  claims). Show rule 21 and shadow rule 21b side by side; do not recommend against rule 21.
  Where two options are level (closer than one expected point), write "level" and name what breaks the tie; do not present
  one of them as the better option. Add one line with the tally of Erik's deviations from the latest audit in docs/audits/.
- Commit "GWnn decide prep (auto)" and push.
- Message, six lines: the deadline in NL time and the time by which the final team must stand (three hours earlier); who is
  not fit to start; the best transfer against making no transfer; the captain the model picks and who is level with him; which
  chips the leader and the closest rivals still hold (what they do this week shows only after the deadline); "open de chat
  'GWnn'".

## Step D — pre-LOCKED check
Condition: the next deadline is between 9 hours and 1 hour away, whether or not a team has been chosen. Inside the
last hour a finding comes too late to act on: skip the step and write nothing.
- **No LOCKED block and no chosen XI: nobody has decided this round. This is the most urgent case; never end without a message**
  (GW19, 1 Jan 2027: the run ended in silence and last week's team played). Do the check below on the model XI of the newest
  pre-registration, then send Erik a team he can enter in two minutes: the deadline in NL time first; the eleven by line,
  captain, vice-captain and bench in order; the advised transfer or "geen transfer"; what stands in the app if he does
  nothing (last gameweek's team) and which doubtful players are in it. Call it a proposal: the choice is his. Write it in the
  brief as "## Proposed team (auto, <UTC time>)", without a line that starts with `LOCKED GW`.
- Recheck flags, press conferences and predicted line-ups for all 15, not only for the captain and the new players: one
  predicted line-up per club in the squad, named with its link and its date, and a second one for the captain and for every
  player bought this week. Write "## Pre-LOCKED check (auto, <UTC time>)" with finding, source and verdict per item, and
  under it a table of the 15 (player, club, starts this season, in the predicted line-up or not, source), so that "is
  everyone playing?" is answered before Erik asks (26 Dec 2026: he asked 40 minutes before the deadline and the line-ups
  of five of our clubs had not been read that day). If a starter drops below likely or the captain has a minutes doubt,
  say exactly which change the rules ask for. Commit and push.
- If the final team or the chosen XI holds a transfer that the snapshot's picks do not show yet, run
  `python3 scripts/learn.py prereg --plan "Out>In" ["Out>In" ...]` (Name:CLUB when a name is not unique) and put its block
  under the check, so the model line-up, the level band, the shadow pick and the club count describe the squad that plays.
  Paste the block whole, with its first line ("### Pre-registration (auto) ..."): `learn.py due` reads that line to see how
  fresh the pre-registration is.
- Message: "alles groen" or the change, the reason and the source; one line on how many of the 15 stand in a predicted
  line-up of their club and who does not; and that the team sheets come only after the deadline, so nobody is certain.

## Rules
- One gameweek is one observation: write proposals, never rule changes.
- Plain language in every message to Erik (`strategy/research-method.md` §2, his request of 22 Dec 2026): "het definitieve
  team" (not LOCKED), "verwachte punten" (not xP), "geen transfer" (not roll), "gelijk" (not inside the band), "beschermen"
  and "aanvallen" (not shield and sword), "betaalde transfer" (not hit), a rule by what it says. Chat names stay as they
  are. Headings, column names and the LOCKED block in the files do not change: scripts read them.
- `scripts/research.py` only reads. A gameweek that is played but not yet confirmed by the FPL is called provisional in
  every table and message, and nothing provisional is written under data/.
- A link comes only from a page fetched in this run. Counts of rivals leave out our own entry.
- Never state a price, flag, score or squad from memory.
- The time in a heading comes from `date -u` at the moment of writing, never from an estimate (24 and 26 Dec 2026: a heading
  was dated after its own commit).
- If a push is refused, put the text you would have committed in the message to Erik.
- No betting content; odds are information only.
