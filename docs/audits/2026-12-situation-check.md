# Whole-picture check: which factors help the forecast? (28 Dec 2026)

Erik, 28 Dec: "It's not only about comparing players. It's about everything necessary to get the best result out of it." He asked for a checklist of every predictor and research on improving the forecasts. Tool: `scripts/situation.py` (`sheet`, `backtest`). **GW17 was provisional when this was run.**

## Method
Walk-forward: every gameweek is forecast from the last snapshot before its deadline (model xp-1.1), GW6-17, 120 matches; 1,561 player-weeks (nailed or likely, 2.5 expected points or more). For players: the effect of one standard deviation of a factor on points, after the expected points are accounted for, estimated per week and averaged over the weeks (t = mean over standard error, 12 weeks). About 30 factors were tried, so one or two with t above 2 would appear by luck alone.

## Results
| Factor | Points per standard deviation | t | Weeks positive | Verdict |
| --- | --- | --- | --- | --- |
| Net transfers in by all managers this week | +0.29 | 2.6 | 10 of 12 | helps; watch item |
| Minutes in the last match | +0.23 | 2.4 | 10 of 12 | helps; watch item |
| **Opponent's chance form, last five** | **+0.31** | **2.2** | **10 of 12** | **used as a second number** |
| FPL's own forecast | +0.16 | 1.9 | 8 of 12 | weak |
| Player's points form (FPL) | +0.16 | 1.8 | 8 of 12 | weak |
| Opponent's missing regulars | +0.21 | 1.7 | 9 of 12 | weak, shown |
| First on penalties | +0.17 | 1.4 | 7 of 12 | mostly counted already |
| Own team's chance form | +0.22 | 1.1 | 7 of 12 | not proven for players |
| Team's win chance | +0.13 | 0.8 | 9 of 12 | mostly counted already; tie-break only |
| New manager, own team / opponent | -0.07 / +0.16 | -0.6 / 0.9 | 2 of 7 / 4 of 7 | not proven, few cases |
| Europe within four days | +0.13 | 0.5 | 2 of 6 | nothing |
| Home | +0.07 | 0.5 | 7 of 12 | already counted |
| Matches in 14 days, short rest | +0.12, +0.04 | 0.4, 0.3 | - | nothing |
| Team's league points, last five | +0.04 | 0.3 | 4 of 12 | nothing |
| More rest than the opponent | -0.30 | -1.1 | 3 of 10 | nothing |

**Matches.** Adding the chances a defence allowed in its last five matches improved the forecasts in 10 of 12 weeks:

| Weight | Outcome (log loss) | Scores (log loss) | Clean sheets (Brier) |
| --- | --- | --- | --- |
| 0 (model) | 1.036 | 2.940 | 0.194 |
| 0.5 | 1.012 | 2.907 | 0.191 |
| 1.0 | 0.997 | 2.892 | 0.190 |

Attacking chance form added nothing. **Line-ups** (best eleven from the squads as owned, no captain): weight 0.5 gives +1.1 a week on our squad (5 weeks better, 2 worse) and +0.7 over all ten league squads (9 better, 2 worse); weight 1.0 gives +0.4 over all ten. **Captain: worse** (7.25 a week on the model, 5.75 with form, our squad), so form never moves the armband.

## A correction to the match check of this morning
The win chance as a tie-break looked stronger there (+0.65 a pair) than over all players here (+0.13, t 0.8). It stays a tie-break among level players and is not more than that.

## What others found
- Recent form on top of long-run strength gives a modest gain that depends on the league: [arXiv 2612.16804](https://arxiv.org/pdf/2612.16804).
- An open FPL model that rivals a paid service uses player, team and opponent form over 1, 3, 5, 10 and 38 matches; the paid one stays ahead on minutes: [OpenFPL](https://arxiv.org/html/2508.09992v1).
- Congested weeks: over 61,000 matches in seven leagues European clubs did about as well with two days of recovery ([Kitman Labs](https://go.kitmanlabs.com/rs/633-QEV-085/images/Study_Mid_Week-European_Matches.pdf)); a review found no clear drop in distance covered ([PMC7846542](https://pmc.ncbi.nlm.nih.gov/articles/PMC7846542)). Congestion shows in who plays, not in how a team does.
- Changing the manager: results improve afterwards, but not because of the change ([De Economist](https://link.springer.com/article/10.1007/s10645-016-9277-0)).

## Not testable yet
Mood and pressure in press conferences, motivation, travel, weather, referee. There is no history to test on. From GW18 they go into `data/press_notes.csv` (tone + or -) with a source, so that the audit can test them later.

## Decision
`sheet` runs in every decide prep and shows two numbers per player (model, and with form at weight 0.5) plus every factor for and against. The model itself is unchanged: the MAE gain (2.588 to 2.573) is under the threshold of 0.05. "Form of the defences" goes to the audit after GW20 as a challenger, judged on weeks it was not built on.
