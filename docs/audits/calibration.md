# Calibration of the model's probabilities (auto) · GW2-12 · 1942 player-gameweeks with xP >= 2

Each gameweek is forecast from the last snapshot before its deadline. Gap positive = it happened more often than we said.

### P(10+ points)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-3% | 890 | 1.1% | 3.6% | +2.5% |
| 3%-6% | 454 | 4.3% | 6.8% | +2.5% |
| 6%-9% | 260 | 7.4% | 6.2% | -1.2% |
| 9%-12% | 155 | 10.3% | 11.0% | +0.6% |
| 12%-15% | 77 | 13.3% | 14.3% | +1.0% |
| 15%-20% | 59 | 16.8% | 6.8% | -10.0% |
| 20%-100% | 47 | 25.9% | 10.6% | -15.3% |

Brier 0.0571 on 1942 forecasts (base rate 6.0%).

### P(2 points or fewer)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-20% | 78 | 12.5% | 46.2% | +33.6% |
| 20%-30% | 73 | 25.5% | 52.1% | +26.6% |
| 30%-40% | 147 | 35.2% | 38.1% | +2.9% |
| 40%-50% | 256 | 45.1% | 50.4% | +5.3% |
| 50%-60% | 417 | 55.4% | 54.2% | -1.2% |
| 60%-80% | 915 | 69.2% | 61.9% | -7.4% |
| 80%-100% | 56 | 83.0% | 67.9% | -15.1% |

Brier 0.2507 on 1942 forecasts (base rate 56.1%).

### P(start)
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 50%-70% | 196 | 60.7% | 73.0% | +12.3% |
| 70%-85% | 281 | 76.9% | 70.5% | -6.4% |
| 85%-95% | 161 | 88.7% | 86.3% | -2.4% |
| 95%-100% | 1291 | 100.0% | 91.8% | -8.2% |

Brier 0.1188 on 1942 forecasts (base rate 86.1%).

### P(clean sheet), defenders and keepers who played 60+
| Forecast | n | Forecast mean | Happened | Gap |
|---|---|---|---|---|
| 0%-15% | 56 | 12.7% | 41.1% | +28.3% |
| 15%-25% | 330 | 20.5% | 24.8% | +4.4% |
| 25%-35% | 316 | 29.5% | 32.6% | +3.1% |
| 35%-45% | 77 | 38.6% | 31.2% | -7.4% |

Brier 0.2108 on 792 forecasts (base rate 30.3%).

### Captain test on the model's ten highest-xP likely starters each gameweek (league-wide, not our squad)
| Rule | Captain points (sum) | Per gameweek |
|---|---|---|
| Highest xP | 61 | 5.55 |
| Highest P(10+) | 51 | 4.64 |
| Highest-xP attacker | 65 | 5.91 |
| Best of the ten (hindsight) | 122 | 11.09 |

n = 11 gameweeks: an indication, not proof.
