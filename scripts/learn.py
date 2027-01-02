#!/usr/bin/env python3
"""The learning loop: pre-register before the deadline, evaluate after the gameweek, backtest rules.

  python3 scripts/learn.py prereg            # before LOCKED: forecast log, rule 21 vs 21b (shadow), warnings
  python3 scripts/learn.py prereg --plan "Isak>Calvert-Lewin" "Hall:NEW>Silva:BOU"   # the same on the squad after planned transfers
  python3 scripts/learn.py eval [--gw N]     # after scores are final: per-decision outcome, model error, scoreboard
  python3 scripts/learn.py captain-backtest  # rule 21 vs 21b on every finished GW we have a pre-deadline xP file for
  python3 scripts/learn.py due               # for the scheduled task: which step is due now, and is a fresh snapshot needed (reads only)

Definitions and thresholds: strategy/learning-loop.md. Nothing here changes a decision by itself:
21b is a shadow rule until the thresholds are met. Inputs are the daily snapshots and data/xp files only.
"""
import argparse, csv, glob, json, os, re, sys, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from datetime import datetime, timedelta, timezone

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODEL_VERSION = "xp-1.1"      # bump in data/model_versions.csv when xp_model.py changes a computed number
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
    if os.environ.get("XP_FILE"): return os.environ["XP_FILE"]   # research runs on a file outside data/ (use with prereg --dry)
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
        if not k or r["competition"] == "League Cup": continue   # the calendar also holds the League Cup (situation.py)
        d = (dt.date.fromisoformat(k[:10]) - dt.date.fromisoformat(r["date"])).days
        if 0 <= d <= 3: out[r["club"]] = f"{r['competition']} {r['date']} ({d}d before)"
    return out

MATCH_BAND, MATCH_GAP = 0.5, 0.10   # shadow line-up check: level players, and how much likelier the other club is to win

def club_odds(snapshot, gw):
    """Model chance that each club wins its match(es) in gw (fixtures averaged): {club: chance}."""
    import math, xp_model as M
    s = load(snapshot); b, fx = s["bootstrap"], s["fixtures"]
    T = {t["id"]: t["short_name"] for t in b["teams"]}
    lam = M.fixture_lambdas(fx, *M.team_strengths(b, fx), [gw])
    pois = lambda k, m: math.exp(-m) * m ** k / math.factorial(k)
    win = lambda f, a: sum(pois(i, f) * pois(j, a) for i in range(1, 11) for j in range(i))
    return {T[t]: st.mean(win(x[2], x[3]) for x in g[gw]) for t, g in lam.items() if g.get(gw)}

def match_check(xi, bench, xp, pos, team, win):
    """Shadow line-up check (28 Dec 2026): when a bench player is level with a starter (under MATCH_BAND) and his club is
    clearly likelier to win its match, start him. Outfield only. Returns the swaps [(in, out)]."""
    xi, bench = list(xi), [i for i in bench if pos[i] != "GK"]
    lim = {"DEF": (3, 5), "MID": (2, 5), "FWD": (1, 3)}; swaps = []
    while True:
        c = []
        for i in bench:
            for o in xi:
                gap = win.get(team[i], 0) - win.get(team[o], 0)
                if pos[o] == "GK" or xp[o] - xp[i] >= MATCH_BAND or gap < MATCH_GAP: continue
                n = Counter(pos[k] for k in xi); n[pos[o]] -= 1; n[pos[i]] += 1
                if all(a <= n[p] <= b for p, (a, b) in lim.items()): c.append((gap, xp[i] - xp[o], i, o))
        if not c: return swaps
        _, _, i, o = max(c); xi[xi.index(o)] = i; bench.remove(i); swaps.append((i, o))

def realistic(x):
    """What a forecast of x expected points has really returned on average (data/eval/calibration.json, xp_line)."""
    recal("p_ge10", 0); a, b = (_CAL or {}).get("xp_line", (0.0, 1.0))
    return a + b * x

def rule21(xi, xp):
    return max(xi, key=lambda i: xp[i])

def rule21b(xi, xp, pos, team, pen, europe=(), rival_cap=None, band=BAND, haul=None):
    """Tie band + tie-break (strategy/learning-loop.md). Returns (pick, reason, band_ids).
    Inside the band, filter step by step; the steps that narrowed the field are the reason."""
    L = rule21(xi, xp)
    pool = [i for i in xi if xp[L] - xp[i] <= band and pos[i] != "GK"] or [L]
    inband = list(pool)
    if len(pool) == 1: return L, "top xP, alone in the band", inband
    clubs = Counter(team[i] for i in xi)
    steps = [("no club stack, no Europe within 3 days", lambda i: not (clubs[team[i]] >= 3 or team[i] in europe))]
    if haul: steps.append(("highest P(>=10), within 3 points counts as level", lambda i: haul.get(i, 0) >= max(haul.get(j, 0) for j in pool) - 0.03))
    steps += [("attacker over defender", lambda i: pos[i] != "DEF"), ("first penalty taker", lambda i: pen.get(i) == 1),
              ("not the leader's captain", lambda i: i != rival_cap)]
    why = []
    for name, ok in steps:
        keep = [i for i in pool if ok(i)]
        if keep and len(keep) < len(pool): pool = keep; why.append(name)
        if len(pool) == 1: break
    pick = max(pool, key=lambda i: xp[i])
    return pick, "band of %d; decided by: %s" % (len(inband), " > ".join(why) if why else "xP"), inband

_CAL = None
def recal(kind, p):
    """Simulated probability -> observed frequency (data/eval/calibration.json, refitted by `learn.py calibration`)."""
    global _CAL
    if _CAL is None:
        f = P("data/eval/calibration.json"); _CAL = json.load(open(f)) if os.path.exists(f) else {}
    for hi, v, _ in _CAL.get(kind, []):
        if float(p) < hi: return v
    return float(p)

def sim_next(snapshot, keep=None, horizon=1):
    import sim_points
    rows, _ = sim_points.simulate(snapshot, horizon=horizon, keep=keep)
    return {(r["gw"], r["id"]): r for r in rows}

def opp_of(s, T, gw):
    o = {}
    for f in s["fixtures"]:
        if f["event"] == gw: o[T[f["team_h"]]] = T[f["team_a"]]; o[T[f["team_a"]]] = T[f["team_h"]]
    return o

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
    planned = []
    for mv in getattr(a, "plan", None) or []:      # display-only: describe the squad after transfers that are planned or just made
        o, i = [x.strip() for x in mv.split(">")]
        def find(q, pool):
            nm, _, tm = q.partition(":")
            hit = [k for k in pool if k in X and X[k]["name"] == nm and (not tm or X[k]["team"] == tm.upper())]
            if not hit: raise SystemExit(f"--plan {mv}: '{q}' not found (the player sold must be in our squad, the player bought in the xP file and not in the squad)")
            if len(hit) > 1: raise SystemExit(f"--plan {mv}: '{q}' matches {len(hit)} players; write Name:CLUB (" + ", ".join(f"{X[k]['name']}:{X[k]['team']}" for k in hit[:6]) + ")")
            return hit[0]
        oid = find(o, squad); iid = find(i, [k for k in X if k not in squad])
        if X[oid]["pos"] != X[iid]["pos"]: raise SystemExit(f"--plan {mv}: {X[oid]['pos']} out, {X[iid]['pos']} in")
        squad[squad.index(oid)] = iid; planned.append(f"{X[oid]['name']} -> {X[iid]['name']}")
    # forecast log: our 15 + rivals' players + top 100 by xP
    keep = set(squad) | {p["element"] for r in s["rivals"].values() for p in r["picks"]["picks"]}
    keep |= set(sorted(xp, key=lambda i: -xp[i])[:100])
    S = sim_next(snaps()[-1], keep=keep)
    sim = lambda i, k, d="": S.get((gw, i), {}).get(k, d)
    os.makedirs(P("data/forecasts"), exist_ok=True)
    out = "/dev/null" if getattr(a, "dry", False) else P(f"data/forecasts/gw{gw:02d}.csv")
    cols = ["gw", "id", "name", "team", "pos", "model_version", "xp_file", "snapshot", "tag", "p_start", "xmins", "xp",
            "p10", "p50", "p90", "p_ge10", "p_le2", "p_cs", "ep_next", "ours", "europe_flag", "actual_points", "actual_minutes"]
    with open(out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(cols)
        for i in sorted(keep & set(X), key=lambda i: -xp[i]):
            r = X[i]
            w.writerow([gw, i, r["name"], r["team"], r["pos"], MODEL_VERSION, xf, os.path.basename(snaps()[-1]), r["tag"],
                        r["p_start"], r["xmins"], xp[i], sim(i, "p10"), sim(i, "p50"), sim(i, "p90"), sim(i, "p_ge10"), sim(i, "p_le2"), sim(i, "p_cs"), r.get("ep_next", ""), int(i in squad), int(r["team"] in eur), "", ""])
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
    c21 = rule21(xi, xp); c21b, why, band = rule21b(xi, xp, pos, team, pen, eur, jc)   # haul chance is display-only: it does not separate top candidates (docs/audits/calibration.md)
    clubs = Counter(team[i] for i in xi)
    n = lambda i: X[i]["name"]
    win = club_odds(snaps()[-1], gw)
    sw = match_check(xi, [i for i in ok if i not in xi], xp, pos, team, win)
    L = [f"### Pre-registration (auto) GW{gw} · model {MODEL_VERSION} · {xf} · snapshot {stamp(snaps()[-1])}Z" + (f" · squad after planned transfers: {', '.join(planned)}" if planned else ""),
         f"- Model XI ({form}, {tot:.1f} xP, minutes gate applied): " + ", ".join(f"{n(i)} {xp[i]:.2f}" for i in xi),
         "- Out of the gate: " + (", ".join(f"{n(i)} ({E[i]['status']}/{X[i]['tag']}: {E[i]['news'] or 'no news'})" for i in squad if i not in ok) or "nobody"),
         f"- Captain rule 21 (highest xP): **{n(c21)}** {xp[c21]:.2f}",
         f"- Captain rule 21b (shadow, band {BAND}): **{n(c21b)}** {xp[c21b]:.2f} — {why}. Band: " + ", ".join(f"{n(i)} {xp[i]:.1f} (range {sim(i,'p10','?')}-{sim(i,'p90','?')}, haul chance {recal('p_ge10', sim(i,'p_ge10',0)):.0%}, blank chance {recal('p_le2', sim(i,'p_le2',0)):.0%})" for i in sorted(band, key=lambda i: -xp[i])),
         "- Match check (shadow, not binding): " + ("; ".join(f"{n(i)} ({team[i]} win {win[team[i]]:.0%}, {xp[i]:.2f}) for {n(o)} ({team[o]} win {win[team[o]]:.0%}, {xp[o]:.2f})" for i, o in sw) or "no swap") + ". Starters whose club is the likelier winner: " + str(sum(win.get(team[i], 0) > win.get(opp_of(s, T, gw).get(team[i], ""), 0) for i in xi)) + " of 11",
         f"- Realistic total: this XI is forecast at {tot:.1f}; players with such forecasts have really returned about {sum(realistic(xp[i]) for i in xi):.0f}, before the captain is doubled",
         "- Warnings: " + ("; ".join(
             [f"edge under the band ({xp[c21] - sorted((xp[i] for i in xi), reverse=True)[1]:.2f} xP to the next candidate)"] * (len(band) > 1)
             + [f"club stack {c} x{k}" for c, k in clubs.items() if k >= 3]
             + [f"Europe within 3 days: {c} ({v})" for c, v in eur.items() if c in clubs]
             + [f"rule-21 captain is a {pos[c21]}"] * (pos[c21] in ("DEF", "GK"))) or "none"),
         "- Dry run: no forecast log written." if getattr(a, "dry", False) else f"- Forecast log written: data/forecasts/gw{gw:02d}.csv ({len(keep & set(X))} players)."]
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
        fl = P(f"data/forecasts/gw{gw:02d}.csv"); haul = None
        if os.path.exists(fl):
            hr = {int(r["id"]): r for r in csv.DictReader(open(fl))}
            if all(i in hr and hr[i].get("p_ge10") not in (None, "") for i in xi): haul = {i: float(hr[i]["p_ge10"]) for i in xi}
        c21 = rule21(xi, xp); c21b, why, _ = rule21b(xi, xp, posn, team, pen, europe_clubs(kick), pjc)
        sh = {"rule21": E[c21]["web_name"], "rule21_pts": pts[c21], "rule21b": E[c21b]["web_name"], "rule21b_pts": pts[c21b], "why": why}
    mc = None    # shadow line-up check on the XI we saved (before automatic substitutions)
    if pre and all(i in xp for i in squad):
        off = {x["element_in"]: x["element_out"] for x in pk["automatic_subs"]}
        saved = [off.get(i, i) for i in xi] if len(xi) == 11 else []
        ok = [i for i in squad if i not in saved and X[i]["tag"] in ("nailed", "likely")]
        if saved:
            sw = match_check(saved, ok, xp, posn, team, club_odds(pre_f[-1], gw))
            mc = {"swaps": [(E[i]["web_name"], pts[i], E[o]["web_name"], pts[o]) for i, o in sw], "delta": sum(pts[i] - pts[o] for i, o in sw)}
    # model error
    def err(ids, fc):
        v = [(fc[i] - pts[i]) for i in ids if i in fc]
        return (round(st.mean(abs(x) for x in v), 2), round(st.mean(v), 2), len(v)) if v else (None, None, 0)
    top = [i for i in xp if xp[i] >= 3 and i in pts]
    comp = {p: err([i for i in top if posn[i] == p], xp) for p in ("GK", "DEF", "MID", "FWD")}
    club_bias = sorted(((round(st.mean(xp[i] - pts[i] for i in top if team[i] == c), 2), c) for c in set(team[i] for i in top)
                        if sum(1 for i in top if team[i] == c) >= 4), reverse=True)
    fl0 = P(f"data/forecasts/gw{gw:02d}.csv"); ver = MODEL_VERSION    # the version that made the forecast, not today's
    if os.path.exists(fl0): ver = next((r.get("model_version") for r in csv.DictReader(open(fl0))), None) or ver
    res = {
        "gw": gw, "snapshot": os.path.basename(f), "xp_file": xf, "model_version": ver,
        "points": h["points"], "average": cur["average_entry_score"], "league_mean": round(st.mean(league), 1),
        "gw_rank": h["rank"], "overall_rank": h["overall_rank"], "bench_points": h["points_on_bench"],
        "xi_raw": raw, "xi_best_possible": bx, "xi_left": bx - raw,
        "captain": E[cap]["web_name"], "captain_pts": pts[cap], "vice": E[vice]["web_name"], "vice_pts": pts[vice],
        "best_captain_in_xi": E[bestcap]["web_name"], "best_captain_pts": pts[bestcap], "captain_loss_vs_best": pts[bestcap] - pts[cap],
        "leader_captain": E[jc]["web_name"] if jc else None, "leader_captain_pts": pts.get(jc), "captain_vs_leader": pts[cap] - pts.get(jc, 0),
        "field_captain": E[cur["most_captained"]]["web_name"] if cur.get("most_captained") else None,
        "field_captain_pts": pts.get(cur.get("most_captained")), "shadow_captain": sh,
        "transfers": [(E[t["element_out"]]["web_name"], pts[t["element_out"]], E[t["element_in"]]["web_name"], pts[t["element_in"]])
                      for t in s["transfers"] if t["event"] == gw], "hit": h["event_transfers_cost"], "match_check": mc,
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
        "best_captain_pts", "captain_loss_vs_best", "captain_vs_leader", "rule21_pts", "rule21b_pts", "mae_model_top", "mae_ep_top", "bias_model_top", "model_version", "match_check_delta"]
    old = [r for r in csv.DictReader(open(sb))] if os.path.exists(sb) else []
    row = {k: res.get(k) for k in keys}; row["rule21_pts"] = sh and sh["rule21_pts"]; row["rule21b_pts"] = sh and sh["rule21b_pts"]; row["match_check_delta"] = mc["delta"] if mc else None
    old = [r for r in old if int(r["gw"]) != gw] + [row]
    with open(sb, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(sorted(old, key=lambda r: int(r["gw"])))
    dec = [r for r in csv.DictReader(open(P("data/decisions.csv"))) if r["gw"] == str(gw)]
    M = [f"# GW{gw} evaluation (auto) · model {ver} · {xf} · scores from {os.path.basename(f)}", "",
         f"**{res['points']} pts** v average {res['average']} v league mean {res['league_mean']} · GW rank {res['gw_rank']:,} · OR {res['overall_rank']:,} · bench {res['bench_points']}", "",
         "## Decisions", "| Decision | What we did | Result | Against the alternative |", "|---|---|---|---|",
         f"| XI | {len(xi)} starters | {raw} raw | {bx} was possible from the 15: **{bx - raw} left** |",
         f"| Captain | {res['captain']} | {pts[cap]} (x2) | best in XI {res['best_captain_in_xi']} {pts[bestcap]}: **{pts[bestcap] - pts[cap]:+d} missed**; leader's C {res['leader_captain']} {res['leader_captain_pts']}: {res['captain_vs_leader']:+d}; field C {res['field_captain']} {res['field_captain_pts']} |"]
    if sh: M.append(f"| Captain rules (shadow) | rule 21 → {sh['rule21']} · rule 21b → {sh['rule21b']} ({sh['why']}) | {sh['rule21_pts']} v {sh['rule21b_pts']} | 21b minus 21: {sh['rule21b_pts'] - sh['rule21_pts']:+d} |")
    if mc: M.append("| Match check (shadow) | " + ("; ".join(f"{i} for {o}" for i, _, o, _ in mc["swaps"]) or "no swap") + " | " + ("; ".join(f"{a} v {b}" for _, a, _, b in mc["swaps"]) or "-") + f" | {mc['delta']:+d} |")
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


# ---------------------------------------------------------------- calibration
def calibration(a):
    """Reliability of the model's probabilities on every finished GW with a pre-deadline snapshot (as backtest_xp.py)."""
    import sim_points
    dl = {int(r["gw"]): r["deadline_utc"].replace("-", "").replace(":", "")[:15] for r in csv.DictReader(open(P("data/deadlines.csv")))}
    act = {}
    for r in csv.DictReader(open(P("data/audit/player_gw.csv"))):
        if r["finished"] == "True": act[(int(r["gw"]), int(r["element"]))] = r
    rows = []; caps = []
    for g in sorted({k[0] for k in act}):
        if g < 2 or g not in dl: continue
        pre = [f for f in snaps() if stamp(f).replace("-", "") < dl[g]]
        if not pre: continue
        s = load(pre[-1])
        if not any(e["is_next"] and e["id"] == g for e in s["bootstrap"]["events"]): continue
        sim, _ = sim_points.simulate(pre[-1], horizon=1, n=8000)
        for r in sim:
            x = act.get((g, r["id"]))
            pv = act.get((g - 1, r["id"]))   # the audit file holds season totals: difference them for the gameweek
            if x and pv and r["xp"] >= 2:
                rows.append((g, r, int(x["event_points"]), int(x["minutes"]) - int(pv["minutes"]), int(x["starts"]) - int(pv["starts"]),
                             int(x["clean_sheets"]) - int(pv["clean_sheets"])))
        top = sorted([q for q in rows if q[0] == g and q[1]["tag"] in ("nailed", "likely")], key=lambda q: -q[1]["xp"])[:10]
        if top:
            caps.append((g, top[0][2], max(top, key=lambda q: q[1]["p_ge10"])[2],
                         max([q for q in top if q[1]["pos"] in ("MID", "FWD")] or top, key=lambda q: q[1]["xp"])[2], max(q[2] for q in top)))
    def table(name, prob, hit, edges, cond=lambda q: True):
        out = [f"### {name}", "| Forecast | n | Forecast mean | Happened | Gap |", "|---|---|---|---|---|"]
        sel = [q for q in rows if cond(q)]
        for lo, hi in zip(edges, edges[1:]):
            b = [q for q in sel if lo <= prob(q) < hi]
            if len(b) < 15: continue
            f = st.mean(prob(q) for q in b); h = st.mean(1.0 if hit(q) else 0.0 for q in b)
            out.append(f"| {lo:.0%}-{min(hi, 1):.0%} | {len(b)} | {f:.1%} | {h:.1%} | {h - f:+.1%} |")
        if sel:
            br = st.mean((prob(q) - (1.0 if hit(q) else 0.0)) ** 2 for q in sel)
            out.append(f"\nBrier {br:.4f} on {len(sel)} forecasts (base rate {st.mean(1.0 if hit(q) else 0.0 for q in sel):.1%}).")
        return out
    def pav(prob, hit, edges):
        """Monotone (pooled adjacent violators) map from the simulated probability to the observed frequency."""
        b = []
        for lo, hi in zip(edges, edges[1:]):
            q = [x for x in rows if lo <= prob(x) < hi]
            if q: b.append([hi, sum(1.0 if hit(x) else 0.0 for x in q), len(q)])
        i = 0
        while i < len(b) - 1:
            if b[i][1] / b[i][2] > b[i + 1][1] / b[i + 1][2]:
                b[i] = [b[i + 1][0], b[i][1] + b[i + 1][1], b[i][2] + b[i + 1][2]]; del b[i + 1]; i = max(0, i - 1)
            else: i += 1
        return [[round(x[0], 3), round(x[1] / x[2], 3), x[2]] for x in b]
    q = [(x[1]["xp"], x[2]) for x in rows if x[1]["xp"] >= 2.5 and x[1]["tag"] in ("nailed", "likely") and x[0] >= 6]
    mx, my = st.mean(a for a, _ in q), st.mean(b for _, b in q)
    slope = sum((a - mx) * (b - my) for a, b in q) / sum((a - mx) ** 2 for a, _ in q)
    json.dump({"xp_line": [round(my - slope * mx, 3), round(slope, 3)], "xp_line_n": len(q), "fitted_on": f"GW{min(q[0] for q in rows)}-{max(q[0] for q in rows)}", "n": len(rows),
               "p_ge10": pav(lambda q: q[1]["p_ge10"], lambda q: q[2] >= 10, [0, .03, .06, .09, .12, .15, .20, 1.01]),
               "p_le2": pav(lambda q: q[1]["p_le2"], lambda q: q[2] <= 2, [0, .2, .3, .4, .5, .6, .8, 1.01])},
              open(P("data/eval/calibration.json"), "w"), indent=1)
    gs = sorted({q[0] for q in rows})
    M = [f"# Calibration of the model's probabilities (auto) · GW{gs[0]}-{gs[-1]} · {len(rows)} player-gameweeks with xP >= 2", "",
         "Each gameweek is forecast from the last snapshot before its deadline. Gap positive = it happened more often than we said.", ""]
    M += table("P(10+ points)", lambda q: q[1]["p_ge10"], lambda q: q[2] >= 10, [0, .03, .06, .09, .12, .15, .20, 1.01]) + [""]
    M += table("P(2 points or fewer)", lambda q: q[1]["p_le2"], lambda q: q[2] <= 2, [0, .2, .3, .4, .5, .6, .8, 1.01]) + [""]
    M += table("P(start)", lambda q: q[1]["p_start"], lambda q: q[4] >= 1, [0, .3, .5, .7, .85, .95, 1.01]) + [""]
    M += table("P(clean sheet), defenders and keepers who played 60+", lambda q: q[1]["p_cs"], lambda q: q[5] >= 1, [0, .15, .25, .35, .45, 1.01],
               lambda q: q[1]["pos"] in ("GK", "DEF") and q[3] >= 60) + [""]
    n = len(caps); sm = lambda k: sum(c[k] for c in caps)
    M += ["### Captain test on the model's ten highest-xP likely starters each gameweek (league-wide, not our squad)",
          "| Rule | Captain points (sum) | Per gameweek |", "|---|---|---|",
          f"| Highest xP | {sm(1)} | {sm(1)/n:.2f} |", f"| Highest P(10+) | {sm(2)} | {sm(2)/n:.2f} |",
          f"| Highest-xP attacker | {sm(3)} | {sm(3)/n:.2f} |", f"| Best of the ten (hindsight) | {sm(4)} | {sm(4)/n:.2f} |",
          f"\nn = {n} gameweeks: an indication, not proof."]
    os.makedirs(P("docs/audits"), exist_ok=True); open(P("docs/audits/calibration.md"), "w").write("\n".join(M) + "\n"); print("\n".join(M))


# --- the scheduled task: which step is due (docs/learning-loop-runbook.md) --------------------------------
CLOSE_FROM = (16, 30)   # UTC on the day after a round's last kickoff. GW5-16: open in every snapshot up to 14:53, closed in every one from 16:22
MAX_AGE_H = 12          # a snapshot older than this is refreshed, whatever is due
STEP_AGE_H = 3          # steps C and D read flags and prices: they run on a snapshot no older than this
API_DOWN_MIN = 45       # the FPL API fails for 30 to 40 minutes after a deadline (GW16)
PREP_H = 60             # step C starts this many hours before a deadline
STALE_H = 23            # ... and is redone when its block rests on a snapshot older than a day, less the minutes a run takes
PREP_MIN_H = 3          # ... and stops here: the final team is due three hours before the deadline
DAY_OF_H = 11           # on deadline day (inside CHECK_H) a block older than this is redone once more
CHECK_H, TOO_LATE_H = 9, 1   # step D runs between nine hours and one hour before a deadline


def _utc(t):
    return datetime.strptime(t[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)

def _snap_time(f):
    return datetime.strptime(stamp(f), "%Y-%m-%dT%H%M%S").replace(tzinfo=timezone.utc)

def _brief(gw):
    f = P(f"briefs/GW{gw:02d}.md")
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""

def due(a):
    """What the scheduled task has to do now. Reads the newest snapshot, the briefs and the clock; writes nothing."""
    now = _utc(a.now) if a.now else datetime.now(timezone.utc)
    fs = snaps(); f = a.snapshot or (fs[-1] if fs else None)
    if not f:
        print("No snapshot in data/snapshots. Fresh snapshot needed: YES. Dispatch one, git pull, run this again."); return
    s = load(f); taken = _snap_time(f); age = (now - taken).total_seconds() / 3600
    fmt = lambda t: t.strftime("%a %d %b %H:%M UTC")
    ev = sorted(s["bootstrap"]["events"], key=lambda e: e["id"])
    past = [e for e in ev if _utc(e["deadline_time"]) <= now]
    last = past[-1] if past else None
    nxt = next((e for e in ev if _utc(e["deadline_time"]) > now), None)
    out = [f"Scheduled task, what is due · now {fmt(now)} · newest snapshot {os.path.basename(f)} ({age:.1f} hours old)"]
    fresh, steps, lines = [], [], []
    if age > MAX_AGE_H: fresh.append(f"it is older than {MAX_AGE_H} hours")

    # the round whose deadline passed most recently: in play, played or closed
    closed = False
    if last:
        n = last["id"]; dl = _utc(last["deadline_time"])
        fx = [x for x in s["fixtures"] if x["event"] == n and x["kickoff_time"]]
        kick = max(_utc(x["kickoff_time"]) for x in fx) if fx else None
        played = bool(fx) and all(x["finished_provisional"] for x in fx)
        closed = bool(last["finished"] and last["data_checked"])
        expect = kick.replace(hour=CLOSE_FROM[0], minute=CLOSE_FROM[1], second=0) + timedelta(days=1) if kick else None
        evaluated = os.path.exists(P(f"docs/outputs/gw{n:02d}/eval.md"))
        verified = bool(re.search(r"^## Verification", _brief(n), re.M))
        out.append(f"Last deadline: GW{n}, {fmt(dl)} · last kickoff {fmt(kick) if kick else 'unknown'} · all matches played: {'yes' if played else 'no'}"
                   f" · closed by the FPL (finished and data_checked): {'yes' if closed else 'no'}")
        if not closed and not evaluated and expect and now >= expect and age > 1:
            fresh.append(f"GW{n} has been played and the FPL closes a round in the afternoon after its last match, but this snapshot still shows it open")
        too_soon = taken < dl and now < dl + timedelta(minutes=API_DOWN_MIN)
        if taken < dl and not verified and not too_soon: fresh.append(f"it was taken before the GW{n} deadline")

    # A: evaluation of the newest closed round
    fin = [e["id"] for e in ev if e["finished"] and e["data_checked"]]
    g = fin[-1] if fin else None
    if g and not os.path.exists(P(f"docs/outputs/gw{g:02d}/eval.md")):
        steps.append("A"); lines.append(f"A evaluation: DUE for GW{g} (closed by the FPL, no docs/outputs/gw{g:02d}/eval.md)")
    elif last and not closed and kick and now > kick + timedelta(hours=3):
        lines.append(f"A evaluation: not due. GW{n} is played but this snapshot shows it open; the FPL closes a round from about {fmt(expect)}")
    elif last and not closed:
        lines.append(f"A evaluation: not due. GW{n} is in play" + (f" (last kickoff {fmt(kick)})" if kick else ""))
    else:
        lines.append("A evaluation: not due" + (f" (docs/outputs/gw{g:02d}/eval.md exists)" if g else " (no closed gameweek)"))

    # B: verification of the team that played against the final team in the brief
    if last and not verified and too_soon:
        lines.append(f"B verification: not yet. The FPL API fails for about {API_DOWN_MIN} minutes after a deadline; the next run verifies GW{n}")
    elif last and not verified:
        steps.append("B"); lines.append(f"B verification: DUE for GW{n} (deadline passed, briefs/GW{n:02d}.md has no verification section)")
    else:
        lines.append("B verification: not due" + (f" (briefs/GW{n:02d}.md has a verification section)" if last else ""))

    # C and D: the next deadline
    if nxt:
        m = nxt["id"]; dln = _utc(nxt["deadline_time"]); hrs = (dln - now).total_seconds() / 3600; bn = _brief(m)
        out.append(f"Next deadline: GW{m}, {fmt(dln)} · in {hrs:.1f} hours")
        blocks = re.findall(r"^### Pre-registration \(auto\).*?snapshot (\d{4}-\d\d-\d\dT\d{6})Z", bn, re.M)
        if hrs > PREP_H:
            lines.append(f"C decide prep: not due (starts {PREP_H} hours before the deadline: {fmt(dln - timedelta(hours=PREP_H))})")
        elif hrs < PREP_MIN_H:
            lines.append(f"C decide prep: not due (the deadline is {hrs:.1f} hours away and the final team is due {PREP_MIN_H} hours before it: a new prep comes too late)")
        elif not blocks:
            steps.append("C"); lines.append(f"C decide prep: DUE for GW{m} (briefs/GW{m:02d}.md has no pre-registration block)")
        else:
            blk = max(blocks); bage = (now - datetime.strptime(blk, "%Y-%m-%dT%H%M%S").replace(tzinfo=timezone.utc)).total_seconds() / 3600
            bf = P(f"data/snapshots/fpl_{blk}Z.json"); before_close = False
            if last and closed and os.path.exists(bf):
                be = next((e for e in load(bf)["bootstrap"]["events"] if e["id"] == last["id"]), None)
                before_close = bool(be) and not (be["finished"] and be["data_checked"])
            if bage > STALE_H:
                steps.append("C"); lines.append(f"C decide prep: DUE for GW{m} (its pre-registration block rests on a snapshot {bage:.0f} hours old)")
            elif before_close:
                steps.append("C"); lines.append(f"C decide prep: DUE for GW{m} (its pre-registration block rests on a snapshot taken before the FPL closed GW{last['id']}: redo it on the final numbers)")
            elif hrs <= CHECK_H and bage > DAY_OF_H:
                steps.append("C"); lines.append(f"C decide prep: DUE for GW{m} (deadline day, and its pre-registration block rests on a snapshot {bage:.0f} hours old)")
            else:
                lines.append(f"C decide prep: not due (the pre-registration block rests on a snapshot {bage:.0f} hours old)")
        if hrs > CHECK_H:
            lines.append(f"D pre-LOCKED check: not due (starts {CHECK_H} hours before the deadline: {fmt(dln - timedelta(hours=CHECK_H))})")
        elif hrs < TOO_LATE_H:
            lines.append(f"D pre-LOCKED check: not due (the deadline is {hrs * 60:.0f} minutes away, too late to act on a check)")
        elif re.search(r"^LOCKED GW", bn, re.M):
            steps.append("D"); lines.append(f"D pre-LOCKED check: DUE for GW{m} (briefs/GW{m:02d}.md has a LOCKED block)")
        else:
            steps.append("D"); lines.append(f"D pre-LOCKED check: DUE for GW{m} (briefs/GW{m:02d}.md has no line that starts with 'LOCKED GW': unless it names a chosen XI, nobody has decided this round, so send Erik the full eleven to enter; never end in silence)")
    else:
        out.append("Next deadline: none in this snapshot (the season is over)")
        lines += ["C decide prep: not due", "D pre-LOCKED check: not due"]

    if not fresh and age > STEP_AGE_H and any(x in steps for x in ("C", "D")):
        fresh.append(f"a decide prep or a pre-LOCKED check is due and they read flags and prices: they run on a snapshot at most {STEP_AGE_H} hours old")
    out.append("Fresh snapshot needed: " + ("YES, because " + "; ".join(fresh) + ". Dispatch one, git pull, run this again: the lines below come from the old snapshot." if fresh else "no"))
    out += lines
    out.append("Due now: " + (", ".join(steps) if steps else "nothing") + (" (on the old snapshot; decide after the fresh one)" if fresh else "" if steps else ". End without a message."))
    print("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    pr = sub.add_parser("prereg"); pr.add_argument("--plan", nargs="*", default=[], help='planned transfers, each "Out>In" (web names; Name:CLUB when a name is not unique); applied to the squad before the model XI, the captain rules and the warnings')
    pr.add_argument("--dry", action="store_true", help="print only; for provisional research runs with XP_FILE and XP_PROVISIONAL=1")
    e = sub.add_parser("eval"); e.add_argument("--gw", type=int); sub.add_parser("captain-backtest"); sub.add_parser("calibration")
    d = sub.add_parser("due"); d.add_argument("--now", help="UTC time to test with, 2026-12-28T17:47:00Z; default: the clock"); d.add_argument("--snapshot", help="snapshot file to test with; default: the newest")
    a = ap.parse_args(); {"prereg": prereg, "eval": evaluate, "captain-backtest": captain_backtest, "calibration": calibration, "due": due}[a.cmd](a)
