# Dashboard changelog
| Date | Board | Change | Why | Type |
|---|---|---|---|---|
| 2026-11-27 | Decide Board | first version: Transfer, Selection, Captain, Chip, Rivals, LOCKED | GW11 design research | new |
| 2026-12-01 | Brief (pre-registration block) | captain shown by rule 21 and by shadow rule 21b with the band; warnings for edge inside the band, club stack, Europe within 3 days, defender captain | GW12 captain; research of 1 Dec | display-only |
| planned (before GW16) | Decide Board, Captain tab | xP with a range, P(>=10), P(<=2), warnings as traffic lights; no two-decimal point estimates without a band | same | needs `sim_points.py` |
| planned | Decide Board, Transfer tab | default horizon fixed at 5 with a robustness check on 3 and 8; drop "points" and "last GW" as lead columns; club exposure after the move | free slider invites answer-shopping | display |
| planned (January) | Weekly Board | merged into the decide board as a Week and a Learn tab | two sources of truth | structure |
| 2026-12-01 | Decide Board v2 | template is gameweek-independent (`docs/dashboard/decide/`); Captain tab rebuilt: band ("level"), likely range, haul and blank chance (recalibrated), rule 21 and shadow 21b side by side, flags as chips (minutes red; Europe, club stack, defender amber); Transfer tab: "Wins 3/5/8" robustness and start % replace points and last-GW columns, chips for a third player from one club and Europe; Chip tab: haul chance per window; footer names model version and evidence files | research of 1 Dec; calibration and backtests in docs/audits/ | display-only |
| 2026-12-01 | Decide Board v2 | haul chance is NOT used to rank captains | top simulated probabilities do not hold up; all top candidates come out near 11% | evidence |
