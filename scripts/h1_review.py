#!/usr/bin/env python3
"""First-half league review (GW1..last finished or provisional GW): per manager, where the points came from.

Input: the newest snapshot (rivals[*].history.current/chips, picks), data/audit/captains.csv and
data/audit/transfers_league.csv (scripts/league_analysis.py). Nothing from memory or the network.
Output: data/plan/h1_league.json and a printed table.

Definitions:
- FT estimate: GW1 unlimited; from GW2 one FT, +1 after every GW, cap 5; a WC/FH week resets the bank to 1 FT for the next GW
  (fits our verified counts: GW8 1, GW10 1, GW14 1, GW16 3).
  The public API has no FT count, so this is an estimate. 'wasted' = FTs lost to the cap.
- Chip gain: BB = points_on_bench is NOT the boost (bench is counted in points that week), so BB gain is read
  from points minus the manager's own season mean that week is unreliable; we report the GW score v the league
  mean that week instead, for every chip. TC gain = captains.csv tc_extra.
- Bench = sum of points_on_bench outside BB weeks (points left unused).
"""
import csv, glob, json, os, statistics, collections
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
snap = sorted(glob.glob(os.path.join(ROOT, "data/snapshots/fpl_*.json")))[-1]
s = json.load(open(snap)); b = s["bootstrap"]
E = {e["id"]: e for e in b["elements"]}; T = {t["id"]: t["short_name"] for t in b["teams"]}
names = {str(r["entry"]): r["player_name"].split()[0] for r in s["league"]["standings"]["results"]}
names["1218083"] = "R.W."
cap = collections.defaultdict(dict)
for r in csv.DictReader(open(os.path.join(ROOT, "data/audit/captains.csv"))): cap[r["manager"]][int(r["gw"])] = r
tr = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(ROOT, "data/audit/transfers_league.csv"))): tr[r["manager"]].append(r)
hist = {k: v["history"] for k, v in s["rivals"].items()}
gws = sorted({h["event"] for v in hist.values() for h in v["current"]})
gw_mean = {g: statistics.mean(h["points"] for v in hist.values() for h in v["current"] if h["event"] == g) for g in gws}
out = {"snapshot": os.path.basename(snap), "gws": [gws[0], gws[-1]], "gw_mean": gw_mean, "managers": {}}
for k, v in hist.items():
    n = names.get(k, k); chips = {c["event"]: c["name"] for c in v["chips"]}
    ft, wasted, used, earned = 1, 0, 0, 0
    for h in v["current"]:
        g = h["event"]
        if g == 1: continue
        earned += 1
        if chips.get(g) in ("wildcard", "freehit"):
            ft = 0  # verified on our own history: GW8 after WC1 had 1 FT, GW10 1, GW14 1 (briefs)
        else:
            paid = h["event_transfers_cost"] // 4
            used += h["event_transfers"]; ft = max(0, ft - (h["event_transfers"] - paid))
        if ft == 5: wasted += 1
        ft = min(5, ft + 1)
    cur = v["current"]
    bench = sum(h["points_on_bench"] for h in cur if chips.get(h["event"]) != "bboost")
    chipgw = {c: {"gw": g, "pts": next(h["points"] for h in cur if h["event"] == g), "v_mean": round(next(h["points"] for h in cur if h["event"] == g) - gw_mean[g], 1)} for g, c in chips.items()}
    caps = cap.get(n, {})
    ts = [t for t in tr.get(n, []) if t["chip"] == ""]
    pk = s["rivals"][k]["picks"]
    squad = [{"name": E[p["element"]]["web_name"], "club": T[E[p["element"]]["team"]], "pos": p["position"],
              "status": E[p["element"]]["status"], "news": E[p["element"]]["news"]} for p in pk["picks"]]
    out["managers"][n] = {
        "entry": int(k), "total": cur[-1]["total_points"], "last_gw": cur[-1]["points"], "bank": cur[-1]["bank"] / 10, "value": cur[-1]["value"] / 10,
        "transfers": used, "hit_pts": sum(h["event_transfers_cost"] for h in cur), "ft_est_next": ft, "ft_wasted_est": wasted,
        "bench_unused": bench, "captain_total": sum(float(c["captain_pts"]) for c in caps.values()),
        "captain_v_haaland": sum(float(c["vs_haaland"]) for c in caps.values()),
        "transfer_net": round(sum(float(t["net_after_hit"]) for t in ts)), "chips_used": chipgw,
        "chips_left_set1": [c for c in ("wildcard", "freehit", "bboost", "3xc") if c not in chips.values()],
        "gw_v_mean": {g: round(h["points"] - gw_mean[g], 1) for g in gws for h in cur if h["event"] == g},
        "squad": squad, "flagged": [x["name"] + " (" + x["status"] + ")" for x in squad if x["status"] != "a"],
    }
os.makedirs(os.path.join(ROOT, "data/plan"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data/plan/h1_league.json"), "w"), indent=1, ensure_ascii=False)
print(out["snapshot"], "GW", gws[0], "-", gws[-1])
print(f"{'mgr':9}{'tot':>5}{'trf':>4}{'hit':>4}{'FTnx':>5}{'wst':>4}{'bench':>6}{'capt':>5}{'cvH':>5}{'trnet':>6}  chips left / used(v mean)")
for n, m in sorted(out["managers"].items(), key=lambda x: -x[1]["total"]):
    print(f"{n:9}{m['total']:>5}{m['transfers']:>4}{m['hit_pts']:>4}{m['ft_est_next']:>5}{m['ft_wasted_est']:>4}{m['bench_unused']:>6}{m['captain_total']:>5}{m['captain_v_haaland']:>5}{m['transfer_net']:>6}  {m['chips_left_set1']} {[(c, x['gw'], x['v_mean']) for c, x in m['chips_used'].items()]} {m['flagged']}")
