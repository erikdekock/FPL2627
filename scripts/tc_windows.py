#!/usr/bin/env python3
"""Triple Captain windows: for each remaining gameweek the best TC targets in the whole game (not only our 15),
with the simulated spread, whether we own them and what a purchase would take.

  python3 scripts/tc_windows.py [--horizon 5] [--top 8] [--n 40000]
The chip adds the player's own score once more, so mean and haul chance are the value of the chip. Display layer.
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xp_model as M, sim_points as S
ap = argparse.ArgumentParser(); ap.add_argument("--horizon", type=int, default=5); ap.add_argument("--top", type=int, default=8); ap.add_argument("--n", type=int, default=40000)
a = ap.parse_args()
snap = M.latest_snapshot(); s = json.load(open(snap)); b = s["bootstrap"]; els = {e["id"]: e for e in b["elements"]}
T = {t["id"]: t["short_name"] for t in b["teams"]}; mine = {p["element"] for p in s["picks"]["picks"]}
buy = {}
for t in sorted(s["transfers"], key=lambda t: t["time"]): buy[t["element_in"]] = t["element_in_cost"]
def sell(i):
    now = els[i]["now_cost"]; c = buy.get(i, now); return (c + (now - c) // 2 if now > c else now) / 10
bank = s["history"]["current"][-1]["bank"] / 10
room = {}  # most money one sale frees per position, and who is sold
for i in mine:
    p = els[i]["element_type"]
    if els[i]["web_name"] != "Haaland" and sell(i) + bank > room.get(p, (0, ""))[0]: room[p] = (sell(i) + bank, els[i]["web_name"])
fx = {}
for f in s["fixtures"]:
    if f["event"]: fx.setdefault((f["event"], f["team_h"]), []).append(T[f["team_a"]] + "(H)"); fx.setdefault((f["event"], f["team_a"]), []).append(T[f["team_h"]] + "(A)")
D = {}; rows, gws = S.simulate(snap, a.horizon, a.n, draws=D)
print(f"{os.path.basename(snap)} · n={a.n} · bank £{bank:.1f}")
best = []
for g in gws:
    c = sorted([(i, x[0]) for (gg, i), x in D.items() if gg == g], key=lambda t: -t[1].mean())[: a.top]
    print(f"\nGW{g}")
    for i, x in c:
        e = els[i]; p = e["element_type"]
        own = "OURS" if i in mine else (f"buy: sell {room[p][1]}" if e["now_cost"] / 10 <= room[p][0] + 1e-9 else f"needs 2 moves (£{e['now_cost']/10:.1f})")
        print(f"  {e['web_name']:14} {T[e['team']]} {' '.join(fx.get((g, e['team']), [])):8} mean {x.mean():.2f} | P>=10 {np.mean(x>=10):4.0%} | P>=15 {np.mean(x>=15):4.0%} | P<=2 {np.mean(x<=2):4.0%} | {own}")
        best.append((x.mean(), g, e["web_name"], own))
print("\nBest windows overall:")
for m, g, nme, own in sorted(best, reverse=True)[:10]: print(f"  GW{g} {nme:14} {m:.2f} {own}")
