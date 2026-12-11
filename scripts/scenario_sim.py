#!/usr/bin/env python3
"""Scenario simulation for a decide chat: line-ups, captains, Triple Captain timing and one transfer, on joint draws
from sim_points.py (team-mates correlated, autosubs and vice-captain applied, rivals simulated on the same draws).

  python3 scripts/scenario_sim.py --xi "A,B,..." --bench "B1,B2,B3" --gk-bench NAME --cap NAME --vice NAME
      [--alt-cap N1,N2] [--swap OUT:IN ...] [--transfer OUT:IN] [--horizon 5] [--n 40000]

A display layer (learning-loop.md): it shows spread and head-to-head chances, it never replaces xP as the ranking number.
"""
import argparse, glob, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xp_model as M, sim_points as S
ap = argparse.ArgumentParser()
for k in ("xi", "bench", "gk-bench", "cap", "vice"): ap.add_argument("--" + k, required=True)
ap.add_argument("--alt-cap", default=""); ap.add_argument("--swap", action="append", default=[])
ap.add_argument("--transfer", action="append", default=[]); ap.add_argument("--horizon", type=int, default=5); ap.add_argument("--n", type=int, default=40000)
a = ap.parse_args()
snap = M.latest_snapshot(); s = json.load(open(snap)); els = {e["id"]: e for e in s["bootstrap"]["elements"]}
mine = [p["element"] for p in s["picks"]["picks"]]
def pid(name, pool=None):
    c = [i for i in (pool or els) if els[i]["web_name"] == name]
    if pool is None and len(c) > 1: c = sorted(c, key=lambda i: -els[i]["total_points"])[:1]
    if not c: raise SystemExit("unknown player: " + name)
    return c[0]
rivals = {k: [(p["element"], p["multiplier"], p["position"], p["is_captain"], p["is_vice_captain"]) for p in ((v.get("picks") or {}).get("picks") or [])] for k, v in s["rivals"].items()}
tr = [(pid(x.split(":")[0], mine), pid(x.split(":")[1])) for x in a.transfer]
keep = set(mine) | {i for v in rivals.values() for i, *_ in v} | {i for _, i in tr}
D = {}; rows, gws = S.simulate(snap, a.horizon, a.n, keep=keep, draws=D); g0 = gws[0]; n = a.n
Z = (np.zeros(n), np.zeros(n, bool))
def d(i, g=None): return D.get((g or g0, i), Z)
LO = {1: 1, 2: 3, 3: 2, 4: 1}
def team_score(xi, bench, gkb, cap, vice, mult=2, g=None):
    """xi/bench: element ids (bench in order, outfield); returns points per draw with autosubs and vice-captain."""
    tot = np.zeros(n); on = {i: d(i, g)[1].copy() for i in xi}
    cnt = {t: sum(on[i] for i in xi if els[i]["element_type"] == t) for t in (2, 3, 4)}
    for i in xi: tot += d(i, g)[0] * on[i]
    gk = next(i for i in xi if els[i]["element_type"] == 1)
    tot += d(gkb, g)[0] * (~on[gk] & d(gkb, g)[1])
    free = sum(~on[i] for i in xi if els[i]["element_type"] != 1).astype(int)
    for b in bench:
        t = els[b]["element_type"]; pl = d(b, g)[1]
        need = np.zeros(n, bool)                      # a formation minimum that only this bench player can still fill
        ok = pl & (free > 0)
        short = sum(np.maximum(LO[k] - cnt[k], 0) for k in (2, 3, 4))
        ok &= (short < free) | (np.maximum(LO[t] - cnt[t], 0) > 0)
        tot += d(b, g)[0] * ok; cnt[t] = cnt[t] + ok; free = free - ok
    c, v = d(cap, g), d(vice, g)
    tot += (mult - 1) * (c[0] * c[1] + v[0] * (~c[1] & v[1]))
    return tot
def rival_score(k):
    pk = sorted(rivals[k], key=lambda p: p[2]); xi = [p[0] for p in pk[:11]]; bench = [p[0] for p in pk[12:]]; gkb = pk[11][0]
    cap = next((p[0] for p in pk if p[3]), xi[0]); vice = next((p[0] for p in pk if p[4]), xi[1])
    return team_score(xi, bench, gkb, cap, vice), els[cap]["web_name"]
def line(tag, x, base=None, riv=None):
    q = np.percentile(x, [10, 50, 90]); o = f"{tag:46} mean {x.mean():5.1f} | p10-p90 {q[0]:.0f}-{q[2]:.0f} | P>=70 {np.mean(x>=70):4.0%}"
    if base is not None: o += f" | v base {np.mean(x-base):+.2f}, better {np.mean(x>base):.0%} worse {np.mean(x<base):.0%}"
    if riv is not None: o += f" | v leader {np.mean(x-riv):+.1f}, P(gain>=10) {np.mean(x-riv>=10):.0%}, P(lose>=10) {np.mean(riv-x>=10):.0%}"
    print(o)
xi = [pid(x.strip(), mine) for x in a.xi.split(",")]; bench = [pid(x.strip(), mine) for x in a.bench.split(",")]
gkb = pid(a.gk_bench, mine); cap = pid(a.cap, mine); vice = pid(a.vice, mine)
LEAD = "6913443"; jas, jc = rival_score(LEAD)
print(f"{os.path.basename(snap)} · GW{g0} · n={n} · leader's GW{g0-1} team, captain {jc}: mean {jas.mean():.1f}")
print("\n== Players (GW%d) ==" % g0)
for i in xi + bench + [gkb]:
    x = d(i)[0]; q = np.percentile(x, [10, 90]); print(f"  {els[i]['web_name']:12} mean {x.mean():.2f} range {q[0]:.0f}-{q[1]:.0f} P>=10 {np.mean(x>=10):.0%} P<=2 {np.mean(x<=2):.0%} plays {d(i)[1].mean():.0%}")
base = team_score(xi, bench, gkb, cap, vice)
print("\n== Line-up ==")
line(f"BASE (C {a.cap}, V {a.vice})", base, None, jas)
for sw in a.swap:
    o, i = [pid(x, mine) for x in sw.split(":")]
    xi2 = [i if x == o else x for x in xi]; b2 = [o if x == i else x for x in bench]
    ty = [els[x]["element_type"] for x in xi2]
    if any(ty.count(k) < LO[k] for k in LO) or ty.count(4) > 3 or ty.count(2) > 5 or ty.count(3) > 5: print(f"  {sw}: invalid formation"); continue
    line(f"start {els[i]['web_name']} for {els[o]['web_name']}", team_score(xi2, b2, gkb, cap, vice), base)
print("\n== Captain (same XI) ==")
for c in [a.cap] + [x for x in a.alt_cap.split(",") if x]:
    ci = pid(c, mine); line(f"C {c}", team_score(xi, bench, gkb, ci, vice if ci != vice else cap), base if c != a.cap else None, jas)
print("\n== Triple Captain: this week or later (captain's own points = what the chip adds) ==")
for g in gws:
    best = sorted(mine, key=lambda i: -d(i, g)[0].mean())[:3]
    print(f"  GW{g}: " + " · ".join(f"{els[i]['web_name']} {d(i,g)[0].mean():.2f} (P>=10 {np.mean(d(i,g)[0]>=10):.0%}, P<=2 {np.mean(d(i,g)[0]<=2):.0%})" for i in best))
if len(gws) > 1:
    now = d(cap)[0] * d(cap)[1]
    for g in gws[1:]:
        b = max(mine, key=lambda i: d(i, g)[0].mean()); later = d(b, g)[0]
        for miss in (0.0, 0.05, 0.10):
            lz = later * (np.random.default_rng(g).random(n) >= miss)
            print(f"  TC now ({a.cap}) v GW{g} ({els[b]['web_name']}), extra absence risk {miss:.0%}: now {now.mean():.2f} v later {lz.mean():.2f} | now better {np.mean(now>lz):.0%}, later better {np.mean(lz>now):.0%}")
for o, i in tr:
    print(f"\n== Transfer {els[o]['web_name']} -> {els[i]['web_name']} ==")
    cum_o = np.zeros(n); cum_i = np.zeros(n)
    for g in gws:
        x, y = d(o, g)[0], d(i, g)[0]; cum_o += x; cum_i += y
        print(f"  GW{g}: {x.mean():.2f} v {y.mean():.2f} | IN better {np.mean(y>x):.0%}, OUT better {np.mean(x>y):.0%} | cumulative {np.mean(cum_i-cum_o):+.2f}, P(IN ahead) {np.mean(cum_i>cum_o):.0%}, P(IN ahead by 5+) {np.mean(cum_i-cum_o>=5):.0%}, P(OUT ahead by 5+) {np.mean(cum_o-cum_i>=5):.0%}")
