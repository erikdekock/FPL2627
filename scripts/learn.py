#!/usr/bin/env python3
"""The learning loop: pre-register before the deadline, evaluate after the gameweek, backtest rules.

  python3 scripts/learn.py prereg            # before LOCKED: forecast log, rule 21 vs 21b (shadow), warnings
  python3 scripts/learn.py eval [--gw N]     # after scores are final: per-decision outcome, model error, scoreboard
  python3 scripts/learn.py captain-backtest  # rule 21 vs 21b on every finished GW we have a pre-deadline xP file for

Definitions and thresholds: strategy/learning-loop.md. Nothing here changes a decision by itself:
21b is a shadow rule until the thresholds are met. Inputs are the daily snapshots and data/xp files only.
"""
import argparse, csv, glob, json, os, re, statistics as st
from collections import Counter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODEL_VERSION = "xp-1.0"      # bump in data/model_versions.csv when xp_model.py changes a computed number
BAND = 1.0                    # rule 21b tie band (xP); a parameter under test, see captain-backtest
ME, JASON = "6756883", "6913443"
P = lambda *a: os.path.join(ROOT, *a)


def snaps():
    return sorted(glob.glob(P("data/snapshots/fpl_*.json")))

def stamp(f):
    return re.search(r"fpl_(.+)Z\.json", f).group(1)   # 2026-11-27T065931

def load(f):
    return json.load(open(f))

def xp_file(gw):
    c = sorted(glob.glob(P(f"data/xp/xp_gw{gw:02d}-*.csv")), key=os.path.getmtime)
    return c[-1] if c else None

def read_xp(gw):
    f = xp_file(gw)
    if not f: return {}, None
    return {int(r["id"]): r for r in csv.DictReader(open(f))}, os.path.basename(f)

def europe_clubs(kick):
    """Clubs with a European match within 3 days before their PL kickoff. kick: {club: 'YYYY-MM-DD'}."""
    out = {}
    f = P("data/europe_calendar.csv")
    if not os.path.exists(f): return out
    import datetime as dt
    for r in csv.DictReader(open(f)):
        k = kick.get(r["club"])
        if not k: continue
        d = (dt.date.fromisoformat(k[:10]) - dt.date.fromisoformat(r["date"])).days
        if 0 <= d <= 3: out[r["club"]] = f"{r['competition']} {r['date']} ({d}d before)"
    return out

def rule21(xi, xp):
    return max(xi, key=lambda i: xp[i])

def rule21b(xi, xp, pos, team, pen, europe=(), rival_cap=None, band=BAND):
    """Tie band + tie-break (strategy/learning-loop.md). Returns (pick, reason, band_ids).
    P(>=10) is not built yet (phase 2), so the order starts at 'attacker, penalty taker'."""
    L = rule21(xi, xp)
    inband = [i for i in xi if xp[L] - xp[i] <= band and pos[i] != "GK"] or [L]
    clubs = Counter(team[i] for i in xi)
    def key(i):
        demoted = clubs[team[i]] >= 3 or team[i] in europe
        return (demoted, pos[i] == "DEF", pen.get(i) != 1, i == rival_cap, -xp[i])
    pick = min(inband, key=key)
    k = key(pick)
    why = "top xP, alone in band" if len(inband) == 1 else (
        "band of %d; %s" % (len(inband), ", ".join(x for x, on in [
            ("not demoted (club stack/Europe)", not k[0]), ("attacker", not k[1]), ("penalties", not k[2]),
            ("not the leader's captain", not k[3])] if on)))
    return pick, why, inband

# ---------------------------------------------------------------- prereg
def prereg(a):
    s = load(snaps()[-1]); b = s["bootstrap"]
    E = {e["id"]: e for e in b["elements"]}; T = {t["id"]: t["short_name"] for t in b["teams"]}
    gw = next(e["id"] for e in b["events"] if e["is_next"])
    X, xf = read_xp(gw)
    if not X: raise SystemExit(f"no data/xp/xp_gw{gw:02d}-*.csv; run scripts/xp_model.py first")
    col = f"xp_gw{gw}"
    xp = {i: float(r[col]) for i, r in X.items()}
    pos = {i: r["pos"] for i, r in X.items()}; team = {i: r["team"] for i, r in X.items()}
    pen = {i: E[i].get("penalties_order") for i in X if i in E}
    kick = {}
    for f in s["fixtures"]:
        if f["event"] == gw:
            for t in (f["team_h"], f["team_a"]): kick.setdefault(T[t], f["kickoff_time"])
    eur = europe_clubs(kick)
    squad = [p["element"] for p in s["picks"]["picks"]]
    # forecast log: our 15 + rivals' players + top 100 by xP
    keep = set(squad) | {p["element"] for r in s["rivals"].values() for p in r["picks"]["picks"]}
    keep |= set(sorted(xp, key=lambda i: -xp[i])[:100])
    os.makedirs(P("data/forecasts"), exist_ok=True)
    out = P(f"data/forecasts/gw{gw:02d}.csv")
    cols = ["gw", "id", "name", "team", "pos", "model_version", "xp_file", "snapshot", "tag", "p_start", "xmins", "xp",
            "ep_next", "ours", "europe_flag", "actual_points", "actual_minutes"]
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(cols)
        for i in sorted(keep & set(X), key=lambda i: -xp[i]):
            r = X[i]
            w.writerow([gw, i, r["name"], r["team"], r["pos"], MODEL_VERSION, xf, os.path.basename(snaps()[-1]), r["tag"],
                        r["p_start"], r["xmins"], xp[i], r.get("ep_next", ""), int(i in squad), int(r["team"] in eur), "", ""])
    # best XI by the model, minutes gate applied, then both captain rules
    ok = [i for i in squad if X[i]["tag"] in ("nailed", "likely") and E[i]["status"] not in ("s", "i", "u", "n")]
    by = {p: sorted([i for i in ok if pos[i] == p], key=lambda i: -xp[i]) for p in ("GK", "DEF", "MID", "FWD")}
    best = None
    for d in range(3, 6):
        for m in range(2, 6):
            f = 10 - d - m
            if not 1 <= f <= 3 or len(by["DEF"]) < d or len(by["MID"]) < m or len(by["FWD"]) < f or not by["GK"]: continue
            xi = by["GK"][:1] + by["DEF"][:d] + by["MID"][:m] + by["FWD"][:f]
            t = sum(xp[i] for i in xi)
            if not best or t > best[0]: best = (t, xi, f"{d}-{m}-{f}")
    if not best: raise SystemExit("no legal XI passes the minutes gate: transfer or bench decision needed")
    tot, xi, form = best
    jc = next((p["element"] for p in s["rivals"][JASON]["picks"]["picks"] if p["is_captain"]), None)
    c21 = rule21(xi, xp); c21b, why, band = rule21b(xi, xp, pos, team, pen, eur, jc)
    clubs = Counter(team[i] for i in xi)
    n = lambda i: X[i]["name"]
    L = [f"### Pre-registration (auto) GW{gw} · model {MODEL_VERSION} · {xf} · snapshot {stamp(snaps()[-1])}Z",
         f"- Model XI ({form}, {tot:.1f} xP, minutes gate applied): " + ", ".join(f"{n(i)} {xp[i]:.2f}" for i in xi),
         "- Out of the gate: " + (", ".join(f"{n(i)} ({E[i]['status']}/{X[i]['tag']}: {E[i]['news'] or 'no news'})" for i in squad if i not in ok) or "nobody"),
         f"- Captain rule 21 (highest xP): **{n(c21)}** {xp[c21]:.2f}",
         f"- Captain rule 21b (shadow, band {BAND}): **{n(c21b)}** {xp[c21b]:.2f} — {why}. Band: " + ", ".join(f"{n(i)} {xp[i]:.2f}" for i in sorted(band, key=lambda i: -xp[i])),
         "- Warnings: " + ("; ".join(
             [f"edge under the band ({xp[c21] - sorted((xp[i] for i in xi), reverse=True)[1]:.2f} xP to the next candidate)"] * (len(band) > 1)
             + [f"club stack {c} x{k}" for c, k in clubs.items() if k >= 3]
             + [f"Europe within 3 days: {c} ({v})" for c, v in eur.items() if c in clubs]
             + [f"rule-21 captain is a {pos[c21]}"] * (pos[c21] in ("DEF", "GK"))) or "none"),
         f"- Forecast log written: data/forecasts/gw{gw:02d}.csv ({len(keep & set(X))} players)."]
    print("\n".join(L))

# ---------------------------------------------------------------- eval
def best_xi_points(squad, pts, pos):
    by = {p: sorted([i for i in squad if pos[i] == p], key=lambda i: -pts[i]) for p in ("GK", "DEF", "MID", "FWD")}
    best = 0
    for d in range(3, 6):
        for m in range(2, 6):
            f = 10 - d - m
            if 1 <= f <= 3:
                best = max(best, sum(pts[i] for i in by["GK"][:1] + by["DEF"][:d] + by["MID"][:m] + by["FWD"][:f]))
    return best

def evaluate(a):
    post = None
    for f in reversed(snaps()):
        s = load(f); cur = next((e for e in s["bootstrap"]["events"] if e["is_current"]), None)
        if cur and (a.gw is None or cur["id"] == a.gw) and cur["finished"] and cur["data_checked"]:
            post = (f, s, cur); break
        if a.gw and cur and cur["id"] < a.gw: break
    if not post: raise SystemExit("no snapshot with a finished, data-checked gameweek" + (f" {a.gw}" if a.gw else ""))
    f, s, cur = post; gw = cur["id"]; b = s["bootstrap"]
    E = {e["id"]: e for e in b["elements"]}; T = {t["id"]: t["short_name"] for t in b["teams"]}
    pts = {i: e["event_points"] for i, e in E.items()}; posn = {i: ["", "GK", "DEF", "MID", "FWD"][e["element_type"]] for i, e in E.items()}
    team = {i: T[e["team"]] for i, e in E.items()}
    dl = cur["deadline_time"].replace(":", "").replace("-", "")[:15]
    pre_f = [x for x in snaps() if stamp(x).replace("-", "") < dl]
    pre = load(pre_f[-1]) if pre_f else None
    X, xf = read_xp(gw); col = f"xp_gw{gw}"
    xp = {i: float(r[col]) for i, r in X.items()}
    ep = {e["id"]: float(e["ep_next"] or 0) for e in pre["bootstrap"]["elements"]} if pre else {}
    pk = s["picks"]; picks = pk["picks"]; squad = [p["element"] for p in picks]
    xi = [p["element"] for p in picks if p["multiplier"] > 0]; cap = next(p["element"] for p in picks if p["is_captain"])
    vice = next(p["element"] for p in picks if p["is_vice_captain"])
    raw = sum(pts[i] for i in xi); bx = best_xi_points(squad, pts, posn); bestcap = max(xi, key=lambda i: pts[i])
    h = pk["entry_history"]
    riv = []
    for rid, r in s["rivals"].items():
        c = next(p["element"] for p in r["picks"]["picks"] if p["is_captain"]); rh = r["picks"]["entry_history"]
        riv.append((rid, rh["points"], rh["total_points"], c, r["picks"]["active_chip"], rh["event_transfers"], rh["event_transfers_cost"], rh["points_on_bench"]))
    league = [h["points"]] + [x[1] for x in riv if x[0] != ME]
    jc = next((x[3] for x in riv if x[0] == JASON), None)
    # shadow rules on the XI we actually played
    pen = {i: (pre["bootstrap"]["elements"] and next((e.get("penalties_order") for e in pre["bootstrap"]["elements"] if e["id"] == i), None)) for i in xi} if pre else {}
    sh = None
    if all(i in xp for i in xi):
        kick = {}
        for fx in s["fixtures"]:
            if fx["event"] == gw:
                for t in (fx["team_h"], fx["team_a"]): kick.setdefault(T[t], fx["kickoff_time"])
        pjc = next((p["element"] for p in pre["rivals"][JASON]["picks"]["picks"] if p["is_captain"]), None) if pre else None
        c21 = rule21(xi, xp); c21b, why, _ = rule21b(xi, xp, posn, team, pen, europe_clubs(kick), pjc)
        sh = {"rule21": E[c21]["web_name"], "rule21_pts": pts[c21], "rule21b": E[c21b]["web_name"], "rule21b_pts": pts[c21b], "why": why}
    # model error
    def err(ids, fc):
        v = [(fc[i] - pts[i]) for i in ids if i in fc]
        return (round(st.mean(abs(x) for x in v), 2), round(st.mean(v), 2), len(v)) if v else (None, None, 0)
    top = [i for i in xp if xp[i] >= 3 and i in pts]
    comp = {p: err([i for i in top if posn[i] == p], xp) for p in ("GK", "DEF", "MID", "FWD")}
    club_bias = sorted(((round(st.mean(xp[i] - pts[i] for i in top if team[i] == c), 2), c) for c in set(team[i] for i in top)
                        if sum(1 for i in top if team[i] == c) >= 4), reverse=True)
    res = {
        "gw": gw, "snapshot": os.path.basename(f), "xp_file": xf, "model_version": MODEL_VERSION,
        "points": h["points"], "average": cur["average_entry_score"], "league_mean": round(st.mean(league), 1),
        "gw_rank": h["rank"], "overall_rank": h["overall_rank"], "bench_points": h["points_on_bench"],
        "xi_raw": raw, "xi_best_possible": bx, "xi_left": bx - raw,
        "captain": E[cap]["web_name"], "captain_pts": pts[cap], "vice": E[vice]["web_name"], "vice_pts": pts[vice],
        "best_captain_in_xi": E[bestcap]["web_name"], "best_captain_pts": pts[bestcap], "captain_loss_vs_best": pts[bestcap] - pts[cap],
        "leader_captain": E[jc]["web_name"] if jc else None, "leader_captain_pts": pts.get(jc), "captain_vs_leader": pts[cap] - pts.get(jc, 0),
        "field_captain": E[cur["most_captained"]]["web_name"] if cur.get("most_captained") else None,
        "field_captain_pts": pts.get(cur.get("most_captained")), "shadow_captain": sh,
        "transfers": [(E[t["element_out"]]["web_name"], pts[t["element_out"]], E[t["element_in"]]["web_name"], pts[t["element_in"]])
                      for t in s["transfers"] if t["event"] == gw], "hit": h["event_transfers_cost"],
        "mae_model_own15": err(squad, xp)[0], "mae_ep_own15": err(squad, ep)[0],
        "mae_model_top": err(top, xp)[0], "mae_ep_top": err(top, ep)[0], "bias_model_top": err(top, xp)[1], "n_top": len(top),
        "by_position": comp, "club_bias_top3_over": club_bias[:3], "club_bias_top3_under": club_bias[-3:],
        "players": [{"name": E[i]["web_name"], "team": team[i], "pos": posn[i], "role": "C" if i == cap else "V" if i == vice else "XI" if i in xi else "bench",
                     "xp": xp.get(i), "ep_next": ep.get(i), "pts": pts[i], "miss": round(pts[i] - xp[i], 2) if i in xp else None} for i in squad],
        "rivals": [{"id": r[0], "pts": r[1], "total": r[2], "captain": E[r[3]]["web_name"], "captain_pts": pts[r[3]], "chip": r[4],
                    "transfers": r[5], "hit": r[6], "bench": r[7]} for r in sorted(riv, key=lambda r: -r[2])],
    }
    os.makedirs(P("data/eval"), exist_ok=True); json.dump(res, open(P(f"data/eval/gw{gw:02d}.json"), "w"), indent=1, ensure_ascii=False)
    # forecast log: fill actuals
    ff = P(f"data/forecasts/gw{gw:02d}.csv")
    if os.path.exists(ff):
        rows = list(csv.DictReader(open(ff)))
        for r in rows: r["actual_points"] = pts.get(int(r["id"]), "")
        with open(ff, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    # season scoreboard (one row per GW, rewritten idempotently)
    sb = P("data/eval/scoreboard.csv"); keys = ["gw", "points", "average", "league_mean", "xi_left", "bench_points", "captain", "captain_pts",
        "best_captain_pts", "captain_loss_vs_best", "captain_vs_leader", "rule21_pts", "rule21b_pts", "mae_model_top", "mae_ep_top", "bias_model_top", "model_version"]
    old = [r for r in csv.DictReader(open(sb))] if os.path.exists(sb) else []
    row = {k: res.get(k) for k in keys}; row["rule21_pts"] = sh and sh["rule21_pts"]; row["rule21b_pts"] = sh and sh["rule21b_pts"]
    old = [r for r in old if int(r["gw"]) != gw] + [row]
    with open(sb, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(sorted(old, key=lambda r: int(r["gw"])))
    dec = [r for r in csv.DictReader(open(P("data/decisions.csv"))) if r["gw"] == str(gw)]
    M = [f"# GW{gw} evaluation (auto) · model {MODEL_VERSION} · {xf} · scores from {os.path.basename(f)}", "",
         f"**{res['points']} pts** v average {res['average']} v league mean {res['league_mean']} · GW rank {res['gw_rank']:,} · OR {res['overall_rank']:,} · bench {res['bench_points']}", "",
         "## Decisions", "| Decision | What we did | Result | Against the alternative |", "|---|---|---|---|",
         f"| XI | {len(xi)} starters | {raw} raw | {bx} was possible from the 15: **{bx - raw} left** |",
         f"| Captain | {res['captain']} | {pts[cap]} (x2) | best in XI {res['best_captain_in_xi']} {pts[bestcap]}: **{pts[bestcap] - pts[cap]:+d} missed**; leader's C {res['leader_captain']} {res['leader_captain_pts']}: {res['captain_vs_leader']:+d}; field C {res['field_captain']} {res['field_captain_pts']} |"]
    if sh: M.append(f"| Captain rules (shadow) | rule 21 → {sh['rule21']} · rule 21b → {sh['rule21b']} ({sh['why']}) | {sh['rule21_pts']} v {sh['rule21b_pts']} | 21b minus 21: {sh['rule21b_pts'] - sh['rule21_pts']:+d} |")
    for o, po, i, pi in res["transfers"]: M.append(f"| Transfer | {o} → {i} | {i} {pi} v {o} {po} | this GW {pi - po:+d} (judge over the horizon, not one week) |")
    M += [f"| Bench | order as played | {res['bench_points']} on the bench | autosubs: {len(pk['automatic_subs'])} |", "",
          "## Decision log rows for this GW (process and outcome are graded in the review chat)", "| id | type | A | status | outcome |", "|---|---|---|---|---|"]
    M += [f"| {r['id']} | {r['type']} | {r['A'][:70]} | {r['status'][:30]} | {(r['outcome'] or 'open')[:110]} |" for r in dec]
    M += ["", "## Our 15: forecast v actual", "| Player | Role | xP | ep_next | Pts | Miss |", "|---|---|---|---|---|---|"]
    M += [f"| {p['name']} ({p['team']}) | {p['role']} | {p['xp']} | {p['ep_next']} | {p['pts']} | {p['miss']:+.1f} |" if p["miss"] is not None else f"| {p['name']} | {p['role']} | – | – | {p['pts']} | – |" for p in res["players"]]
    M += ["", "## Model check", f"- MAE on {res['n_top']} players with xP ≥ 3: model {res['mae_model_top']} v ep_next {res['mae_ep_top']}; bias {res['bias_model_top']:+} (positive = too optimistic).",
          f"- Our 15: model {res['mae_model_own15']} v ep_next {res['mae_ep_own15']}.",
          "- By position (MAE, bias, n): " + " · ".join(f"{p} {v[0]}/{v[1]:+}/{v[2]}" for p, v in comp.items() if v[2]),
          "- Clubs most over-forecast: " + ", ".join(f"{c} {v:+}" for v, c in club_bias[:3]) + " · most under-forecast: " + ", ".join(f"{c} {v:+}" for v, c in club_bias[-3:]),
          "", "## League", "| Manager | GW | Total | Captain | Chip | Transfers (hit) | Bench |", "|---|---|---|---|---|---|---|"]
    names = {x["entry"]: x["player_name"] for x in s["league"]["standings"]["results"]}
    M += [f"| {names.get(int(r['id']), r['id'])} | {r['pts']} | {r['total']} | {r['captain']} {r['captain_pts']} | {r['chip'] or '–'} | {r['transfers']} ({r['hit']}) | {r['bench']} |" for r in res["rivals"]]
    M += ["", "One week is one observation. Lessons go to strategy/lessons.md with their evidence count; rules and model parameters change only at the thresholds in strategy/learning-loop.md."]
    os.makedirs(P(f"docs/outputs/gw{gw:02d}"), exist_ok=True); open(P(f"docs/outputs/gw{gw:02d}/eval.md"), "w").write("\n".join(M) + "\n")
    print("\n".join(M[:14])); print(f"... written docs/outputs/gw{gw:02d}/eval.md, data/eval/gw{gw:02d}.json, data/eval/scoreboard.csv")

# ---------------------------------------------------------------- captain backtest
def captain_backtest(a):
    act = {}
    for r in csv.DictReader(open(P("data/audit/player_gw.csv"))):
        act[(int(r["gw"]), int(r["element"]))] = int(r["event_points"])
    rows = []
    for gw in range(1, 39):
        pf = P(f"data/history/picks/{ME}_{gw}.json"); X, xf = read_xp(gw)
        if not os.path.exists(pf) or not X or (gw, next(iter(X))) not in act and not any(k[0] == gw for k in act): continue
        picks = json.load(open(pf))["picks"]; xi = [p["element"] for p in picks if p["multiplier"] > 0]
        if any(i not in X for i in xi): continue
        xp = {i: float(X[i][f"xp_gw{gw}"]) for i in xi}; pos = {i: X[i]["pos"] for i in xi}; team = {i: X[i]["team"] for i in xi}
        pts = {i: act.get((gw, i), 0) for i in xi}; cap = next(p["element"] for p in picks if p["is_captain"])
        row = {"gw": gw, "actual": f"{X[cap]['name']} {pts[cap]}", "best": max(pts.values()), "r21": f"{X[rule21(xi, xp)]['name']} {pts[rule21(xi, xp)]}"}
        for band in (0.5, 1.0, 1.5):
            c, _, _ = rule21b(xi, xp, pos, team, {}, band=band); row[f"b{band}"] = f"{X[c]['name']} {pts[c]}"
        rows.append(row)
    if not rows: raise SystemExit("no gameweek with picks, a pre-deadline xP file and actual points")
    tot = lambda k: sum(int(r[k].split()[-1]) for r in rows)
    print("| GW | Played | Rule 21 | 21b band 0.5 | 21b band 1.0 | 21b band 1.5 | Best in XI |\n|---|---|---|---|---|---|---|")
    for r in rows: print(f"| {r['gw']} | {r['actual']} | {r['r21']} | {r['b0.5']} | {r['b1.0']} | {r['b1.5']} | {r['best']} |")
    print(f"| **Sum (n={len(rows)})** | {tot('actual')} | {tot('r21')} | {tot('b0.5')} | {tot('b1.0')} | {tot('b1.5')} | {sum(r['best'] for r in rows)} |")
    print("\nNo penalty or Europe data in this backtest (not in the historical xP files); n is far too small to decide. Sanity check only.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prereg"); e = sub.add_parser("eval"); e.add_argument("--gw", type=int); sub.add_parser("captain-backtest")
    a = ap.parse_args(); {"prereg": prereg, "eval": evaluate, "captain-backtest": captain_backtest}[a.cmd](a)
