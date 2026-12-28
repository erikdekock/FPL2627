#!/usr/bin/env python3
"""The whole-picture check: everything around a match, next to the expected points. Read-only.

    python scripts/situation.py sheet --gw 18 [--names "Wirtz,N.Jackson"] [--provisional] [--out FILE]
    python scripts/situation.py backtest            # which match factors improved the forecasts, GW6 to now

Three kinds of factor, kept apart (evidence: docs/audits/2026-12-situation-check.md):
  counted   already inside the expected points: home or away, opponent strength, win and clean-sheet
            chance, the player's own chances per 90, minutes, injury flag
  added     tested on past weeks and helpful, shown here as a second number: chances conceded in the last
            five matches by the opponent (for attackers) and by the own team (for clean sheets)
  shown     no proof in our data, or not testable yet: rest, matches in 14 days, Europe and cup, new
            manager, points form, missing regulars, press. A person weighs these; they move no number.

"Form" is the chance form: expected goals (xG) allowed against what the model expected for those same
opponents, averaged over the last five rounds and shrunk (sum / (n + 2)). Positive = tighter than expected.
The second number does not replace the model: it goes to the audit after GW20 like any other challenger.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import glob
import json
import math
import os
from collections import defaultdict

import xp_model as X

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = lambda *a: os.path.join(ROOT, *a)
UTC = dt.timezone.utc
FORM_W = 0.5      # weight of defensive chance form in goals a match (challenger; match forecasts like 1.0, line-ups 0.5)
N_FORM = 5
NEW_MANAGER_MATCHES = 5


def when(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def stamp(f):
    return dt.datetime.strptime(os.path.basename(f)[4:21], "%Y-%m-%dT%H%M%S").replace(tzinfo=UTC)


def outcome(lh, la):
    po = lambda k, m: math.exp(-m) * m ** k / math.factorial(k)
    w = sum(po(i, lh) * po(j, la) for i in range(11) for j in range(i))
    d = sum(po(i, lh) * po(i, la) for i in range(11))
    return w, d, 1 - w - d


class Season:
    def __init__(self):
        self.files = sorted(glob.glob(P("data", "snapshots", "*.json")))
        self.s = json.load(open(self.files[-1]))
        self.b, self.fx = self.s["bootstrap"], self.s["fixtures"]
        self.club = {t["id"]: t["short_name"] for t in self.b["teams"]}
        self.team = {e["id"]: e["team"] for e in self.b["elements"]}
        self.deadline = {e["id"]: when(e["deadline_time"]) for e in self.b["events"]}
        self.next_gw = next(e["id"] for e in self.b["events"] if e["is_next"])
        self.by = defaultdict(list)
        for f in self.fx:
            if f["event"]:
                self.by[f["event"], f["team_h"]].append(f)
                self.by[f["event"], f["team_a"]].append(f)
        self.done = lambda f: f["finished"] or f.get("finished_provisional")
        self._season_xg()
        self.lam, self.pre = {}, {}

    def _season_xg(self):
        """Team xG per gameweek, from the players' running totals (data/audit) and the newest snapshot."""
        run = defaultdict(dict)
        for r in csv.DictReader(open(P("data", "audit", "player_gw.csv"))):
            if r["finished"] == "True":
                run[int(r["gw"])][int(r["element"])] = (float(r["expected_goals"]), float(r["minutes"]))
        last = self.next_gw - 1
        if last not in run and all(self.done(f) for f in self.fx if f["event"] == last):
            run[last] = {e["id"]: (float(e["expected_goals"]), e["minutes"]) for e in self.b["elements"]}
        self.run, self.xg = run, {}
        for g in run:
            if g > 1 and g - 1 not in run:
                continue
            tot = defaultdict(float)
            for i, (x, _) in run[g].items():
                if i in self.team:
                    tot[self.team[i]] += x - run.get(g - 1, {}).get(i, (0, 0))[0]
            for t, x in tot.items():
                self.xg[g, t] = x

    def minutes(self, g, i):
        a, b = self.run.get(g, {}).get(i), self.run.get(g - 1, {}).get(i, (0, 0))
        return None if a is None else a[1] - b[1]

    def before(self, g):
        """The last snapshot before a deadline (the newest one for the coming gameweek)."""
        if g not in self.pre:
            if g >= self.next_gw:
                self.pre[g] = (self.b, self.fx)
            else:
                f = [x for x in self.files if stamp(x) < self.deadline[g]]
                s = json.load(open(f[-1])) if f else None
                ok = s and any(e["is_next"] and e["id"] == g for e in s["bootstrap"]["events"])
                self.pre[g] = (s["bootstrap"], s["fixtures"]) if ok else None
        return self.pre[g]

    def lambdas(self, g):
        """team -> (expected goals for, against) in gameweek g, on what was known before it."""
        if g not in self.lam:
            s = self.before(g)
            self.lam[g] = {}
            if s:
                st, avg = X.team_strengths(*s)
                per = X.fixture_lambdas(s[1], st, avg, [g])
                self.lam[g] = {t: per[t][g][0][2:4] for t in self.club if len(per[t].get(g, [])) == 1}
                self.lam[g]["_"] = (st, avg)
        return self.lam[g]

    def form(self, t, g):
        """(attack, defence) chance form before gameweek g; positive is better than expected."""
        a, d = [], []
        for h in range(max(2, g - N_FORM - 1), g):
            m = self.by.get((h, t), [])
            if len(m) != 1 or t not in self.lambdas(h) or (h, t) not in self.xg:
                continue
            o = m[0]["team_a"] if m[0]["team_h"] == t else m[0]["team_h"]
            a.append(self.xg[h, t] - self.lam[h][t][0]); d.append(self.lam[h][t][1] - self.xg[h, o])
        a, d = a[-N_FORM:], d[-N_FORM:]
        return sum(a) / (len(a) + 2), sum(d) / (len(d) + 2)

    def adjusted(self, t, g, w=FORM_W):
        m = self.by[g, t][0]
        o = m["team_a"] if m["team_h"] == t else m["team_h"]
        lf, la = self.lambdas(g)[t]
        return max(.3, lf - w * self.form(o, g)[1]), max(.3, la - w * self.form(t, g)[1])


def load(path):
    return list(csv.DictReader(open(path))) if os.path.exists(path) else []


def surroundings(S, t, g):
    """The shown-only factors of one team before gameweek g."""
    k = when(S.by[g, t][0]["kickoff_time"])
    c = S.club[t]
    league = [when(m["kickoff_time"]) for h in range(1, g) for m in S.by.get((h, t), []) if when(m["kickoff_time"]) < k]
    cups = [(dt.datetime.fromisoformat(r["date"]).replace(hour=20, tzinfo=UTC), r["competition"]) for r in load(P("data", "europe_calendar.csv")) if r["club"] == c]
    past = sorted(league + [d for d, _ in cups if d < k])
    pts = []
    for h in range(max(1, g - 5), g):
        for m in S.by.get((h, t), []):
            a, b = m["team_h_score"], m["team_a_score"]
            if a is None:
                continue
            a, b = (a, b) if m["team_h"] == t else (b, a)
            pts.append(3 * (a > b) + (a == b))
    new = next((r for r in load(P("data", "managers.csv")) if r["club"] == c), None)
    n = sum(1 for d in league if new and d >= dt.datetime.fromisoformat(new["since"]).replace(tzinfo=UTC))
    out = []
    for e in S.before(g)[0]["elements"]:
        if e["team"] != t or e["status"] == "a":
            continue
        mins = [S.minutes(h, e["id"]) for h in range(max(1, g - 6), g)]
        share = sum(x for x in mins if x) / (90 * max(1, len(mins)))
        miss = 1 - (e.get("chance_of_playing_next_round") or 0) / 100
        if share >= .4 and miss > 0:
            out.append(f"{e['web_name']}{'' if miss == 1 else ' (doubt)'}")
    return {"rest": (k - past[-1]).total_seconds() / 86400 if past else None, "load": sum(1 for d in past if (k - d).days < 14),
            "cup": next((comp for d, comp in cups if 0 < (k - d).total_seconds() / 86400 < 4.6), ""),
            "points": sum(pts), "n": len(pts), "manager": f"{new['manager']} ({n} league matches)" if new and n < NEW_MANAGER_MATCHES else "", "out": out}


def word(x):
    return "strong" if x >= .25 else "good" if x >= .1 else "weak" if x <= -.25 else "poor" if x <= -.1 else "normal"


def sheet(S, g, names, xi):
    L = [f"# Whole-picture check GW{g}", "", f"Snapshot `{os.path.basename(S.files[-1])}` · made by `scripts/situation.py sheet`. Advice only: it moves no number in the model.", "",
         "## Matches", "",
         "Chances are home win, draw, away win. *Model* is the standing forecast; *with form* also counts the chances each defence allowed in its last five matches.", "",
         "| Match | Model | With form | Clean sheet, home / away (with form) | Defence form, home / away | Points last five | Days of rest | Matches in 14 days | Cup or Europe this week | New manager | Regulars missing |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    pc = lambda t: ", ".join(f"{100 * x:.0f}" for x in t) + "%"
    for f in sorted((f for f in S.fx if f["event"] == g), key=lambda f: f["kickoff_time"]):
        h, a = f["team_h"], f["team_a"]
        H, A = surroundings(S, h, g), surroundings(S, a, g)
        lh, la = S.lambdas(g)[h]; fh, fa = S.adjusted(h, g)
        both = lambda k: f"{H[k] or '-'} / {A[k] or '-'}"
        L.append(f"| {S.club[h]} v {S.club[a]} | {pc(outcome(lh, la))} | {pc(outcome(fh, fa))} | {100 * math.exp(-fa):.0f}% / {100 * math.exp(-fh):.0f}% | "
                 f"{word(S.form(h, g)[1])} ({S.form(h, g)[1]:+.2f}) / {word(S.form(a, g)[1])} ({S.form(a, g)[1]:+.2f}) | {H['points']} / {A['points']} of {3 * H['n']} | "
                 f"{H['rest']:.1f} / {A['rest']:.1f} | {both('load')} | {both('cup')} | {both('manager')} | {', '.join(H['out']) or '-'} / {', '.join(A['out']) or '-'} |")
    b, fx = S.before(g)
    st, avg = S.lambdas(g)["_"]
    pos_avg = X.position_averages(b["elements"])
    pens = lambda e: "first" if e.get("penalties_order") == 1 else ""
    notes = defaultdict(list)
    for r in load(P("data", "press_notes.csv")):
        if int(r["gw"]) == g:
            notes[r["club"], r["player"]].append(f"{r['tone']}: {r['note']}")
    ours = {p["element"]: p for p in S.s["picks"]["picks"]}
    want = [e for e in b["elements"] if e["id"] in ours or e["web_name"] in names]
    rows = []
    for e in want:
        t = e["team"]
        m = S.by[g, t][0]; o = m["team_a"] if m["team_h"] == t else m["team_h"]
        gp = st[t]["played"]
        pp, xm, tag, ps = X.minutes_model(e, gp)
        x = [X.player_fixture_xp(e, lf, la, pp, ps, xm, st[t]["att"] * avg, gp, pos_avg)["xp"] for lf, la in (S.lambdas(g)[t], S.adjusted(t, g))]
        win = outcome(*S.adjusted(t, g))[0]
        F = surroundings(S, t, g); O = surroundings(S, o, g)
        last = S.minutes(g - 1, e["id"])
        plus, minus = [], []
        home = m["team_h"] == t
        (plus if x[1] - x[0] >= .15 else minus if x[0] - x[1] >= .15 else []).append("form of the defences")
        (plus if win >= .45 else minus if win <= .30 else []).append(f"win chance {100 * win:.0f}%")
        (plus if home else minus).append("home" if home else "away")
        if len(O["out"]) >= 2: plus.append(f"{len(O['out'])} opponents missing")
        if last is not None and last < 60: minus.append(f"{last:.0f} minutes last match")
        if F["rest"] - O["rest"] >= .9: plus.append("more rest")
        if O["rest"] - F["rest"] >= .9: minus.append("less rest")
        if F["cup"]: minus.append(f"{F['cup']} this week")
        if F["manager"]: minus.append("new manager")
        if pens(e): plus.append("first on penalties")
        if e["yellow_cards"] == 4 and g <= 19: minus.append("one booking from a ban")
        if float(e["form"]) >= 6: plus.append(f"form {e['form']}")
        if float(e["form"]) <= 2.5: minus.append(f"form {e['form']}")
        for n in notes[S.club[t], e["web_name"]] + notes[S.club[t], ""]:
            (plus if n.startswith("+") else minus if n.startswith("-") else []).append(n[2:].strip())
        rows.append((x[1], e, S.club[o], home, x, win, plus, minus, e["id"] in ours))
    L += ["", "## Players", "", "Sorted by the number with form. Under 0.5 apart is level: there the plus and minus points decide, starting with the win chance.", "",
          "| Player | Match | Expected points | With form | Team's win chance | For | Against |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for _, e, o, home, x, win, plus, minus, mine in sorted(rows, key=lambda r: -r[0]):
        L.append(f"| {e['web_name']} ({S.club[e['team']]}, {X.POS[e['element_type']]}{'' if mine else ', not ours'}) | {o} {'home' if home else 'away'} | {x[0]:.1f} | {x[1]:.1f} | {100 * win:.0f}% | {', '.join(plus) or '-'} | {', '.join(minus) or '-'} |")
    return "\n".join(L) + "\n"


def backtest(S, first=6):
    last = max(g for g, _ in S.xg)
    print(f"GW{first}-{last}; lower is better. outcome = log loss of win/draw/loss, goals = log loss of the scores, cs = Brier score of clean sheets")
    base = None
    for w in (0, .25, .5, .75, 1, 1.25):
        n = o = gl = cs = 0; wk = []
        for g in range(first, last + 1):
            g0 = gl
            for f in S.fx:
                if f["event"] != g or not S.done(f) or f["team_h"] not in S.lambdas(g):
                    continue
                lh, la = S.adjusted(f["team_h"], g, w); a, b = f["team_h_score"], f["team_a_score"]
                r = outcome(lh, la); o -= math.log(r[0] if a > b else r[1] if a == b else r[2])
                gl += lh - a * math.log(lh) + math.lgamma(a + 1) + la - b * math.log(la) + math.lgamma(b + 1)
                cs += ((math.exp(-la) - (b == 0)) ** 2 + (math.exp(-lh) - (a == 0)) ** 2) / 2; n += 1
            wk.append(gl - g0)
        base = base or wk
        print(f"weight {w:<4} n {n} outcome {o / n:.4f} goals {gl / n:.4f} cs {cs / n:.4f} weeks better {sum(a < b for a, b in zip(wk, base))}/{len(wk)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["sheet", "backtest"])
    ap.add_argument("--gw", type=int); ap.add_argument("--names", default=""); ap.add_argument("--out")
    ap.add_argument("--provisional", action="store_true", help="count matches the FPL has not closed yet")
    a = ap.parse_args()
    if a.provisional:
        X.PROVISIONAL = True
    S = Season()
    if a.cmd == "backtest":
        backtest(S)
    else:
        text = sheet(S, a.gw or S.next_gw, [n.strip() for n in a.names.split(",") if n.strip()], None)
        if a.out:
            os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True); open(a.out, "w").write(text)
        print(text)
