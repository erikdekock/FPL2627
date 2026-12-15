#!/usr/bin/env python3
"""Evaluate multi_plan.py scenarios on the same Monte Carlo draws (sim_points.py), GW first..first+H-1.

For each plan: our points per draw (planned XI, captain x2, TC x3, minus 4 per hit; no autosubs), and the
same for rivals with their CURRENT XI and captain every week (their transfers and chips are not modelled, so
the rival line is a floor for them). Reports mean, p10/p90, mean gain on each rival and P(gain >= 10 / >= 20).
Usage: python3 scripts/plan_eval.py data/plan/scenarios/*.json [--horizon 4] [--n 20000] [--out data/plan/scenario_eval.json]
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xp_model as M, sim_points as S
ap = argparse.ArgumentParser(); ap.add_argument("plans", nargs="+"); ap.add_argument("--horizon", type=int, default=4)
ap.add_argument("--n", type=int, default=20000); ap.add_argument("--out")
ap.add_argument("--rivals", default="6913443:Jason,8205933:Richard,41757:Alex")
a = ap.parse_args()
snap = M.latest_snapshot(); s = json.load(open(snap))
P = [json.load(open(f)) for f in a.plans]
riv = {k.split(":")[0]: k.split(":")[1] for k in a.rivals.split(",")}
rp = {k: s["rivals"][k]["picks"]["picks"] for k in riv}
keep = {i for p in P for w in p["weeks"] for i in w["xi_ids"]} | {q["element"] for v in rp.values() for q in v}
D = {}; _, gws = S.simulate(snap, a.horizon, a.n, keep=keep, draws=D); n = a.n
Z = np.zeros(n)
def pts(i, g): return D.get((g, i), (Z, None))[0]
R = {}
for k, name in riv.items():
    tot = np.zeros(n)
    for g in gws:
        for q in rp[k]:
            if q["multiplier"] > 0: tot += pts(q["element"], g) * (2 if q["is_captain"] else 1)
    R[name] = tot
out = {"snapshot": os.path.basename(snap), "gws": gws, "n": n, "plans": {}}
print(f"{os.path.basename(snap)} · GW{gws[0]}-{gws[-1]} · n={n} · rivals keep their current XI and captain (no transfers/chips)")
print(f"{'plan':22}{'mean':>7}{'p10':>6}{'p90':>6}" + "".join(f"{'v '+nm:>10}{'P+10':>6}{'P+20':>6}" for nm in R))
for p in P:
    tot = np.zeros(n); hits = 0
    for w in p["weeks"]:
        g = w["gw"]
        if g not in gws: continue
        hits += w["hits"]
        for i in w["xi_ids"]:
            m = (3 if w["tc"] else 2) if i == w["cap_id"] else 1
            tot += pts(i, g) * m
    tot -= 4 * hits
    row = {"mean": round(float(tot.mean()), 1), "p10": round(float(np.percentile(tot, 10)), 1), "p90": round(float(np.percentile(tot, 90)), 1), "v": {}}
    line = f"{p['label']:22}{row['mean']:>7}{row['p10']:>6}{row['p90']:>6}"
    for nm, rt in R.items():
        dlt = tot - rt
        row["v"][nm] = {"mean": round(float(dlt.mean()), 1), "p_gain10": round(float((dlt >= 10).mean()), 2), "p_gain20": round(float((dlt >= 20).mean()), 2), "p_lose10": round(float((dlt <= -10).mean()), 2)}
        line += f"{row['v'][nm]['mean']:>10}{row['v'][nm]['p_gain10']:>6}{row['v'][nm]['p_gain20']:>6}"
    out["plans"][p["label"]] = row; print(line)
if a.out: json.dump(out, open(a.out, "w"), indent=1)
