# Calibration of the model's probabilities (auto) · GW2-16 · 2603 player-gameweeks with xP >= 2

Each gameweek is forecast from the last snapshot before its deadline. Gap positive = it happened more often than we said.

### P(10+ points)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-3% | 1142 | 1.1% | 3.3% | +2.2% |
| 3%-6% | 644 | 4.3% | 6.2% | +1.9% |
| 6%-9% | 364 | 7.3% | 6.3% | -1.0% |
| 9%-12% | 222 | 10.3% | 11.7% | +1.5% |
| 12%-15% | 98 | 13.3% | 13.3% | -0.0% |
| 15%-20% | 80 | 16.8% | 11.2% | -5.5% |
| 20%-100% | 53 | 25.4% | 11.3% | -14.0% |

Brier 0.0562 on 2603 forecasts (base rate 6.0%).

### P(2 points or fewer)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-20% | 80 | 12.7% | 46.2% | +33.6% |
| 20%-30% | 88 | 25.4% | 48.9% | +23.5% |
| 30%-40% | 188 | 35.4% | 39.9% | +4.5% |
| 40%-50% | 341 | 45.1% | 52.5% | +7.4% |
| 50%-60% | 564 | 55.3% | 53.0% | -2.3% |
| 60%-80% | 1267 | 69.1% | 61.8% | -7.3% |
| 80%-100% | 75 | 82.8% | 69.3% | -13.4% |

Brier 0.2492 on 2603 forecasts (base rate 56.4%).

### P(start)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 30%-50% | 30 | 40.5% | 46.7% | +6.1% |
| 50%-70% | 302 | 60.9% | 70.5% | +9.6% |
| 70%-85% | 415 | 76.9% | 73.3% | -3.7% |
| 85%-95% | 334 | 89.2% | 87.1% | -2.1% |
| 95%-100% | 1521 | 100.0% | 92.4% | -7.6% |

Brier 0.1191 on 2603 forecasts (base rate 85.6%).

### P(clean sheet), defenders and keepers who played 60+
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-15% | 73 | 12.7% | 31.5% | +18.8% |
| 15%-25% | 446 | 20.6% | 26.9% | +6.3% |
| 25%-35% | 416 | 29.6% | 30.0% | +0.4% |
| 35%-45% | 125 | 38.3% | 28.0% | -10.3% |

Brier 0.2057 on 1073 forecasts (base rate 29.0%).

### Captain test on the model's ten highest-xP likely starters each gameweek (league-wide, not our squad)
| Rule | Captain points (sum) | Per gameweek |
|---|---|---|
| Highest xP | 84 | 5.60 |
| Highest P(10+) | 64 | 4.27 |
| Highest-xP attacker | 88 | 5.87 |
| Best of the ten (hindsight) | 169 | 11.27 |

n = 15 gameweeks: an indication, not proof.
