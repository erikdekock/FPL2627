#!/usr/bin/env python3
"""N-transfer finder: the best squads reachable from the current 15 with at most --n transfers (default 2),
scored like wc_solver (decayed best XI + captain over the xp horizon, bench at 0.1) and ranked against rolling.
Selling prices follow the FPL rule (purchase + half the profit, rounded down); budget = selling value + bank - --min-bank.
After each solution the set of INs is cut, so the list shows the next-best distinct move sets.

Usage: python scripts/two_transfer.py [--xp data/xp/xp_gwNN-MM.csv] [--n 2] [--show 12] [--min-bank 0.3] [--ban NAME] [--out NAME]
A tool to argue with, not a decision (strategy/selection-method.md).
"""
import argparse, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pulp
import wc_solver as w
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ap = argparse.ArgumentParser(); ap.add_argument("--xp"); ap.add_argument("--n", type=int, default=2)
ap.add_argument("--show", type=int, default=12); ap.add_argument("--min-bank", type=float, default=0.3)
ap.add_argument("--ban", action="append", default=[]); ap.add_argument("--out", action="append", default=[], help="force this current player out (repeatable)"); ap.add_argument("--decay", type=float, default=0.84)
a = ap.parse_args()
snap = sorted(glob.glob(os.path.join(ROOT, "data/snapshots/fpl_*.json")))[-1]; s = json.load(open(snap))
xpf = a.xp or sorted(glob.glob(os.path.join(ROOT, "data/xp/xp_gw*.csv")))[-1]
rows, gws = w.load_xp(xpf)
els = {e["id"]: e for e in s["bootstrap"]["elements"]}
cur = {p["element"] for p in s["picks"]["picks"]}
buy = {}
for t in sorted(s["transfers"], key=lambda t: t["time"]): buy[t["element_in"]] = t["element_in_cost"]
bank = s["history"]["current"][-1]["bank"] / 10
def sell(i):
    now = els[i]["now_cost"]; b = buy.get(i, now)
    return (b + (now - b) // 2 if now > b else now) / 10
cand = [r for r in rows if int(r["id"]) in cur or (w.TAG_RANK[r["tag"]] >= w.TAG_RANK["likely"] and r["name"] not in a.ban)]
idx = {int(r["id"]): r for r in cand}
price = {i: (sell(i) if i in cur else float(idx[i]["price"])) for i in idx}
budget = sum(sell(i) for i in cur) + bank
def build(max_changes, cuts):
    prob = pulp.LpProblem("nt", pulp.LpMaximize)
    x = {i: pulp.LpVariable(f"x_{i}", cat="Binary") for i in idx}
    y = {(i, g): pulp.LpVariable(f"y_{i}_{g}", cat="Binary") for i in idx for g in gws}
    c = {(i, g): pulp.LpVariable(f"c_{i}_{g}", cat="Binary") for i in idx for g in gws}
    wt = {g: a.decay ** k for k, g in enumerate(gws)}
    prob += pulp.lpSum(wt[g] * (idx[i][f"xp_gw{g}"] * (y[i, g] + c[i, g]) + 0.1 * idx[i][f"xp_gw{g}"] * (x[i] - y[i, g])) for i in idx for g in gws)
    prob += pulp.lpSum(x.values()) == 15
    for pos, n in w.POS_SLOTS.items(): prob += pulp.lpSum(x[i] for i in idx if idx[i]["pos"] == pos) == n
    prob += pulp.lpSum(price[i] * x[i] for i in idx) <= budget - (a.min_bank if max_changes else 0) + 1e-6
    for team in {r["team"] for r in cand}: prob += pulp.lpSum(x[i] for i in idx if idx[i]["team"] == team) <= 3
    prob += pulp.lpSum(x[i] for i in cur if i in idx) >= 15 - max_changes
    for g in gws:
        prob += pulp.lpSum(y[i, g] for i in idx) == 11; prob += pulp.lpSum(c[i, g] for i in idx) == 1
        for pos, (lo, hi) in w.FORMATION.items():
            prob += pulp.lpSum(y[i, g] for i in idx if idx[i]["pos"] == pos) >= lo
            prob += pulp.lpSum(y[i, g] for i in idx if idx[i]["pos"] == pos) <= hi
        for i in idx: prob += y[i, g] <= x[i]; prob += c[i, g] <= y[i, g]
    for i in cur:
        if i in idx and idx[i]["name"] in a.out and max_changes: prob += x[i] == 0
    for ins in cuts: prob += pulp.lpSum(x[i] for i in ins) <= len(ins) - 1
    prob.solve(pulp.HiGHS(msg=False))
    sq = {i for i in idx if x[i].value() > 0.5}; g0 = gws[0]
    gw0 = sum(idx[i][f"xp_gw{g0}"] for i in idx if y[i, g0].value() > 0.5) + sum(idx[i][f"xp_gw{g0}"] for i in idx if c[i, g0].value() > 0.5)
    return sq, pulp.value(prob.objective), gw0
_, base, base0 = build(0, [])
print(f"{os.path.basename(snap)} · {os.path.basename(xpf)} · bank £{bank:.1f} · up to {a.n} transfers · ROLL objective {base:.1f}, GW{gws[0]} XI {base0:.1f}")
cuts = []
for k in range(a.show):
    sq, obj, g0 = build(a.n, cuts)
    ins = sorted(sq - cur); outs = sorted(cur - sq)
    if not ins: print("(no further improving set)"); break
    cuts.append(ins)
    left = budget - sum(price[i] for i in sq)
    mv = " + ".join(f"{idx[o]['name']} -> {idx[i]['name']} {idx[i]['team']} £{idx[i]['price']}" for o, i in zip(
        sorted(outs, key=lambda i: idx[i]["pos"]), sorted(ins, key=lambda i: idx[i]["pos"])))
    print(f"{obj - base:+5.1f} obj | {g0 - base0:+4.1f} GW{gws[0]} | {mv} · bank after £{left:.1f}")
