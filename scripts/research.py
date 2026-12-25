#!/usr/bin/env python3
"""Research pack: the tables behind the weekly research round (strategy/research-method.md).

Usage:
    python3 scripts/research.py all --out docs/outputs/gw17/research-pack.md
    python3 scripts/research.py positions                 # points per start by position and price group
    python3 scripts/research.py players --names Barnes    # our 15 (plus named candidates): form, chances, minutes, owners
    python3 scripts/research.py rivals                    # squad strength, chips left and what they are worth
    python3 scripts/research.py fixtures --rounds 3       # win / draw / loss and clean-sheet chance per match
    python3 scripts/research.py form --teams BOU CHE ARS  # last six league matches with chances for and against
    python3 scripts/research.py structures --plan "Isak>Calvert-Lewin" "Iwobi>Barnes" --force Gabriel
    python3 scripts/research.py history                   # our season per gameweek next to the logged choices

Inputs: the newest snapshot in data/snapshots/ (or --snapshot), the newest data/xp/xp_gw*.csv (or --xp),
data/audit/player_gw.csv (run `python3 scripts/season_audit.py extract` first), data/history/transfers_*.json and
data/gameweek_log.csv. `--provisional` also counts matches that are played but not yet confirmed by the FPL in the
fixture table; give it an xP file made the same way (`XP_PROVISIONAL=1 python3 scripts/xp_model.py --out <dir>`).

Read-only: it writes nothing except the --out file. The tables are evidence for the research document. They are
not a decision: the minutes gate, the press conferences and Erik decide. Chip and squad values assume a manager
picks exactly what the model would pick, so read them as an upper bound.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import math
import os
import statistics as st
import sys
from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import wc_solver as W  # noqa: E402
import xp_model as M  # noqa: E402

POS = {1: "GK", 2: "DEF", 3: "MID", 4: "FWD"}
ORDER = ("GK", "DEF", "MID", "FWD")
BANDS = ((0.0, 4.9), (5.0, 5.9), (6.0, 7.4), (7.5, 9.4), (9.5, 99.0))
CHIP = {"wildcard": "Wildcard", "freehit": "Free Hit", "bboost": "Bench Boost", "3xc": "Triple Captain"}
NICK = {"1218083": "R.W."}  # two managers share a first name; the log calls this one R.W.
UK, NL = ZoneInfo("Europe/London"), ZoneInfo("Europe/Amsterdam")
CUMULATIVE = ("minutes", "starts", "goals_scored", "assists", "clean_sheets", "goals_conceded", "bonus", "saves",
              "defensive_contribution", "expected_goals", "expected_assists", "expected_goals_conceded")
# Solver settings for the what-if squads and chip values: eight gameweeks, mild decay, the bench barely counts.
HORIZON, DECAY, BENCH_W = 8, 0.92, 0.05


def band_label(lo: float, hi: float) -> str:
    if lo == 0:
        return f"under £{hi + 0.1:.1f}m"
    return f"£{lo:.1f}m and up" if hi > 50 else f"£{lo:.1f}m to £{hi:.1f}m"


def md_table(headers: list, rows: list) -> str:
    out = ["| " + " | ".join(str(h) for h in headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    out += ["| " + " | ".join("" if c is None else str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def parse_time(t: str) -> datetime:
    return datetime.fromisoformat(t.replace("Z", "+00:00"))


class Ctx:
    """Everything the tables share: snapshot, xP table, names, our squad and the league."""

    def __init__(self, snapshot: str | None, xp: str | None, provisional: bool):
        self.snap_path = snapshot or M.latest_snapshot()
        self.s = json.load(open(self.snap_path))
        self.b = self.s["bootstrap"]
        self.els = {e["id"]: e for e in self.b["elements"]}
        self.team = {t["id"]: t["short_name"] for t in self.b["teams"]}
        self.team_id = {v: k for k, v in self.team.items()}
        self.events = {e["id"]: e for e in self.b["events"]}
        self.next_gw = next(e["id"] for e in self.b["events"] if e["is_next"])
        self.last_gw = self.next_gw - 1
        self.provisional = provisional
        self.xp_path = xp or W.latest(os.path.join(ROOT, "data", "xp", "xp_gw*.csv"))
        self.rows, self.gws = W.load_xp(self.xp_path)
        self.by_id = {int(r["id"]): r for r in self.rows}
        self.by_name = defaultdict(list)
        for r in self.rows:
            self.by_name[r["name"]].append(r)
        self.me = str(self.s["entry"]["id"])
        self.my_ids = [p["element"] for p in self.s["picks"]["picks"]]
        self.standings = {str(r["entry"]): r for r in self.s["league"]["standings"]["results"]}
        self.rivals = {k: v for k, v in self.s["rivals"].items() if k != self.me}
        self._matches = None

    def manager(self, entry: str) -> str:
        if entry == self.me:
            return "Us"
        return NICK.get(entry) or self.standings[entry]["player_name"].split()[0]

    def fixtures(self) -> list:
        """The fixture list; with --provisional a played but unconfirmed match counts as finished."""
        if not self.provisional:
            return self.s["fixtures"]
        return [dict(f, finished=bool(f["finished"] or f.get("finished_provisional"))) for f in self.s["fixtures"]]

    def stamp(self) -> str:
        last = self.events.get(self.last_gw, {})
        state = "final" if last.get("data_checked") else "provisional, not yet confirmed by the FPL"
        in_repo = os.path.abspath(self.xp_path).startswith(os.path.abspath(os.path.join(ROOT, "data", "xp")) + os.sep)
        xp_note = "" if in_repo else " (a run outside the repo, see --xp)"
        return (f"Snapshot `{os.path.basename(self.snap_path)}` · xP `{os.path.basename(self.xp_path)}`{xp_note} · "
                f"next deadline GW{self.next_gw} · GW{self.last_gw} is {state}.")

    def matches(self) -> list:
        """One row per player per gameweek from data/audit/player_gw.csv (season totals turned into per-match numbers)."""
        if self._matches is not None:
            return self._matches
        path = os.path.join(ROOT, "data", "audit", "player_gw.csv")
        if not os.path.exists(path):
            raise SystemExit("data/audit/player_gw.csv is missing: run `python3 scripts/season_audit.py extract` first")
        by = defaultdict(dict)
        for r in csv.DictReader(open(path)):
            by[int(r["element"])][int(r["gw"])] = r
        out = []
        for el, per_gw in by.items():
            prev = None
            for gw in sorted(per_gw):
                r = per_gw[gw]
                if prev is None and gw != 1:
                    prev = r  # first sight of a player who arrived mid-season: no difference to take yet
                    continue
                if prev is not None and gw != int(prev["gw"]) + 1:
                    prev = r  # a gap in the snapshots: skip rather than spread two matches over one row
                    continue
                d = {k: float(r[k]) - (float(prev[k]) if prev is not None else 0.0) for k in CUMULATIVE}
                out.append({"gw": gw, "el": el, "name": r["name"], "team": r["team"], "pos": POS[int(r["pos"])],
                            "price": float(r["price"]), "pts": int(float(r["event_points"])), **d})
                prev = r
        self._matches = out
        return out

    # --- squads and the solver -------------------------------------------------------------------------------
    def horizon(self, n: int = HORIZON) -> list:
        return self.gws[:n]

    def pool(self, extra: set | None = None) -> list:
        """Candidates for a from-scratch squad: the best by xP per position plus the cheapest fillers."""
        keep = set(extra or ())
        for pos, n in (("GK", 14), ("DEF", 45), ("MID", 55), ("FWD", 25)):
            ranked = sorted((r for r in self.rows if r["pos"] == pos and W.TAG_RANK[r["tag"]] >= W.TAG_RANK["likely"]),
                            key=lambda r: -float(r["xp_total"]))
            keep |= {int(r["id"]) for r in ranked[:n]}
            cheap = sorted((r for r in self.rows if r["pos"] == pos), key=lambda r: (r["price"], -float(r["xp_total"])))
            keep |= {int(r["id"]) for r in cheap[:4]}
        return [r for r in self.rows if int(r["id"]) in keep]

    def best_xi(self, ids, gws):
        """Best eleven plus captain from a fixed 15, per gameweek."""
        return W.solve(self.rows, gws, 999, "out", BENCH_W, DECAY, [], [], 15, fixed_ids=set(ids), label="fixed")[:3]

    def build(self, budget, gws, cand=None, locks=(), bans=(), bench_w=BENCH_W, decay=DECAY):
        return W.solve(cand or self.pool(), gws, budget, "out", bench_w, decay, list(locks), list(bans), 3, label="free")[:3]

    @staticmethod
    def points(xi, cap, gws) -> dict:
        return {g: sum(r[f"xp_gw{g}"] for r in xi[g]) + cap[g][f"xp_gw{g}"] for g in gws}

    def sell_value(self) -> float:
        """What our 15 fetch when sold (purchase price plus half the profit, rounded down) plus the bank."""
        buy = {}
        for t in sorted(self.s["transfers"], key=lambda t: t["time"]):
            buy[t["element_in"]] = t["element_in_cost"]
        total = 0
        for i in self.my_ids:
            now = self.els[i]["now_cost"]
            b = buy.get(i, now)
            total += b + (now - b) // 2 if now > b else now
        return round((total + self.s["history"]["current"][-1]["bank"]) / 10, 1)

    def owners(self, element: int) -> list:
        """Rivals who own a player; * marks a bench place in their last line-up."""
        out = []
        for rid, r in self.rivals.items():
            for p in r["picks"]["picks"]:
                if p["element"] == element:
                    out.append(self.manager(rid) + ("*" if p["position"] > 11 else ""))
        return out


# --- positions ------------------------------------------------------------------------------------------------
def cmd_positions(ctx: Ctx, a) -> str:
    starts = [m for m in ctx.matches() if m["starts"] >= 1]
    out = ["## Points by position and price", "", ctx.stamp(), "",
           "**Points per match started, by the player's price at the time** (number of starts in brackets):", ""]
    rows = []
    for pos in ORDER:
        row = [pos]
        for lo, hi in BANDS:
            x = [m["pts"] for m in starts if m["pos"] == pos and lo <= m["price"] <= hi]
            row.append(f"{st.mean(x):.2f} ({len(x)})" if x else "")
        allp = [m for m in starts if m["pos"] == pos]
        row.append(f"{st.mean(m['pts'] for m in allp):.2f}")
        row.append(f"{st.mean(m['pts'] for m in allp) / st.mean(m['price'] for m in allp):.2f}")
        rows.append(row)
    out.append(md_table(["Position"] + [band_label(*b) for b in BANDS] + ["All", "Points per start per £m"], rows))

    played = max(e["id"] for e in ctx.b["events"] if e["finished"] or e["is_current"])
    min_starts = max(5, round(0.6 * played))
    regular = defaultdict(list)
    for e in ctx.els.values():
        if e["starts"] >= min_starts:
            regular[POS[e["element_type"]]].append((e["web_name"], e["now_cost"] / 10, e["total_points"] / e["starts"],
                                                    e["starts"], e["total_points"]))
    out += ["", f"**Regular starters ({min_starts}+ starts), points per start by price today** "
                "(number of players, then the best three):", ""]
    rows, slopes = [], []
    for pos in ORDER:
        players = regular[pos]
        row = [pos]
        for lo, hi in BANDS:
            x = [p for p in players if lo <= p[1] <= hi]
            if not x:
                row.append("")
                continue
            best = ", ".join(f"{p[0]} {p[2]:.1f}" for p in sorted(x, key=lambda p: -p[2])[:3])
            row.append(f"{sum(p[4] for p in x) / sum(p[3] for p in x):.1f} ({len(x)}): {best}")
        rows.append(row)
        if len(players) >= 3:  # weighted least squares of points per start on price
            sw = sum(p[3] for p in players)
            mx, my = sum(p[3] * p[1] for p in players) / sw, sum(p[3] * p[2] for p in players) / sw
            sxx = sum(p[3] * (p[1] - mx) ** 2 for p in players)
            if sxx > 0:
                slopes.append(f"{pos} {sum(p[3] * (p[1] - mx) * (p[2] - my) for p in players) / sxx:+.2f}")
    out.append(md_table(["Position"] + [band_label(*b) for b in BANDS], rows))
    out += ["", "Each extra £1.0m buys this many points per start among regular starters: " + ", ".join(slopes) + ".",
            "Caution: prices follow points, so a player who scored well now costs more. The tables show where the "
            "points were, not a law."]
    out += ["", "**Top scorers per position** (points, price, points per start, rivals who own him):", ""]
    rows = []
    for pos in ORDER:
        top = sorted((e for e in ctx.els.values() if POS[e["element_type"]] == pos), key=lambda e: -e["total_points"])[:6]
        rows.append([pos, "; ".join(
            f"{e['web_name']} {e['total_points']} (£{e['now_cost'] / 10:.1f}m, {e['total_points'] / max(1, e['starts']):.1f}, "
            f"{len(ctx.owners(e['id']))}/{len(ctx.rivals)}{' ours' if e['id'] in ctx.my_ids else ''})" for e in top)])
    out.append(md_table(["Position", "Top six"], rows))
    return "\n".join(out)


# --- players --------------------------------------------------------------------------------------------------
def cmd_players(ctx: Ctx, a) -> str:
    ids = list(ctx.my_ids)
    for name in a.names or []:
        found = [int(r["id"]) for r in ctx.by_name.get(name, [])]
        if not found:
            raise SystemExit(f"no player called {name} in {os.path.basename(ctx.xp_path)}")
        ids += [i for i in found if i not in ids]
    per = defaultdict(dict)
    for m in ctx.matches():
        per[m["el"]][m["gw"]] = m
    last6 = list(range(ctx.last_gw - 5, ctx.last_gw + 1))
    gws3 = ctx.gws[:3]
    rows = []
    for i in sorted(ids, key=lambda i: (ORDER.index(ctx.by_id[i]["pos"]), -sum(ctx.by_id[i][f"xp_gw{g}"] for g in gws3))):
        e, r = ctx.els[i], ctx.by_id[i]
        owners = ctx.owners(i)
        rows.append([
            f"{e['web_name']} ({ctx.team[e['team']]}, {r['pos']})" + ("" if i in ctx.my_ids else " candidate"),
            f"£{e['now_cost'] / 10:.1f}m",
            ", ".join(str(per[i][g]["pts"]) if g in per[i] else "-" for g in last6),
            f"{e['goals_scored']} / {float(e['expected_goals']):.1f}",
            f"{e['assists']} / {float(e['expected_assists']):.1f}",
            ", ".join(str(int(per[i][g]["minutes"])) if g in per[i] else "-" for g in last6[1:]),
            " + ".join(f"{r[f'xp_gw{g}']:.1f}" for g in gws3) + f" = {sum(r[f'xp_gw{g}'] for g in gws3):.1f}",
            " ".join(r["fixtures"].split(" ")[:3]),
            f"{e['yellow_cards']}",
            f"{len(owners)}/{len(ctx.rivals)}" + (": " + ", ".join(owners) if owners else ""),
            (e["news"] or "")[:60],
        ])
    head = ["Player", "Price", f"Points GW{last6[0]}-{last6[-1]}", "Goals / xG", "Assists / xA", "Minutes, last five",
            f"Expected points GW{gws3[0]}-{gws3[-1]}", "Fixtures", "Yellow cards", "Rivals who own him (* = bench)", "News"]
    return "\n".join(["## Our 15 and the candidates", "", ctx.stamp(), "", md_table(head, rows), "",
                      "The model has no home and away difference per player and does not price a ban for yellow cards."])


# --- rivals ---------------------------------------------------------------------------------------------------
def free_transfers(history: list, chips: list) -> int:
    """Estimate: one a week, saved up to five, back to one after a Wildcard or Free Hit week."""
    reset = {c["event"] for c in chips if c["name"] in ("wildcard", "freehit")}
    ft = 1
    for r in history:
        if r["event"] < 2:
            continue
        ft = 1 if r["event"] in reset else min(5, max(0, ft - r["event_transfers"]) + 1)
    return ft


def chips_left(ctx: Ctx, chips: list) -> tuple[list, int]:
    """Chips a manager can still play in the window that holds the next gameweek, and that window's last gameweek."""
    window = [c for c in ctx.b["chips"] if c["start_event"] <= ctx.next_gw <= c["stop_event"]]
    left = [c["name"] for c in window
            if not any(u["name"] == c["name"] and c["start_event"] <= u["event"] <= c["stop_event"] for u in chips)]
    return [n for n in CHIP if n in left], max((c["stop_event"] for c in window), default=ctx.next_gw)


def cmd_rivals(ctx: Ctx, a) -> str:
    gws = ctx.horizon()
    my_total = ctx.standings[ctx.me]["total"]
    entries = [ctx.me] + sorted(ctx.rivals, key=lambda k: -ctx.standings[k]["total"])
    table, notes, strength = [], [], {}
    for rid in entries:
        r = ctx.s["rivals"].get(rid) or {"history": ctx.s["history"], "picks": ctx.s["picks"]}
        hist, chips = r["history"]["current"], r["history"]["chips"]
        ids = [p["element"] for p in r["picks"]["picks"]]
        squad, xi, cap = ctx.best_xi(ids, gws)
        cur = ctx.points(xi, cap, gws)
        strength[rid] = sum(cur.values()) / len(gws)
        left, last = chips_left(ctx, chips)
        budget = round(r["picks"]["entry_history"]["value"] / 10 - 1.0, 1)  # about what the squad fetches when sold
        worth = []
        if "wildcard" in left:
            sq, wxi, wcap = ctx.build(budget, gws)
            gain = sum(ctx.points(wxi, wcap, gws).values()) - sum(cur.values())
            new = {int(x["id"]) for x in sq}
            worth.append(f"Wildcard +{gain:.0f} over {len(gws)} gameweeks")
            notes.append(f"- **{ctx.manager(rid)}'s wildcard on the model:** in " +
                         ", ".join(x["name"] for x in sq if int(x["id"]) not in ids) + "; out " +
                         ", ".join(ctx.by_id[i]["name"] for i in ids if i not in new and i in ctx.by_id) + ".")
        if "freehit" in left:
            gains = []
            for g in [g for g in gws if g <= last][:3]:
                _, fxi, fcap = ctx.build(budget, [g], bench_w=0.0, decay=1.0)
                gains.append(ctx.points(fxi, fcap, [g])[g] - cur[g])
            if gains:
                worth.append(f"Free Hit +{min(gains):.0f} to +{max(gains):.0f} in its week")
        g0 = gws[0]
        if "bboost" in left:
            worth.append(f"Bench Boost +{sum(x[f'xp_gw{g0}'] for x in squad if x not in xi[g0]):.0f}")
        if "3xc" in left:
            worth.append(f"Triple Captain +{cap[g0][f'xp_gw{g0}']:.0f}")
        moves, hours = [], []
        path = os.path.join(ROOT, "data", "history", f"transfers_{rid}.json")
        for t in (json.load(open(path)) if os.path.exists(path) else []):
            if t["event"] in ctx.events:
                hours.append((parse_time(ctx.events[t["event"]]["deadline_time"]) - parse_time(t["time"])).total_seconds() / 3600)
            if t["event"] == ctx.last_gw:  # the newest gameweek the public data can show (see the note under the table)
                moves.append(f"{ctx.els[t['element_out']]['web_name']} out, {ctx.els[t['element_in']]['web_name']} in")
        total = ctx.standings[rid]["total"]
        table.append([
            ctx.manager(rid), total, "" if rid == ctx.me else f"{total - my_total:+d}",
            f"{strength[rid]:.1f}", ", ".join(CHIP[c] for c in left) or "none", "; ".join(worth),
            free_transfers(hist, chips), f"£{hist[-1]['bank'] / 10:.1f}m",
            f"{sum(h['event_transfers'] for h in hist)} ({sum(h['event_transfers_cost'] for h in hist)} points paid)",
            f"{st.median(hours):.0f}" if hours else "", "; ".join(moves) or "none",
        ])
    head = ["Manager", "Total", "Gap to us", f"Squad strength a week (GW{gws[0]}-{gws[-1]})", "Chips left",
            "What they are worth on the model", "Free transfers (estimate)", "Bank", "Transfers this season",
            "Usual hours before the deadline", f"Transfers made for GW{ctx.last_gw}"]
    return "\n".join([
        "## The league: squad strength and chips", "", ctx.stamp(), "", md_table(head, table), "",
        "Squad strength is the expected points of the best eleven plus captain per gameweek. Chip values assume the "
        "manager picks exactly the model's squad: an upper bound. The FPL publishes a gameweek's transfers, chips and "
        f"picks only once its deadline has passed, so nothing here says what a manager has done for GW{ctx.next_gw}: "
        "that is read after the deadline. Never write that a rival has not moved yet.", ""] + notes)


# --- fixtures -------------------------------------------------------------------------------------------------
def outcome(lam_h: float, lam_a: float) -> tuple[float, float, float]:
    """Home win, draw, away win from two independent Poisson scores."""
    def p(k, lam):
        return math.exp(-lam) * lam ** k / math.factorial(k)
    w = d = l = 0.0
    for i in range(11):
        for j in range(11):
            q = p(i, lam_h) * p(j, lam_a)
            if i > j:
                w += q
            elif i == j:
                d += q
            else:
                l += q
    return w, d, l


def cmd_fixtures(ctx: Ctx, a) -> str:
    strengths, gpg = M.team_strengths(ctx.b, ctx.fixtures())
    mine = Counter(ctx.team[ctx.els[i]["team"]] for i in ctx.my_ids)
    out = ["## Fixtures on the model", "", ctx.stamp(), ""]
    for gw in range(ctx.next_gw, ctx.next_gw + a.rounds):
        dl = parse_time(ctx.events[gw]["deadline_time"])
        out += [f"**GW{gw}**, deadline {dl.astimezone(UK):%a %d %b %H:%M} UK / {dl.astimezone(NL):%H:%M} NL", ""]
        rows = []
        for f in sorted((f for f in ctx.s["fixtures"] if f["event"] == gw), key=lambda f: f["kickoff_time"] or ""):
            h, aw = f["team_h"], f["team_a"]
            lam_h = strengths[h]["att"] * strengths[aw]["def"] * gpg * M.HOME_FACTOR
            lam_a = strengths[aw]["att"] * strengths[h]["def"] * gpg / M.HOME_FACTOR
            w, d, l = outcome(lam_h, lam_a)
            ko = parse_time(f["kickoff_time"]) if f["kickoff_time"] else None
            ours = ", ".join(f"{t} x{mine[t]}" for t in (ctx.team[h], ctx.team[aw]) if mine[t])
            rows.append([f"{ko.astimezone(UK):%a %H:%M} / {ko.astimezone(NL):%H:%M}" if ko else "to be set",
                         f"{ctx.team[h]} v {ctx.team[aw]}", f"{lam_h:.1f} - {lam_a:.1f}",
                         f"{w * 100:.0f}%", f"{d * 100:.0f}%", f"{l * 100:.0f}%",
                         f"{math.exp(-lam_a) * 100:.0f}% / {math.exp(-lam_h) * 100:.0f}%", ours])
        out += [md_table(["Kick-off UK / NL", "Match", "Expected goals", "Home win", "Draw", "Away win",
                          "Clean sheet home / away", "Our players"], rows), ""]
    out.append("Team strengths blend goals, chances and the FPL's ratings (scripts/xp_model.py). Estimates, not "
               "predictions: a 50% favourite loses or draws every other time.")
    return "\n".join(out)


# --- form -----------------------------------------------------------------------------------------------------
def cmd_form(ctx: Ctx, a) -> str:
    teams = a.teams or sorted({ctx.team[ctx.els[i]["team"]] for i in ctx.my_ids})
    xg_for, xg_against = defaultdict(float), defaultdict(float)
    for m in ctx.matches():
        xg_for[(m["team"], m["gw"])] += m["expected_goals"]
        if m["minutes"] >= 90:
            xg_against[(m["team"], m["gw"])] = max(xg_against[(m["team"], m["gw"])], m["expected_goals_conceded"])
    rows = []
    for name in teams:
        tid = ctx.team_id.get(name)
        if tid is None:
            raise SystemExit(f"unknown team {name}: use the three-letter FPL name")
        games = []
        for f in sorted((f for f in ctx.s["fixtures"] if f["event"] and f["team_h_score"] is not None
                         and tid in (f["team_h"], f["team_a"]) and (f["finished"] or f.get("finished_provisional"))),
                        key=lambda f: f["event"]):
            home = f["team_h"] == tid
            gf, ga = (f["team_h_score"], f["team_a_score"]) if home else (f["team_a_score"], f["team_h_score"])
            games.append((f["event"], ctx.team[f["team_a"] if home else f["team_h"]], "H" if home else "A", gf, ga))
        last = games[-6:]

        def record(gs):
            return (f"{sum(g[3] > g[4] for g in gs)}W {sum(g[3] == g[4] for g in gs)}D {sum(g[3] < g[4] for g in gs)}L, "
                    f"goals {sum(g[3] for g in gs)}-{sum(g[4] for g in gs)}, clean sheets {sum(g[4] == 0 for g in gs)}")
        rows.append([
            name, " · ".join(f"{g[1]} ({g[2]}) {g[3]}-{g[4]}" for g in last),
            f"{sum(3 if g[3] > g[4] else 1 if g[3] == g[4] else 0 for g in last)} of {3 * len(last)}",
            f"{sum(g[3] for g in last)}-{sum(g[4] for g in last)}",
            f"{sum(xg_for[(name, g[0])] for g in last):.1f}-{sum(xg_against[(name, g[0])] for g in last):.1f}",
            sum(g[4] == 0 for g in last), record([g for g in games if g[2] == "H"]), record([g for g in games if g[2] == "A"]),
        ])
    head = ["Team", "Last six league matches (oldest first)", "Points", "Goals for-against", "Chances for-against (xG)",
            "Clean sheets", "Season at home", "Season away"]
    return "\n".join(["## Team form", "", ctx.stamp(), "", md_table(head, rows), "",
                      "League matches only. A press line such as 'winless in six' may count cup and European matches."])


# --- structures -----------------------------------------------------------------------------------------------
def cmd_structures(ctx: Ctx, a) -> str:
    gws = ctx.horizon()
    budget = a.budget or ctx.sell_value()
    pool = ctx.pool(set(ctx.my_ids))
    forwards = sorted((r for r in pool if r["pos"] == "FWD"), key=lambda r: -float(r["xp_total"]))
    star = forwards[0]["name"]

    def describe(label, squad, xi, cap):
        spend = Counter()
        for r in squad:
            spend[r["pos"]] += r["price"]
        starters = Counter(r["pos"] for g in gws for r in xi[g])
        return {"label": label, "pts": sum(ctx.points(xi, cap, gws).values()), "spend": spend,
                "shape": "-".join(f"{starters[p] / len(gws):.1f}" for p in ("DEF", "MID", "FWD")),
                "who": "; ".join(f"{p}: " + ", ".join(f"{r['name']} {r['price']}" for r in sorted(squad, key=lambda r: -r["price"])
                                                      if r["pos"] == p) for p in ORDER)}

    def free(label, keep=lambda r: True, locks=(), bans=()):
        return describe(label, *ctx.build(budget, gws, [r for r in pool if keep(r)], locks, bans))

    scenarios = [describe("Our 15 today", *ctx.best_xi(ctx.my_ids, gws))]
    if a.plan:
        ids = list(ctx.my_ids)
        for move in a.plan:
            out_name, in_name = (x.strip() for x in move.split(">"))
            out_id = next((i for i in ids if ctx.by_id[i]["name"] == out_name), None)
            if out_id is None or in_name not in ctx.by_name:
                raise SystemExit(f"cannot read the move {move}: write it as 'Out>In' with names from the xP file")
            ids[ids.index(out_id)] = int(ctx.by_name[in_name][0]["id"])
        scenarios.append(describe("Plan: " + ", ".join(m.replace(">", " out, ") + " in" for m in a.plan), *ctx.best_xi(ids, gws)))
    scenarios.append(free("Best squad from scratch"))
    scenarios.append(free(f"{star} the only forward above £7.0m",
                          lambda r: not (r["pos"] == "FWD" and r["price"] > 7.0 and r["name"] != star), [star]))
    premium = [r["name"] for r in forwards if r["price"] >= 9.0 and r["name"] != star][:1]
    if premium:
        scenarios.append(free(f"Two expensive forwards: {star} and {premium[0]}", locks=[star, premium[0]]))
    for name in a.force or []:
        scenarios.append(free(f"{name} forced in", locks=[name]))
    scenarios.append(free(f"Two forwards under £5.8m next to {star}",
                          lambda r: not (r["pos"] == "FWD" and r["price"] > 5.7 and r["name"] != star), [star]))
    scenarios.append(free(f"No {star}", bans=[star]))
    scenarios.append(free("Every defender under £5.0m", lambda r: not (r["pos"] == "DEF" and r["price"] >= 5.0)))
    base = scenarios[0]["pts"]
    rows = [[s["label"], f"{s['pts']:.1f}", "" if s is scenarios[0] else f"{s['pts'] - base:+.1f}",
             " / ".join(f"{s['spend'][p]:.1f}" for p in ORDER), s["shape"], s["who"]] for s in scenarios]
    head = ["Squad", f"Expected points GW{gws[0]}-{gws[-1]}", "Against today", "Money GK / DEF / MID / FWD",
            "Starters a week DEF-MID-FWD", "Players"]
    return "\n".join(["## What-if squads for our money", "", ctx.stamp(), "",
                      f"Budget £{budget:.1f}m (what our 15 fetch when sold, plus the bank). Expected points of the best "
                      "eleven plus captain. Differences under about 1 point a week are level.", "", md_table(head, rows)])


# --- history --------------------------------------------------------------------------------------------------
def cmd_history(ctx: Ctx, a) -> str:
    log = {}
    path = os.path.join(ROOT, "data", "gameweek_log.csv")
    if os.path.exists(path):
        log = {int(r["gw"]): r for r in csv.DictReader(open(path))}
    mine = {h["event"]: h for h in ctx.s["history"]["current"]}
    others = {rid: {h["event"]: h for h in r["history"]["current"]} for rid, r in ctx.rivals.items()}
    chips = {c["event"]: CHIP.get(c["name"], c["name"]) for c in ctx.s["history"]["chips"]}
    rows, above, league_diff = [], 0, 0.0
    for gw in sorted(mine):
        h, avg = mine[gw], ctx.events[gw]["average_entry_score"]
        scores = [o[gw]["points"] - o[gw]["event_transfers_cost"] for o in others.values() if gw in o] + [h["points"]]
        totals = [o[gw]["total_points"] for o in others.values() if gw in o] + [h["total_points"]]
        above += h["points"] - avg
        league_diff += h["points"] - st.mean(scores)
        entry = log.get(gw, {})
        lesson = (entry.get("lesson") or "").strip()
        rows.append([gw, f"{h['points']} ({avg})", f"{h['points'] - avg:+d}", f"{st.mean(scores):.0f}", f"{h['overall_rank']:,}",
                     f"{sorted(totals, reverse=True).index(h['total_points']) + 1} ({h['total_points'] - max(totals):+d})",
                     h["event_transfers"], h["points_on_bench"], chips.get(gw, ""), entry.get("captain", ""),
                     (lesson[:217] + "...") if len(lesson) > 220 else lesson])
    head = ["GW", "Points (average)", "Against the average", "League average", "World rank after",
            "League place (gap to the leader)", "Transfers", "Points on the bench", "Chip", "Captain", "What the log says"]
    return "\n".join(["## Our season per gameweek, next to the logged choices", "", ctx.stamp(), "", md_table(head, rows), "",
                      f"Season so far: {above:+d} against the overall average and {league_diff:+.0f} against the league's "
                      "average. Rows without a log entry have not had their review yet."])


COMMANDS = {"positions": cmd_positions, "players": cmd_players, "rivals": cmd_rivals, "fixtures": cmd_fixtures,
            "form": cmd_form, "structures": cmd_structures, "history": cmd_history}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("command", choices=list(COMMANDS) + ["all"])
    ap.add_argument("--snapshot", default=None, help="default: the newest in data/snapshots/")
    ap.add_argument("--xp", default=None, help="xP csv from xp_model.py (default: the newest in data/xp/)")
    ap.add_argument("--provisional", action="store_true", help="count played but unconfirmed matches in the fixture table")
    ap.add_argument("--names", nargs="*", help="players: candidates to show next to our 15")
    ap.add_argument("--teams", nargs="*", help="form: three-letter team names (default: the clubs of our 15)")
    ap.add_argument("--rounds", type=int, default=3, help="fixtures: number of gameweeks")
    ap.add_argument("--plan", nargs="*", help="structures: moves to score, each written as 'Out>In'")
    ap.add_argument("--force", nargs="*", help="structures: players to force into a from-scratch squad")
    ap.add_argument("--budget", type=float, default=None, help="structures: default is our selling value plus bank")
    ap.add_argument("--out", default=None, help="write the markdown here instead of printing it")
    args = ap.parse_args()
    context = Ctx(args.snapshot, args.xp, args.provisional)
    names = list(COMMANDS) if args.command == "all" else [args.command]
    text = "\n\n".join(COMMANDS[n](context, args) for n in names) + "\n"
    if args.command == "all":
        made = "Made by `scripts/research.py all`" + (", with played but unconfirmed matches counted (`--provisional`, "
                                                        "xP from an `XP_PROVISIONAL=1` run)" if args.provisional else "")
        text = f"# Research pack GW{context.next_gw}\n\n{made}. Evidence for the research document, not a decision.\n\n" + text
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as fh:
            fh.write(text)
        print(f"wrote {args.out} ({len(text.splitlines())} lines)")
    else:
        print(text)
