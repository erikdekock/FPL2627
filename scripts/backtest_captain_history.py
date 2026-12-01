#!/usr/bin/env python3
"""Captain rules on public history (vaastav/Fantasy-Premier-League merged_gw.csv).

The archive's xP column is recorded after the gameweek and leaks the result (checked 1 Dec 2026), so it is NOT used.
Forecast here = a player's mean points over his previous six gameweeks (regular starters only): crude but leak-free.

  python3 scripts/backtest_captain_history.py DIR_WITH_SEASON_CSVS   -> docs/audits/captain-rule-backtest.md

Per gameweek the candidates are the ten highest-xP players in the league (a proxy for a strong squad's options).
Rule 21 = highest xP. Rule 21b (the part history can test) = inside a band of the leader, attacker over defender or
keeper, then xP. Club stacks, Europe and penalties are not in this data. Paired difference per gameweek, bootstrap 95%.
"""
import csv, glob, os, random, statistics as st, sys
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
random.seed(3); rows = []
for f in sorted(glob.glob(os.path.join(sys.argv[1], "*.csv"))):
    season = os.path.basename(f)[:-4]; gw = {}
    for r in csv.DictReader(open(f, encoding="utf-8", errors="replace")):
        try: g = int(float(r.get("GW") or r.get("round"))); p = int(r["total_points"]); m = int(r["minutes"])
        except (TypeError, ValueError, KeyError): continue
        k = (r["name"], g); o = gw.get(k)          # double gameweeks: sum the fixtures
        gw[k] = (p + (o[0] if o else 0), m + (o[1] if o else 0), r["position"])
    names = {k[0] for k in gw}
    for g in range(7, 39):
        c = []
        for nm in names:
            if (nm, g) not in gw: continue
            prev = [gw[(nm, h)] for h in range(g - 6, g) if (nm, h) in gw]
            if len(prev) < 5 or sum(1 for v in prev if v[1] >= 60) < 5 or prev[-1][1] < 60: continue   # a regular starter coming in
            c.append((st.mean(v[0] for v in prev), gw[(nm, g)][0], gw[(nm, g)][2]))
        c = sorted(c, key=lambda v: -v[0])[:10]
        if len(c) < 10: continue
        row = {"season": season, "gw": g, "r21": c[0][1], "best": max(v[1] for v in c), "lead_def": c[0][2] in ("DEF", "GK", "GKP")}
        for band in (0.5, 1.0, 1.5):
            inb = [v for v in c if c[0][0] - v[0] <= band]; att = [v for v in inb if v[2] not in ("DEF", "GK", "GKP")]
            row[f"b{band}"] = (att or inb)[0][1]
        rows.append(row)
def ci(d):
    m = [st.mean(random.choices(d, k=len(d))) for _ in range(4000)]; m.sort(); return m[100], m[3899]
n = len(rows); M = [f"# Captain rule on public history (auto) · {n} gameweeks, seasons {rows[0]['season']} to {rows[-1]['season']}", "",
     "Forecast = mean points over the previous six gameweeks (regular starters; the archive's own xP leaks the result and is not used); candidates = the ten highest each gameweek from GW7. Captain points before doubling.", "",
     "| Rule | Mean captain points | Difference v rule 21 | 95% interval | Gameweeks where the pick differs |", "|---|---|---|---|---|",
     f"| Rule 21: highest xP | {st.mean(r['r21'] for r in rows):.2f} | – | – | – |"]
for band in (0.5, 1.0, 1.5):
    d = [r[f"b{band}"] - r["r21"] for r in rows]; lo, hi = ci(d)
    M.append(f"| 21b: attacker inside a {band} band | {st.mean(r[f'b{band}'] for r in rows):.2f} | {st.mean(d):+.2f} | {lo:+.2f} to {hi:+.2f} | {sum(1 for x in d if x) } differ in points, leader was DEF/GK in {sum(r['lead_def'] for r in rows)} |")
M += [f"| Hindsight best of the ten | {st.mean(r['best'] for r in rows):.2f} | | | |", "",
      "Per season (rule 21 / band 1.0): " + " · ".join(f"{s} {st.mean(r['r21'] for r in rows if r['season']==s):.2f}/{st.mean(r['b1.0'] for r in rows if r['season']==s):.2f}" for s in sorted({r['season'] for r in rows})),
      "", "Reading: the interval decides. If it includes zero, the attacker tie-break is not shown to add points and rule 21 stays binding (strategy/learning-loop.md)."]
os.makedirs(os.path.join(ROOT, "docs/audits"), exist_ok=True); open(os.path.join(ROOT, "docs/audits/captain-rule-backtest.md"), "w").write("\n".join(M) + "\n"); print("\n".join(M))
