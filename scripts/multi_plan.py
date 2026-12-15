#!/usr/bin/env python3
"""Multi-week transfer planner (MILP, pulp + HiGHS): plans transfers, free-transfer banking, hits and the
Triple Captain week together over the xP horizon, instead of one gameweek at a time.

Model per gameweek g of the xp file (e.g. GW16-25):
- squad x[i,g] (15, 2/5/5/3, max 3 per club), XI y[i,g] (valid formation), captain c[i,g], TC t[i,g]
- transfers in/out per week; free transfers f[g]: f[first] = --ft, f[g+1] <= f[g] - free_used[g] + 1, f <= 5
  (FPL 2026/27: +1 a week, at most 5 banked); extra transfers cost 4 points each (hits)
- money: bank after each week >= --min-bank; our players sell at the FPL selling price (purchase + half
  the profit), everyone else at today's price (no price changes modelled)
- TC: at most one week, only up to --tc-last (set 1 expires at the GW19 deadline); --no-tc if already used
- objective: decayed (--decay per week) XI xP + captain + TC + 0.1 x bench xP - 4 x hits
- --haircut H: incoming players' xP is multiplied by (1 - H). The optimiser favours players whose xP is
  overestimated (winner's curse); 0.1 is a reasonable guard. Our own 15 keep their xP.
Scenario switches: --out NAME[:GW] forces a sale by that GW; --keep NAME; --max-hits N (total); --max-moves-gw N;
--plan-until GW (no transfers after it, default: last GW of the file).
--friction F: F points charged per transfer (default 0.75) so a move must beat model noise; stops churn.
A tool to argue with, not a decision. Usage: python3 scripts/multi_plan.py [--xp data/xp/xp_gw16-25.csv] [...]
"""
import argparse, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pulp
import wc_solver as w
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ap = argparse.ArgumentParser()
ap.add_argument("--xp"); ap.add_argument("--ft", type=int, default=3); ap.add_argument("--decay", type=float, default=0.9)
ap.add_argument("--haircut", type=float, default=0.1); ap.add_argument("--min-bank", type=float, default=0.0)
ap.add_argument("--max-hits", type=int, default=99); ap.add_argument("--max-moves-gw", type=int, default=5)
ap.add_argument("--out", action="append", default=[]); ap.add_argument("--keep", action="append", default=[])
ap.add_argument("--ban", action="append", default=[]); ap.add_argument("--tc-last", type=int, default=19)
ap.add_argument("--no-tc", action="store_true"); ap.add_argument("--plan-until", type=int)
ap.add_argument("--pool", type=int, default=22, help="candidates per position (by decayed xP and by xP per £)")
ap.add_argument("--friction", type=float, default=0.75, help="points charged per transfer: model error and churn guard")
ap.add_argument("--rival", help="ENTRY:W - players in this rival's current squad count (1-W) of their xP (sword lens: points he also gets do not gain on him)")
ap.add_argument("--label", default="plan"); ap.add_argument("--json")
a = ap.parse_args()
snap = sorted(glob.glob(os.path.join(ROOT, "data/snapshots/fpl_*.json")))[-1]; s = json.load(open(snap))
xpf = a.xp or sorted(glob.glob(os.path.join(ROOT, "data/xp/xp_gw*.csv")))[-1]
rows, gws = w.load_xp(xpf)
els = {e["id"]: e for e in s["bootstrap"]["elements"]}
cur = {p["element"] for p in s["picks"]["picks"]}
buy = {}
for t in sorted(s["transfers"], key=lambda t: t["time"]): buy[t["element_in"]] = t["element_in_cost"]
bank0 = s["history"]["current"][-1]["bank"] / 10
def sell(i):
    now = els[i]["now_cost"]; b = buy.get(i, now)
    return (b + (now - b) // 2 if now > b else now) / 10
ok = [r for r in rows if int(r["id"]) in cur or (w.TAG_RANK[r["tag"]] >= w.TAG_RANK["likely"] and r["name"] not in a.ban)]
pool = {int(r["id"]) for r in ok if int(r["id"]) in cur}
for pos in ("GK", "DEF", "MID", "FWD"):
    pr = [r for r in ok if r["pos"] == pos]
    for key in (lambda r: -float(r["xp_decayed"]), lambda r: -float(r["xp_decayed"]) / float(r["price"])):
        pool |= {int(r["id"]) for r in sorted(pr, key=key)[:a.pool]}
idx = {int(r["id"]): r for r in ok if int(r["id"]) in pool}
rv = set(); rw = 0.0
if a.rival:
    ent, _, wv = a.rival.partition(":"); rw = float(wv or 0.5)
    rv = {p["element"] for p in s["rivals"][ent]["picks"]["picks"]}
xp = {(i, g): float(idx[i][f"xp_gw{g}"]) * (1 if i in cur else 1 - a.haircut) * (1 - rw if i in rv else 1) for i in idx for g in gws}
sp = {i: (sell(i) if i in cur else float(idx[i]["price"])) for i in idx}   # selling price
bp = {i: float(idx[i]["price"]) for i in idx}                            # buying price
until = a.plan_until or gws[-1]
P = pulp.LpProblem("multi", pulp.LpMaximize); B = "Binary"
x = {(i, g): pulp.LpVariable(f"x_{i}_{g}", cat=B) for i in idx for g in gws}
y = {(i, g): pulp.LpVariable(f"y_{i}_{g}", cat=B) for i in idx for g in gws}
c = {(i, g): pulp.LpVariable(f"c_{i}_{g}", cat=B) for i in idx for g in gws}
tc = {(i, g): pulp.LpVariable(f"t_{i}_{g}", cat=B) for i in idx for g in gws if g <= a.tc_last and not a.no_tc}
ti = {(i, g): pulp.LpVariable(f"in_{i}_{g}", cat=B) for i in idx for g in gws}
to = {(i, g): pulp.LpVariable(f"out_{i}_{g}", cat=B) for i in idx for g in gws}
f = {g: pulp.LpVariable(f"f_{g}", 0, 5, cat="Integer") for g in gws}
u = {g: pulp.LpVariable(f"u_{g}", 0, 5, cat="Integer") for g in gws}
h = {g: pulp.LpVariable(f"h_{g}", 0, 15, cat="Integer") for g in gws}
bank = {g: pulp.LpVariable(f"bank_{g}", a.min_bank) for g in gws}
wt = {g: a.decay ** k for k, g in enumerate(gws)}
P += pulp.lpSum(wt[g] * (xp[i, g] * (y[i, g] + c[i, g]) + 0.1 * xp[i, g] * (x[i, g] - y[i, g])) for i in idx for g in gws) \
    + pulp.lpSum(wt[g] * xp[i, g] * v for (i, g), v in tc.items()) - pulp.lpSum(4 * wt[g] * h[g] for g in gws) - a.friction * pulp.lpSum(ti.values())
P += f[gws[0]] == a.ft
prev_bank = bank0
for k, g in enumerate(gws):
    for i in idx:
        before = (1 if i in cur else 0) if k == 0 else x[i, gws[k - 1]]
        P += x[i, g] - before == ti[i, g] - to[i, g]
        P += ti[i, g] + to[i, g] <= 1
        P += y[i, g] <= x[i, g]; P += c[i, g] <= y[i, g]
        if (i, g) in tc: P += tc[i, g] <= c[i, g]
        if g > until: P += ti[i, g] == 0
    P += pulp.lpSum(x[i, g] for i in idx) == 15
    for pos, n in w.POS_SLOTS.items(): P += pulp.lpSum(x[i, g] for i in idx if idx[i]["pos"] == pos) == n
    for team in {r["team"] for r in idx.values()}: P += pulp.lpSum(x[i, g] for i in idx if idx[i]["team"] == team) <= 3
    P += pulp.lpSum(y[i, g] for i in idx) == 11; P += pulp.lpSum(c[i, g] for i in idx) == 1
    for pos, (lo, hi) in w.FORMATION.items():
        P += pulp.lpSum(y[i, g] for i in idx if idx[i]["pos"] == pos) >= lo
        P += pulp.lpSum(y[i, g] for i in idx if idx[i]["pos"] == pos) <= hi
    nt = pulp.lpSum(ti[i, g] for i in idx)
    P += nt <= a.max_moves_gw
    P += u[g] <= f[g]; P += u[g] <= nt; P += h[g] >= nt - u[g]
    if k + 1 < len(gws): P += f[gws[k + 1]] <= f[g] - u[g] + 1
    P += bank[g] == prev_bank + pulp.lpSum(sp[i] * to[i, g] - bp[i] * ti[i, g] for i in idx)
    prev_bank = bank[g]
P += pulp.lpSum(h.values()) <= a.max_hits
if tc: P += pulp.lpSum(tc.values()) <= 1
for spec in a.out:
    name, _, by = spec.partition(":"); by = int(by) if by else gws[0]
    for i in idx:
        if idx[i]["name"] == name and i in cur: P += x[i, by] == 0
for name in a.keep:
    for i in idx:
        if idx[i]["name"] == name:
            for g in gws: P += x[i, g] == 1
P.solve(pulp.HiGHS(msg=False, timeLimit=240))
status = pulp.LpStatus[P.status]
res = {"label": a.label, "status": status, "objective": round(pulp.value(P.objective), 1), "xp_file": os.path.basename(xpf),
       "snapshot": os.path.basename(snap), "args": vars(a), "weeks": []}
ftc = a.ft
for g in gws:
    ins = [i for i in idx if ti[i, g].value() > 0.5]; outs = [i for i in idx if to[i, g].value() > 0.5]
    xi = [i for i in idx if y[i, g].value() > 0.5]; cap = [i for i in idx if c[i, g].value() > 0.5][0]
    t3 = [i for i in idx if (i, g) in tc and tc[i, g].value() > 0.5]
    raw = sum(float(idx[i][f"xp_gw{g}"]) for i in xi) + float(idx[cap][f"xp_gw{g}"]) * (2 if t3 else 1)
    ft_now = ftc; ftc = min(5, max(0, ftc - len(ins)) + 1)
    res["weeks"].append({"gw": g, "ft": ft_now, "moves": [f"{idx[o]['name']} -> {idx[i]['name']}" for o, i in zip(
        sorted(outs, key=lambda i: (idx[i]["pos"], -sp[i])), sorted(ins, key=lambda i: (idx[i]["pos"], -bp[i])))],
        "out": [idx[i]["name"] for i in outs], "in": [f"{idx[i]['name']} {idx[i]['team']} £{bp[i]}" for i in ins],
        "hits": round(h[g].value()), "bank": round(bank[g].value(), 1), "captain": idx[cap]["name"], "tc": bool(t3), "xi_xp": round(raw, 1),
        "xi_ids": xi, "cap_id": cap, "squad_ids": [i for i in idx if x[i, g].value() > 0.5]})
if a.json:
    json.dump(res, open(a.json, "w"), indent=1, ensure_ascii=False)
print(f"[{a.label}] {status} · obj {res['objective']} (friction {a.friction}) · {res['xp_file']} · FT {a.ft} · haircut {a.haircut} · decay {a.decay}")
for r in res["weeks"]:
    mv = ", ".join(r["moves"]) if r["moves"] else ("-" if not r["out"] else f"{r['out']} -> {r['in']}")
    print(f"  GW{r['gw']}: FT {r['ft']} | {mv} | hits {r['hits']} | bank {r['bank']} | C {r['captain']}{' (TC)' if r['tc'] else ''} | XI {r['xi_xp']}")
