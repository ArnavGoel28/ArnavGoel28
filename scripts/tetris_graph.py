#!/usr/bin/env python3
"""Render a GitHub contribution calendar as falling blocks that settle into each day.

Active days show their count, and each month its total. The board is drawn
twice: with snow, and as a "-plain" copy without it.

Usage (from the repo root):
  GITHUB_TOKEN=... python scripts/tetris_graph.py --user ArnavGoel28
"""
import argparse
import datetime as dt
import json
import os
import random
import urllib.request

from brand import MONO, PALETTES, SANS, save, snow, svg

# ---------- data -------------------------------------------------------------

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{
date weekday contributionCount contributionLevel}}}}}}"""
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
          "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch(user, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    cal = json.load(urllib.request.urlopen(req))["data"]["user"][
        "contributionsCollection"]["contributionCalendar"]
    days = [{"date": d["date"], "level": LEVELS[d["contributionLevel"]],
             "count": d["contributionCount"]}
            for w in cal["weeks"] for d in w["contributionDays"]]
    return {"total": cal["totalContributions"], "days": days}


def first_sunday(days):
    first = dt.date.fromisoformat(days[0]["date"])
    return first - dt.timedelta(days=(first.weekday() + 1) % 7)


def to_grid(days):
    """Return grid[row][col] = day (None outside the calendar), rows = Sun..Sat."""
    start = first_sunday(days)
    cols = (dt.date.fromisoformat(days[-1]["date"]) - start).days // 7 + 1
    grid = [[None] * cols for _ in range(7)]
    for d in days:
        off = (dt.date.fromisoformat(d["date"]) - start).days
        grid[off % 7][off // 7] = d
    return grid


def streaks(days):
    lv = [d["level"] > 0 for d in days]
    best = cur = 0
    for x in lv:
        cur = cur + 1 if x else 0
        best = max(best, cur)
    now = 0
    for x in reversed(lv[:-1] if lv and not lv[-1] else lv):  # today may be empty yet
        if not x:
            break
        now += 1
    return now, best


# ---------- tiling -----------------------------------------------------------

BASE = {  # (row, col) cells
    "I": [(0, 0), (0, 1), (0, 2), (0, 3)],
    "O": [(0, 0), (0, 1), (1, 0), (1, 1)],
    "T": [(0, 0), (0, 1), (0, 2), (1, 1)],
    "L": [(0, 0), (1, 0), (2, 0), (2, 1)],
    "J": [(0, 1), (1, 1), (2, 1), (2, 0)],
    "S": [(0, 1), (0, 2), (1, 0), (1, 1)],
    "Z": [(0, 0), (0, 1), (1, 1), (1, 2)],
}
SMALL = [[(0, 0), (0, 1), (0, 2)], [(0, 0), (1, 0), (1, 1)], [(0, 0), (0, 1)],
         [(0, 0), (1, 0)], [(0, 0)]]


def rotations(cells):
    out, cur = set(), cells
    for _ in range(4):
        cur = [(c, -r) for r, c in cur]
        out.add(normalise(cur))
    return [list(s) for s in out]


def normalise(cells):
    """Anchor = lowest row, then leftmost cell -> (0, 0). Others have dr<=0."""
    ar = max(r for r, _ in cells)
    ac = min(c for r, c in cells if r == ar)
    return tuple(sorted((r - ar, c - ac) for r, c in cells))


SHAPES = {k: rotations(v) for k, v in BASE.items()}
SMALLS = [list(normalise(s)) for s in SMALL]


def tile(grid, rng):
    rows, cols = len(grid), len(grid[0])
    owner = [[None] * cols for _ in range(rows)]
    pieces = []

    def fits(cells, r, c):
        return all(0 <= r + dr < rows and 0 <= c + dc < cols
                   and grid[r + dr][c + dc] is not None and owner[r + dr][c + dc] is None
                   for dr, dc in cells)

    for r in range(rows - 1, -1, -1):          # bottom row first, like a real stack
        for c in range(cols):
            if grid[r][c] is None or owner[r][c] is not None:
                continue
            options = [s for rots in SHAPES.values() for s in rots if fits(s, r, c)]
            if options:
                shape = rng.choice(options)
            else:
                shape = next(s for s in SMALLS if fits(s, r, c))
            cells = [(r + dr, c + dc) for dr, dc in shape]
            for rr, cc in cells:
                owner[rr][cc] = len(pieces)
            pieces.append(cells)
    return pieces


# ---------- render -----------------------------------------------------------

LEVEL_COLOURS = {  # (cell, number on it), from no contributions to the busiest days
    "dark": [("#21262d", ""), ("#1d3557", "#e6edf3"), ("#2f5d8c", "#ffffff"), ("#5b9bd5", "#0d1117"), ("#a5c8f5", "#0d1117")],
    "light": [("#e7ebf0", ""), ("#c6dbf2", "#1f2328"), ("#8dbbe8", "#1f2328"), ("#3a74b5", "#ffffff"), ("#1f4f8a", "#ffffff")],
}
CELL, GAP = 15, 2
P = CELL + GAP


def render(data, theme, snowy):
    p, colours = PALETTES[theme], LEVEL_COLOURS[theme]
    days = data["days"]
    grid = to_grid(days)
    rows, cols = len(grid), len(grid[0])
    rng = random.Random(days[-1]["date"])  # new layout every day
    pieces = tile(grid, rng)

    x0, y0 = 22, 78
    W, H = x0 * 2 + cols * P - GAP, y0 + rows * P + 116
    stagger, fall, hold = 0.05, 1.1, 16
    full = len(pieces) * stagger + fall
    T = full + hold + 1.5

    def pct(s):
        return f"{100 * s / T:.2f}%"

    flake_css, flakes = snow(p["snow"], W, H, 70 if snowy else 0, 7)
    css = [flake_css, "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"]
    body = []

    def cell(r, c, colour):
        return f'<rect x="{x0 + c * P}" y="{y0 + r * P}" width="{CELL}" height="{CELL}" rx="3" fill="{colour}"/>'

    body += [cell(r, c, colours[0][0]) for r in range(rows) for c in range(cols) if grid[r][c]]
    for i, piece in enumerate(pieces):
        start, land = i * stagger, i * stagger + fall
        drop = (min(r for r, _ in piece) + 2) * P
        css.append(f"@keyframes p{i}{{0%,{pct(start)}{{opacity:0;transform:translateY(-{drop}px);animation-timing-function:ease-in-out}}"
                   f"{pct(land)},{pct(full + hold)}{{opacity:1;transform:none}}100%{{opacity:0;transform:none}}}}"
                   f"@keyframes s{i}{{0%,{pct(land)}{{opacity:0}}{pct(land + .5)},100%{{opacity:1}}}}")
        settled = []
        for r, c in piece:
            day = grid[r][c]
            colour, ink = colours[day["level"]]
            settled.append(cell(r, c, colour))
            if day["count"]:
                size = 9 if day["count"] < 100 else 7
                settled.append(f'<text x="{x0 + c * P + CELL / 2}" y="{y0 + r * P + 11}" text-anchor="middle" '
                               f'font-family="{MONO}" font-size="{size}" font-weight="600" fill="{ink}">{day["count"]}</text>')
        body.append(f'<g style="animation:p{i} {T:.2f}s linear infinite">{"".join(cell(r, c, colours[2][0]) for r, c in piece)}'
                    f'<g style="animation:s{i} {T:.2f}s linear infinite">{"".join(settled)}</g></g>')

    totals = {}
    for d in days:
        totals[d["date"][:7]] = totals.get(d["date"][:7], 0) + d["count"]
    starts = {}
    for d in days:
        date = dt.date.fromisoformat(d["date"])
        starts.setdefault(d["date"][:7], (x0 + (date - first_sunday(days)).days // 7 * P, date))
    if len(starts) > 1:  # a first month of a week or so has no room for its label
        (first, (xa, _)), (_, (xb, _)) = list(starts.items())[:2]
        if xb - xa < 2 * P:
            del starts[first]
    for month, (x, date) in starts.items():
        y = y0 + rows * P + 14
        body.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="11" fill="{p["muted"]}">{date:%b}</text>'
                    f'<text x="{x}" y="{y + 15}" font-family="{MONO}" font-size="12" font-weight="600" fill="{p["text"]}">{totals[month]}</text>')

    now, best = streaks(days)
    top = max(days, key=lambda d: d["count"])
    stats = [("Contributions", f'{data["total"]:,}'), ("Active days", sum(d["count"] > 0 for d in days)),
             ("Busiest day", f'{top["count"]} on {dt.date.fromisoformat(top["date"]):%d %b}'),
             ("Current streak", f"{now} days"), ("Longest streak", f"{best} days")]
    for i, (label, value) in enumerate(stats):
        x, y = x0 + i * (W - 2 * x0) / len(stats), H - 46
        body.append(f'<text x="{x:.0f}" y="{y}" font-family="{SANS}" font-size="12" fill="{p["muted"]}">{label}</text>'
                    f'<text x="{x:.0f}" y="{y + 25}" font-family="{SANS}" font-size="20" font-weight="650" fill="{p["text"]}">{value}</text>')

    label = "Contributions in the last year. " + ", ".join(f"{k}: {v}" for k, v in stats)
    return svg(W, H, label, "".join(css), f'''<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="8" fill="{p["bg"]}" stroke="{p["line"]}"/>
<text x="{x0}" y="30" font-family="{SANS}" font-size="15" font-weight="650" fill="{p["text"]}">Contributions in the last year</text>
{"".join(body)}
<path d="M{x0} {H - 70}H{W - x0}" stroke="{p["line"]}"/>
{flakes}''')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", required=True)
    data = fetch(ap.parse_args().user, os.environ["GITHUB_TOKEN"])
    data["days"].sort(key=lambda d: d["date"])
    for theme in PALETTES:
        save("contributions", theme, lambda snowy: render(data, theme, snowy))


if __name__ == "__main__":
    main()
