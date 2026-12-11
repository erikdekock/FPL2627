#!/usr/bin/env python3
"""Points distribution per player per gameweek, by Monte Carlo on the xP model's own inputs.

  python3 scripts/sim_points.py [--snapshot F] [--horizon 1] [--n 20000]   -> data/xp/sim_gwNN.csv

Why: xP is an average. Captaincy and the Triple Captain pay the top of the distribution, and two players with the
same xP get there differently. This gives p10/p50/p90, P(>=10), P(>=15), P(<=2) and the simulated mean.

How (per fixture, n draws, both teams together so team-mates are correlated):
  team goals for and against ~ Poisson(lambda) from xp_model's fixture lambdas;
  a player's goals ~ Binomial(team goals, his share of the team's expected goals), assists likewise;
  minutes state: 60+ / under 60 / did not play, from p_start, p_play and the model's 60-minute rule;
  clean sheet and goals-conceded points from the same simulated goals against (so defenders move together);
  saves ~ Poisson, defensive contribution ~ Bernoulli(model threshold probability), cards ~ Bernoulli;
  bonus: mostly attached to the players who scored, assisted twice or kept a clean sheet, scaled to the model's mean.
The simulated mean sits a little below the analytic xP (column sim_minus_xp) because the simulation caps minutes at
what 'nailed' players actually delivered in GW2-12; it is a display layer and never replaces xP as the ranking number. Calibration of P(>=10): `scripts/learn.py calibration`.
"""
import argparse, csv, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xp_model as M

ROOT = M.ROOT
START_CAP_60 = float(os.environ.get('SIM_P60_CAP', '0.86'))
PLAY_CAP = float(os.environ.get('SIM_PLAY_CAP', '0.955'))


def simulate(snapshot, horizon=1, n=20000, seed=7, min_xp=1.5, keep=None, draws=None):
    """Return (rows, gws). rows: one dict per player per gameweek with the distribution summary.
    Pass a dict as `draws` to also receive the raw draws: draws[(gw, id)] = (points array, played array)."""
    s = json.load(open(snapshot)); b, fixtures = s["bootstrap"], s["fixtures"]
    teams = {t["id"]: t for t in b["teams"]}
    next_gw = next(ev["id"] for ev in b["events"] if ev["is_next"])
    gws = list(range(next_gw, next_gw + horizon))
    strengths, gpg = M.team_strengths(b, fixtures)
    lambdas = M.fixture_lambdas(fixtures, strengths, gpg, gws)
    gp = {t: strengths[t]["played"] for t in teams}
    tavg = {t: strengths[t]["att"] * gpg for t in teams}
    pos_avg = M.position_averages(b["elements"])
    rng = np.random.default_rng(seed)
    by_team = {}
    for e in b["elements"]:
        by_team.setdefault(e["team"], []).append(e)
    out = []
    for gw in gws:
        total = {}; mean_xp = {}
        for f in fixtures:
            if f["event"] != gw: continue
            h, a = f["team_h"], f["team_a"]
            lam_h = next(x[2] for x in lambdas[h][gw] if x[0] == a and x[1] == "H")
            lam_a = next(x[2] for x in lambdas[a][gw] if x[0] == h and x[1] == "A")
            G = {h: rng.poisson(lam_h, n), a: rng.poisson(lam_a, n)}
            for t, opp, lam_for, lam_against in ((h, a, lam_h, lam_a), (a, h, lam_a, lam_h)):
                gf, ga = G[t], G[opp]
                for e in by_team.get(t, []):
                    p_play, xmins, tag, p_start = M.minutes_model(e, gp[t])
                    if p_play <= 0: continue
                    r = M.player_fixture_xp(e, lam_for, lam_against, p_play, p_start, xmins, tavg[t], gp[t], pos_avg)
                    if r["xp"] < min_xp and (keep is None or e["id"] not in keep): continue
                    pos = e["element_type"]
                    p60 = min(p_play, max(0.0, r["app"] - p_play))
                    # minutes realism (display layer only; fitted on GW2-12: 'nailed' players started 90%, played 60+ in 86%, 0 min in 5%)
                    p60 = min(p60, START_CAP_60); p_sim = min(p_play, PLAY_CAP)
                    u = rng.random(n)
                    s60 = u < p60; plays = u < p_sim
                    pts = plays.astype(float) + s60
                    mu_g = r["goals"] / M.GOAL_PTS[pos] / p_play; mu_a = r["assists"] / 3 / p_play
                    goals = rng.binomial(gf, min(0.95, mu_g / lam_for)) * plays
                    assists = rng.binomial(np.maximum(gf - goals, 0), min(0.95, mu_a / lam_for)) * plays
                    pts += goals * M.GOAL_PTS[pos] + assists * 3
                    cs = s60 & (ga == 0)
                    pts += cs * M.CS_PTS[pos]
                    if pos in (1, 2): pts -= s60 * (ga // 2)
                    if pos == 1 and r["saves"] > 0: pts += (rng.poisson(3 * r["saves"] / p_play, n) // 3) * plays
                    if r["defcon"] > 0: pts += 2 * ((rng.random(n) < min(1.0, r["defcon"] / 2 / p_play)) & plays)
                    if r["cards"] < 0: pts -= (rng.random(n) < min(1.0, -r["cards"] / p_play)) & plays
                    # bonus: scaled to the model mean, concentrated on the draws with a return
                    bm = r["bonus"]
                    if bm > 0:
                        ev = (goals >= 1) | (assists >= 2) | (cs & (pos in (1, 2)))
                        pe = max(1e-6, ev.mean()); share = min(1.0, bm / (2.0 * pe))
                        hit = ev & (rng.random(n) < share)
                        pts += hit * rng.choice([1, 2, 3], n, p=[0.3, 0.4, 0.3])
                        rest = max(0.0, bm - 2.0 * share * pe) / 1.5 / max(1e-6, (plays & ~ev).mean())
                        pts += ((plays & ~ev) & (rng.random(n) < min(1.0, rest))) * rng.choice([1, 2], n)
                    total[e["id"]] = total.get(e["id"], 0) + pts
                    if draws is not None:
                        o = draws.get((gw, e["id"]))
                        draws[(gw, e["id"])] = (pts, plays) if o is None else (o[0] + pts, o[1] | plays)
                    mean_xp[e["id"]] = mean_xp.get(e["id"], 0) + r["xp"]
                    total.setdefault(("meta", e["id"]), (e, tag, p_start, r["p_cs"]))
        for pid, pts in total.items():
            if isinstance(pid, tuple): continue
            e, tag, p_start, p_cs = total[("meta", pid)]
            q = np.percentile(pts, [10, 50, 90])
            out.append({"gw": gw, "id": pid, "name": e["web_name"], "team": teams[e["team"]]["short_name"], "pos": M.POS[e["element_type"]],
                        "tag": tag, "p_start": round(p_start, 2), "p_cs": round(p_cs, 3), "xp": round(mean_xp[pid], 2), "sim_mean": round(float(pts.mean()), 2),
                        "sim_minus_xp": round(float(pts.mean()) - mean_xp[pid], 2), "p10": int(q[0]), "p50": int(q[1]), "p90": int(q[2]),
                        "p_ge10": round(float((pts >= 10).mean()), 3), "p_ge15": round(float((pts >= 15).mean()), 3), "p_le2": round(float((pts <= 2).mean()), 3)})
    return out, gws


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--snapshot"); ap.add_argument("--horizon", type=int, default=1); ap.add_argument("--n", type=int, default=20000)
    a = ap.parse_args()
    rows, gws = simulate(a.snapshot or M.latest_snapshot(), a.horizon, a.n)
    dst = os.path.join(ROOT, "data", "xp", f"sim_gw{gws[0]:02d}.csv")
    with open(dst, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(sorted(rows, key=lambda r: (r["gw"], -r["xp"])))
    d = [r["sim_minus_xp"] for r in rows if r["gw"] == gws[0] and r["xp"] >= 3]
    print(f"{dst}: {len(rows)} rows, GWs {gws[0]}-{gws[-1]}; sim mean minus xP on {len(d)} players with xP>=3: mean {np.mean(d):+.2f}, max abs {np.max(np.abs(d)):.2f}")
    for r in sorted([r for r in rows if r["gw"] == gws[0]], key=lambda r: -r["p_ge10"])[:12]:
        print(f"  {r['name']:14} {r['team']} {r['pos']:3} xP {r['xp']:.2f} sim {r['sim_mean']:.2f} range {r['p10']}-{r['p90']} P>=10 {r['p_ge10']:.0%} P<=2 {r['p_le2']:.0%}")
