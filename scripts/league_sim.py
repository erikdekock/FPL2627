#!/usr/bin/env python3
"""After a deadline: every team in the league as it was saved, played out on the model's joint draws for that gameweek.

  python3 scripts/league_sim.py [--post SNAPSHOT] [--pre SNAPSHOT] [--focus ID,ID,...] [--n 40000] [--out FILE]

--post  the snapshot that holds the saved teams (default: the newest one; it must be taken after the deadline)
--pre   the model basis: the newest snapshot in which that gameweek was still the next one (default: found by itself)
--focus the managers who get a match-by-match table (default: the three best placed rivals)

It answers three questions for the hours after a deadline: what do we expect this round, against whom, and which matches
decide it. Read-only and a display layer (strategy/learning-loop.md): it ranks nothing and changes nothing computed.
What it cannot see is printed at the end: a player just back from injury is scored on his season's share of starts.
"""
import argparse, glob, json, os, sys
from datetime import datetime
from zoneinfo import ZoneInfo
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xp_model as M, sim_points as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument("--post"); ap.add_argument("--pre"); ap.add_argument("--focus", default="")
ap.add_argument("--n", type=int, default=40000); ap.add_argument("--out")
a = ap.parse_args()

post = a.post or M.latest_snapshot()
sb = json.load(open(post)); els = {e["id"]: e for e in sb["bootstrap"]["elements"]}
tm = {t["id"]: t["short_name"] for t in sb["bootstrap"]["teams"]}
ME = str(sb["entry"]["id"]); gw = sb["picks"]["entry_history"]["event"]
nxt = next(ev["id"] for ev in sb["bootstrap"]["events"] if ev["is_next"])
if nxt == gw:
    raise SystemExit(f"{os.path.basename(post)} was taken before the GW{gw} deadline: the teams in it are not public yet "
                     f"(the FPL shows a gameweek's picks only after its deadline). Take a snapshot after the deadline.")
pre = a.pre
if not pre:
    for f in sorted(glob.glob(os.path.join(ROOT, "data", "snapshots", "fpl_*.json")), reverse=True):
        if f >= post: continue
        try: b = json.load(open(f))["bootstrap"]
        except Exception: continue
        if next((ev["id"] for ev in b["events"] if ev["is_next"]), None) == gw: pre = f; break
if not pre: raise SystemExit(f"no snapshot found in which GW{gw} was still the next gameweek")
n = a.n
names = {str(r["entry"]): r["player_name"].split()[0] for r in sb["league"]["standings"]["results"]}
names[ME] = "We"

teams = {}
for k, v in sb["rivals"].items():
    pk = sorted(v["picks"]["picks"], key=lambda p: p["position"]); eh = v["picks"]["entry_history"]
    before = [c["total_points"] for c in v["history"]["current"] if c["event"] == gw - 1]
    teams[k] = dict(ids=[p["element"] for p in pk], cap=next(p["element"] for p in pk if p["is_captain"]),
                    vice=next(p["element"] for p in pk if p["is_vice_captain"]), chip=v["picks"]["active_chip"],
                    cost=eh["event_transfers_cost"], moves=eh["event_transfers"], total=before[0] if before else 0)
keep = {i for t in teams.values() for i in t["ids"]}
D = {}; rows, gws = S.simulate(pre, 1, n, keep=keep, draws=D); g0 = gws[0]
if g0 != gw: raise SystemExit(f"model basis {os.path.basename(pre)} plays GW{g0}, the teams are for GW{gw}")
Z = (np.zeros(n), np.zeros(n, bool))
def d(i): return D.get((g0, i), Z)
def pts(i): return d(i)[0] * d(i)[1]
LO = {1: 1, 2: 3, 3: 2, 4: 1}

def team_score(t):
    """Points per draw: the eleven, substitutions in bench order, captain or vice-captain, chip, minus paid transfers."""
    ids = t["ids"]; xi, gkb, bench = ids[:11], ids[11], ids[12:]; c, v = d(t["cap"]), d(t["vice"])
    mult = 3 if t["chip"] == "3xc" else 2
    if t["chip"] == "bboost":
        tot = sum(pts(i) for i in ids)
    else:
        tot = np.zeros(n); on = {i: d(i)[1].copy() for i in xi}
        cnt = {k: sum(on[i] for i in xi if els[i]["element_type"] == k) for k in (2, 3, 4)}
        for i in xi: tot += pts(i)
        gk = next(i for i in xi if els[i]["element_type"] == 1)
        tot += d(gkb)[0] * (~on[gk] & d(gkb)[1])
        free = sum(~on[i] for i in xi if els[i]["element_type"] != 1).astype(int)
        for b in bench:
            k = els[b]["element_type"]; ok = d(b)[1] & (free > 0)
            short = sum(np.maximum(LO[q] - cnt[q], 0) for q in (2, 3, 4))
            ok &= (short < free) | (np.maximum(LO[k] - cnt[k], 0) > 0)
            tot += d(b)[0] * ok; cnt[k] = cnt[k] + ok; free = free - ok
    return tot + (mult - 1) * (c[0] * c[1] + v[0] * (~c[1] & v[1])) - t["cost"]

sc = {k: team_score(t) for k, t in teams.items()}; me = sc[ME]
tot = {k: teams[k]["total"] + sc[k] for k in sc}
order = sorted((k for k in teams if k != ME), key=lambda k: -teams[k]["total"])
leader = max(teams, key=lambda k: teams[k]["total"])
focus = [x.strip() for x in a.focus.split(",") if x.strip()] or order[:3]
CHIP = {"wildcard": "Wildcard", "freehit": "Free Hit", "bboost": "Bench Boost", "3xc": "Triple Captain", None: "none"}
nm = lambda i: els[i]["web_name"]
def played(i, t): return i in t["ids"][:11] or (t["chip"] == "bboost" and i in t["ids"])
def weight(i, t): return (0 if not played(i, t) else 1) + ((2 if t["chip"] == "3xc" else 1) if i == t["cap"] else 0)

L = []; P = L.append
P(f"## GW{gw} after the deadline: the league's teams on the model")
P("")
P(f"Teams as saved: `{os.path.basename(post)}` · model basis (taken before the deadline): `{os.path.basename(pre)}` · "
  f"{n:,} joint draws (`sim_points.py`): team-mates move together, substitutions and the vice-captain are applied, paid transfers "
  f"are subtracted. A display, not a forecast of one evening: a single round swings about 20 points either way.")
P("")
P("### What each team is expected to score")
P("| Manager | Before | Transfers (paid points) | Chip | Captain | Expected | Eight in ten between | We minus him | We score more | We gain 10+ | We lose 10+ |")
P("|---|---|---|---|---|---|---|---|---|---|---|")
for k in sorted(sc, key=lambda k: -teams[k]["total"]):
    x = sc[k]; t = teams[k]; q = np.percentile(x, [10, 90])
    r = f"| {'**' + names[k] + '**' if k == ME else names[k]} | {t['total']} | {t['moves']}{' (-' + str(t['cost']) + ')' if t['cost'] else ''} | {CHIP.get(t['chip'], t['chip'])} | {nm(t['cap'])} | {x.mean():.0f} | {q[0]:.0f}-{q[1]:.0f} |"
    r += " | | | |" if k == ME else f" {np.mean(me - x):+.1f} | {np.mean(me > x):.0%} | {np.mean(me - x >= 10):.0%} | {np.mean(x - me >= 10):.0%} |"
    P(r)
P("")
ks = list(tot); Mx = np.vstack([tot[k] for k in ks]); best = Mx.max(axis=0); rank = (Mx > tot[ME]).sum(axis=0) + 1
P("### The table after this round")
P("| Manager | Now | Expected after | First (alone or shared) | In the top two |")
P("|---|---|---|---|---|")
for k in sorted(ks, key=lambda k: -tot[k].mean())[:5]:
    x = tot[k]; r = (Mx > x).sum(axis=0) + 1
    P(f"| {names[k]} | {teams[k]['total']} | {x.mean():.0f} | {np.mean(x >= best):.0%} | {np.mean(r <= 2):.0%} |")
P("")
P("Our place after the round: " + ", ".join(f"{p}{'st' if p == 1 else 'nd' if p == 2 else 'rd' if p == 3 else 'th'} {np.mean(rank == p):.0%}" for p in (1, 2, 3, 4)) + ".")
if leader != ME:
    g = tot[leader] - tot[ME]; now = teams[leader]["total"] - teams[ME]["total"]
    P(f"Gap to {names[leader]} (now {now}): expected {g.mean():.0f} after the round, eight in ten between {np.percentile(g, 10):.0f} and {np.percentile(g, 90):.0f} "
      f"(negative = we lead); we pass him in {np.mean(g < 0):.0%}, level in {np.mean(g == 0):.0%}, the gap grows to 20 or more in {np.mean(g >= 20):.0%}.")
for k in focus:
    if k in (ME, leader) or k not in teams: continue
    g = tot[ME] - tot[k]
    P(f"Lead over {names[k]} (now {teams[ME]['total'] - teams[k]['total']}): expected {g.mean():.0f}, eight in ten between {np.percentile(g, 10):.0f} and {np.percentile(g, 90):.0f}; he passes us in {np.mean(g < 0):.0%}.")
P("")
fx = sorted((f for f in json.load(open(pre))["fixtures"] if f["event"] == gw), key=lambda f: f["kickoff_time"])
def when(f):
    t = datetime.fromisoformat(f["kickoff_time"].replace("Z", "+00:00"))
    return f"{t.astimezone(ZoneInfo('Europe/London')):%a %H:%M} / {t.astimezone(ZoneInfo('Europe/Amsterdam')):%H:%M}"
for k in focus:
    if k == ME or k not in teams: continue
    t = teams[k]; mine = teams[ME]
    same = [nm(i) for i in mine["ids"][:11] if weight(i, mine) == weight(i, t)]
    P(f"### Match by match against {names[k]}")
    P(f"Counted the same on both sides (cancels out): {', '.join(same) or 'nobody'}. A player on one side only, or with the armband on one side only, moves the gap. "
      f"\"Swing\" is how far that match usually moves the gap, in points (one standard deviation); substitutions are left out here.")
    P("")
    P(f"| Kick-off UK / NL | Match | Counts for us only | Counts for {names[k]} only | Expected for us | Swing |")
    P("|---|---|---|---|---|---|")
    for f in fx:
        cl = {f["team_h"], f["team_a"]}; acc = np.zeros(n); ours, his = [], []
        for i in sorted(set(mine["ids"]) | set(t["ids"]), key=lambda i: -pts(i).mean()):
            if els[i]["team"] not in cl: continue
            w = weight(i, mine) - weight(i, t)
            if not w: continue
            acc += w * pts(i)
            (ours if w > 0 else his).append(nm(i) + ("" if abs(w) == 1 else f" x{abs(w)}") + (" (armband)" if i in (mine["cap"], t["cap"]) and abs(w) < weight(i, mine) + weight(i, t) and min(weight(i, mine), weight(i, t)) > 0 else ""))
        P(f"| {when(f)} | {tm[f['team_h']]} v {tm[f['team_a']]} | {', '.join(ours) or '-'} | {', '.join(his) or '-'} | {acc.mean():+.1f} | {acc.std():.1f} |")
    P("")
P("### Who is in how many teams")
P("Players who count for us, for one of the managers above, or for three or more teams in the league. \"Counts in\" is the eleven, or all fifteen on a Bench Boost.")
P("")
P("| Player | Club | Expected | Plays | If he plays | 10 or more | Counts in | Captain of |")
P("|---|---|---|---|---|---|---|---|")
cnt = lambda i: [names[k] for k in sorted(teams, key=lambda k: -teams[k]["total"]) if played(i, teams[k])]
shown = [i for i in keep if len(cnt(i)) >= 3 or played(i, teams[ME]) or any(played(i, teams[k]) for k in focus if k in teams)]
for i in sorted(shown, key=lambda i: (-len(cnt(i)), -pts(i).mean())):
    x = pts(i); pl = d(i)[1]; c = [names[k] for k in teams if teams[k]["cap"] == i]
    P(f"| {nm(i)} | {tm[els[i]['team']]} | {x.mean():.1f} | {pl.mean():.0%} | {(d(i)[0][pl].mean() if pl.any() else 0):.1f} | {np.mean(x >= 10):.0%} | {len(cnt(i))}: {', '.join(cnt(i))} | {', '.join(c) or '-'} |")
P("")
low = sorted({i for k in [ME] + focus if k in teams for i in teams[k]["ids"][:11] if d(i)[1].mean() < 0.6}, key=lambda i: d(i)[1].mean())
P("### What the model cannot see")
P("- A player's chance to play is his share of starts this season. Someone just back from an injury is scored too low, someone who has just lost his place too high."
  + ("".join(f" {nm(i)} ({tm[els[i]['team']]}, in the eleven of {', '.join(k2 for k2 in (names[k] for k in teams if i in teams[k]['ids'][:11]))}): {d(i)[1].mean():.0%} to play, {pts(i).mean():.1f} expected, {d(i)[0][d(i)[1]].mean():.1f} if he plays." for i in low) if low else ""))
P("- Our eleven was picked on this model and the rivals' elevens were not, so the model leans our way. Read \"we minus him\" as an upper estimate.")
P("- No home and away split per player, no yellow-card bans, and team news from after the model basis was taken.")
txt = "\n".join(L) + "\n"
if a.out:
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); open(a.out, "w", encoding="utf-8").write(txt); print("wrote", a.out)
else:
    print(txt)
