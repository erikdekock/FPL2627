# Calibration of the model's probabilities (auto) · GW2-16 · 2596 player-gameweeks with xP >= 2

Each gameweek is forecast from the last snapshot before its deadline. Gap positive = it happened more often than we said.

### P(10+ points)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-3% | 1138 | 1.2% | 3.3% | +2.1% |
| 3%-6% | 621 | 4.4% | 5.8% | +1.4% |
| 6%-9% | 369 | 7.4% | 7.9% | +0.5% |
| 9%-12% | 223 | 10.3% | 9.9% | -0.4% |
| 12%-15% | 109 | 13.5% | 14.7% | +1.2% |
| 15%-20% | 79 | 16.9% | 12.7% | -4.3% |
| 20%-100% | 57 | 25.4% | 8.8% | -16.7% |

Brier 0.0563 on 2596 forecasts (base rate 6.0%).

### P(2 points or fewer)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-20% | 80 | 12.5% | 46.2% | +33.7% |
| 20%-30% | 91 | 25.4% | 47.3% | +21.9% |
| 30%-40% | 191 | 35.6% | 39.8% | +4.2% |
| 40%-50% | 339 | 45.2% | 52.8% | +7.6% |
| 50%-60% | 539 | 55.3% | 52.1% | -3.1% |
| 60%-80% | 1283 | 69.1% | 62.0% | -7.1% |
| 80%-100% | 73 | 82.8% | 72.6% | -10.2% |

Brier 0.2484 on 2596 forecasts (base rate 56.4%).

### P(start)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 30%-50% | 31 | 40.7% | 45.2% | +4.5% |
| 50%-70% | 300 | 60.8% | 70.7% | +9.9% |
| 70%-85% | 411 | 76.9% | 74.0% | -3.0% |
| 85%-95% | 335 | 89.2% | 87.2% | -2.0% |
| 95%-100% | 1518 | 100.0% | 92.4% | -7.6% |

Brier 0.1180 on 2596 forecasts (base rate 85.7%).

### P(clean sheet), defenders and keepers who played 60+
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-15% | 83 | 12.6% | 31.3% | +18.8% |
| 15%-25% | 452 | 20.4% | 26.3% | +5.9% |
| 25%-35% | 409 | 29.7% | 30.3% | +0.6% |
| 35%-45% | 112 | 38.6% | 31.2% | -7.4% |

Brier 0.2058 on 1069 forecasts (base rate 29.2%).

### Captain test on the model's ten highest-xP likely starters each gameweek (league-wide, not our squad)
| Rule | Captain points (sum) | Per gameweek |
|---|---|---|
| Highest xP | 85 | 5.67 |
| Highest P(10+) | 67 | 4.47 |
| Highest-xP attacker | 88 | 5.87 |
| Best of the ten (hindsight) | 177 | 11.80 |

n = 15 gameweeks: an indication, not proof.
