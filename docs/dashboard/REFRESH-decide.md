# Refreshing the Decide Board
Artifact: https://claude.ai/artifact/M3GrWxfUmrcASaDDy27ZT5 (slug a24807ec-5aca-4939-954e-e4627721ef68). Template: `docs/dashboard/decide/index.html` (gameweek-independent). Data: `docs/dashboard/decide/data.json`.
1. `python3 scripts/xp_model.py --horizon 10` then `python3 scripts/decide_board_data.py --xp data/xp/xp_gwNN-MM.csv` (add `--done OUT:IN:COST` when a transfer is made in the app but not yet in the API).
2. Optional notes per player: `data/dashboard/notes_gwNN.json` (`{"web_name": "note"}`); they show in the Selection and Captain tabs.
3. `cp data/dashboard/decide_gwNN.json docs/dashboard/decide/data.json`, then republish `index.html` and `data.json` to the same artifact (publish from files, patch mode, base_version from get_artifact).
4. The page (v3, 14 Dec 2026) reads `teams` and the computed `meta.ft` from data.json; both come from `decide_board_data.py`. If Erik's FT count in the app differs, fix `FT_ANCHOR` in that script, not the page.
5. Season tab: `python3 scripts/season_board_data.py --xp data/xp/xp_gwNN-MM.csv` writes `docs/dashboard/decide/season.json`; the plan text comes from `data/dashboard/season_plan.json` (planning chat owns it). Publish `season.json` with the other two files.
6. Any change to what the board shows gets a line in `docs/dashboard/CHANGELOG.md`.
