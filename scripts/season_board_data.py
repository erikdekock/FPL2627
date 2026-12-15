#!/usr/bin/env python3
"""Export the Season tab of the Decide Board: plan up to the chip reset, first-half review, rival overview.

Usage: python scripts/season_board_data.py [--xp data/xp/xp_gwNN-MM.csv] [--out docs/dashboard/decide/season.json]

Reads the newest snapshot (league + every rival's history, chips and picks), data/gameweek_log.csv,
data/eval/scoreboard.csv, data/decisions.csv, the xP file, and the hand-written plan in
data/dashboard/season_plan.json (owned by the planning chat). Writes one JSON the page fetches.

Free transfers are not in the public API. They are estimated with one rule for every manager, the rule
that reproduces our verified count (3 FT in GW16): +1 per gameweek from GW2, cap 5, transfers made
reduce it (not below 0), a Wildcard or Free Hit week sets the next gameweek to 1.
"""
import argparse, csv, glob, json, os
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ME = "6756883"
NAMES = {ME: "Erik", "6913443": "Jason", "41757": "Alex", "888210": "Thomas", "8205933": "Richard", "2826110": "Billy",
         "6376934": "Kelvin", "2107617": "Lawrence", "2171229": "Robert", "1218083": "R.W."}
CHIPS = {"wildcard": "WC", "freehit": "FH", "bboost": "BB", "3xc": "TC"}
SET1_LAST = 19

ap = argparse.ArgumentParser(); ap.add_argument("--xp"); ap.add_argument("--out"); a = ap.parse_args()
snapf = sorted(glob.glob(os.path.join(ROOT, "data/snapshots/fpl_*.json")))[-1]; s = json.load(open(snapf))
b = s["bootstrap"]; els = {e["id"]: e for e in b["elements"]}; T = {t["id"]: t["short_name"] for t in b["teams"]}
nxt = next(e for e in b["events"] if e["is_next"]); GW = nxt["id"]
xpf = a.xp or sorted(glob.glob(os.path.join(ROOT, "data/xp/xp_gw*.csv")), key=os.path.getmtime)[-1]
xrows = list(csv.DictReader(open(xpf))); gws = sorted(int(k[5:]) for k in xrows[0] if k.startswith("xp_gw"))
XP = {int(r["id"]): r for r in xrows}
def xp(i, g):
    try: return float(XP[i][f"xp_gw{g}"])
    except (KeyError, ValueError): return 0.0
POS = {e["id"]: {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}[e["element_type"]] for e in b["elements"]}

def best_xi(ids, g):
    by = {"GK": [], "DEF": [], "MID": [], "FWD": []}
    for i in ids: by[POS[i]].append(i)
    for p in by: by[p].sort(key=lambda i: -xp(i, g))
    bt = -1
    for d in range(3, 6):
        for m in range(2, 6):
            f = 10 - d - m
            if f < 1 or f > 3: continue
            xi = by["GK"][:1] + by["DEF"][:d] + by["MID"][:m] + by["FWD"][:f]
            t = sum(xp(i, g) for i in xi) + max(xp(i, g) for i in xi)
            bt = max(bt, t)
    return bt

def ft_estimate(hist, chips):
    wc = {c["event"] for c in chips if c["name"] == "wildcard"}; fh = {c["event"] for c in chips if c["name"] == "freehit"}
    ft = 1
    for r in hist:
        g = r["event"]
        if g < 2: continue
        if g in wc or g in fh: ft = 1
        else: ft = min(5, max(0, ft - r["event_transfers"]) + 1)
    return ft

entries = {ME: {"history": s["history"], "picks": s["picks"]}}
entries.update({k: v for k, v in s["rivals"].items() if k in NAMES})
my_ids = {p["element"] for p in s["picks"]["picks"]}
plan_gws = [g for g in gws if g <= SET1_LAST]

LIVE = {str(x["entry"]): x for x in s["league"]["standings"]["results"]}  # league table includes live points of a GW in play
rivals, series = [], {}
for rid, r in entries.items():
    h = r["history"]["current"]; chips = r["history"]["chips"]; pk = r["picks"]
    ids = [p["element"] for p in pk["picks"]]
    cap = next((p["element"] for p in pk["picks"] if p["is_captain"]), None)
    used = [CHIPS.get(c["name"], c["name"]) for c in chips if c["event"] <= SET1_LAST]
    flagged = [els[i]["web_name"] + (f" ({els[i]['chance_of_playing_next_round']}%)" if els[i]["chance_of_playing_next_round"] is not None else f" ({els[i]['status']})")
               for i in ids if els[i]["status"] != "a"]
    rivals.append({
        "id": int(rid), "name": NAMES[rid], "total": LIVE.get(rid, {}).get("total", h[-1]["total_points"]), "last": LIVE.get(rid, {}).get("event_total", h[-1]["points"]),
        "ft": ft_estimate(h, chips), "chips_left": [x for x in ["WC", "FH", "TC", "BB"] if x not in used],
        "chips_used": [{"chip": CHIPS.get(c["name"], c["name"]), "gw": c["event"],
                        "pts": next((x["points"] for x in h if x["event"] == c["event"]), None)} for c in chips],
        "value": h[-1]["value"] / 10, "bank": h[-1]["bank"] / 10,
        "transfers": sum(x["event_transfers"] for x in h), "hits": sum(x["event_transfers_cost"] for x in h),
        "bench": sum(x["points_on_bench"] for x in h), "or": h[-1]["overall_rank"],
        "captain": els[cap]["web_name"] if cap else None,
        "overlap": len(my_ids & set(ids)) if rid != ME else 15,
        "flagged": flagged,
        "proj": {str(g): round(best_xi(ids, g), 1) for g in plan_gws},
        "squad": [els[i]["web_name"] for i in ids],
    })
    series[NAMES[rid]] = [[x["event"], x["points"], x["total_points"], x["points_on_bench"], x["event_transfers_cost"]] for x in h]
rivals.sort(key=lambda r: -r["total"])

# league position per GW and the gap to the leader of that GW
maxgw = max(len(v) for v in series.values())
pos = []
for k in range(maxgw):
    tot = {n: v[k][2] for n, v in series.items() if len(v) > k}
    order = sorted(tot, key=lambda n: -tot[n]); lead = tot[order[0]]
    mean = sum(v[k][1] for v in series.values() if len(v) > k) / len(tot)
    pos.append({"gw": series["Erik"][k][0], "rank": order.index("Erik") + 1, "gap_lead": tot["Erik"] - lead,
                "gap_jason": tot["Erik"] - tot["Jason"], "leader": order[0], "mean": round(mean, 1),
                "pts": series["Erik"][k][1], "jason": series["Jason"][k][1]})

log = list(csv.DictReader(open(os.path.join(ROOT, "data/gameweek_log.csv"))))
gwlog = [{"gw": int(r["gw"]), "pts": int(r["gw_points"] or 0), "avg": int(r["gw_average"] or 0), "cap": r["captain"],
          "fcap": r["field_captain"], "fcap_pts": r["field_captain_pts"], "chip": r["chip"], "hit": int(r["hit_points"] or 0),
          "out": r["transfers_out"], "in": r["transfers_in"], "lesson": r["lesson"]} for r in log]
dec = list(csv.DictReader(open(os.path.join(ROOT, "data/decisions.csv"))))
grades = Counter((d["process_grade"].split(" ")[0].rstrip(":;,") or "open", d["outcome_grade"].split(" ")[0].rstrip(":;,") or "open") for d in dec)
score = list(csv.DictReader(open(os.path.join(ROOT, "data/eval/scoreboard.csv")))) if os.path.exists(os.path.join(ROOT, "data/eval/scoreboard.csv")) else []

planf = os.path.join(ROOT, "data/dashboard/season_plan.json")
plan = json.load(open(planf)) if os.path.exists(planf) else {}
# scenario simulations from the planning chat (data/plan/), shown as a table on the Season tab
scen = []
sef = os.path.join(ROOT, "data/plan/scenario_eval.json")
if os.path.exists(sef):
    se = json.load(open(sef))
    for k, v in se["plans"].items():
        f = os.path.join(ROOT, "data/plan/scenarios", k + ".json")
        wk = json.load(open(f))["weeks"] if os.path.exists(f) else []
        scen.append({"key": k, "mean": v["mean"], "p10": v["p10"], "p90": v["p90"], "v": v.get("v", {}),
                     "weeks": [{"gw": w["gw"], "moves": w.get("moves", []), "hits": w.get("hits", 0), "captain": w.get("captain"), "tc": w.get("tc", False)} for w in wk]})
    scen.sort(key=lambda x: -x["mean"])
ev = {e["id"]: e for e in b["events"]}
cal = [{"gw": g, "deadline": ev[g]["deadline_time"]} for g in range(GW, min(GW + 5, 39)) if g in ev]

live = any(LIVE.get(k, {}).get("total") not in (None, v["history"]["current"][-1]["total_points"]) for k, v in entries.items())
out = {"meta": {"live": live, "snapshot": os.path.basename(snapf), "xp_file": os.path.basename(xpf), "gw": GW, "set1_last": SET1_LAST,
                "ft_rule": "estimate: +1 per GW from GW2, cap 5, transfers reduce it, a WC or FH week sets the next GW to 1 (reproduces our verified 1 in GW8, GW10, GW14 and 3 in GW16)"},
       "calendar": cal, "rivals": rivals, "series": pos, "log": gwlog, "grades": [[k[0], k[1], v] for k, v in grades.items()],
       "scoreboard": score, "plan": plan, "scenarios": scen}
dst = a.out or os.path.join(ROOT, "docs/dashboard/decide/season.json")
json.dump(out, open(dst, "w"), separators=(",", ":"), ensure_ascii=False)
print(f"{dst}: {len(rivals)} managers, GW1-{maxgw}, plan {'yes' if plan else 'none'}, snapshot {os.path.basename(snapf)}")
