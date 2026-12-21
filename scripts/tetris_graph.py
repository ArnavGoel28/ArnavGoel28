#!/usr/bin/env python3
"""Render a GitHub contribution calendar as an animated Tetris board, with snowfall.

The year's calendar (7 rows x ~53 weeks) is tiled into tetrominoes. Each piece
spawns at the top of the well, drifts sideways, rotates and drops in discrete
steps into its slot. When the board is full every row clears with a "TETRIS!"
flash, and the loop restarts. Every cell keeps its own contribution colour.

Usage:
  GITHUB_TOKEN=... python scripts/tetris_graph.py --user ArnavGoel28 --out assets
  python scripts/tetris_graph.py --input contrib.json --out assets   # offline
"""
import argparse
import datetime as dt
import json
import os
import random
import urllib.request
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from brand import grid_glow  # noqa: E402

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


def to_grid(days):
    """Return grid[row][col] = level (None outside the calendar), rows = Sun..Sat."""
    days = sorted(days, key=lambda d: d["date"])
    first = dt.date.fromisoformat(days[0]["date"])
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)  # back to Sunday
    cols = (dt.date.fromisoformat(days[-1]["date"]) - start).days // 7 + 1
    grid = [[None] * cols for _ in range(7)]
    for d in days:
        off = (dt.date.fromisoformat(d["date"]) - start).days
        grid[off % 7][off // 7] = d["level"]
    return grid


def hover_stops(data, grid, n=5):
    """Pick the busiest days, spread across the year, ordered left to right."""
    days = sorted(data["days"], key=lambda d: d["date"])
    first = dt.date.fromisoformat(days[0]["date"])
    start = first - dt.timedelta(days=(first.weekday() + 1) % 7)
    scored = []
    for d in days:
        off = (dt.date.fromisoformat(d["date"]) - start).days
        score = d.get("count", d["level"])
        if score > 0:
            scored.append((score, off % 7, off // 7, d))
    scored.sort(key=lambda x: -x[0])
    picked = []
    for score, r, c, d in scored:
        if all(abs(c - pc) >= 5 for _, pc, _, _ in picked):
            day = dt.date.fromisoformat(d["date"])
            when = day.strftime("%b ") + str(day.day)
            if "count" in d:
                label = f'{d["count"]} contribution{"s" if d["count"] != 1 else ""} on {when}'
            else:
                label = f"busy day · {when}"
            picked.append((r, c, label, score))
        if len(picked) == n:
            break
    return sorted(picked, key=lambda p: p[1])


def streaks(days):
    lv = [d["level"] > 0 for d in sorted(days, key=lambda d: d["date"])]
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
            options = [(k, s) for k, rots in SHAPES.items() for s in rots if fits(s, r, c)]
            if options:
                kind, shape = rng.choice(options)
            else:
                kind, shape = "X", next(s for s in SMALLS if fits(s, r, c))
            cells = [(r + dr, c + dc) for dr, dc in shape]
            for rr, cc in cells:
                owner[rr][cc] = len(pieces)
            pieces.append({"kind": kind, "cells": cells})
    return pieces


# ---------- render -----------------------------------------------------------

THEMES = {
    "dark": dict(bg="#0d1117", well="#0d1117", frame="#21262d", text="#e6edf3",
                 muted="#8b949e", accent="#39d353", flash="#ffffff", snow="#ffffff",
                 fall="#39d353", empty="#2b3139", gridline="#ffffff14", ice="#7cc6ff", tip="#1f2937", tiptext="#e6edf3",
                 lv=["#2b3139", "#0e4429", "#006d32", "#26a641", "#39d353"]),
    "light": dict(bg="#ffffff", well="#f6f8fa", frame="#d0d7de", text="#1f2328",
                  muted="#59636e", accent="#1a7f37", flash="#ffffff", snow="#c5ccd4",
                  fall="#2da44e", empty="#d6dbe0", gridline="#1f232814", ice="#0969da", tip="#24292f", tiptext="#ffffff",
                  lv=["#d6dbe0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]),
}
CELL, GAP = 12, 3
CLASSIC = {"I": "#22d3ee", "O": "#facc15", "T": "#a855f7", "S": "#22c55e",
           "Z": "#ef4444", "L": "#f97316", "J": "#3b82f6", "X": "#94a3b8"}
P = CELL + GAP


def render(data, theme, seed):
    t = THEMES[theme]
    grid = to_grid(data["days"])
    rows, cols = len(grid), len(grid[0])
    rng = random.Random(seed)
    pieces = tile(grid, rng)
    now, best = streaks(data["days"])

    pad, title_h, sky = 22, 46, 78
    bw = cols * P - GAP
    well_x, well_y = pad, title_h
    board_y = well_y + sky
    hud_x = well_x + bw + 26
    W = hud_x + 150 + pad
    H = board_y + rows * P - GAP + 34

    n = len(pieces)
    stagger, fall = 0.10, 0.9
    build = n * stagger + fall
    stops = hover_stops(data, grid)
    hold, clear, rest = 1.2 + 1.25 * len(stops), 1.4, 0.8
    T = round(build + hold + clear + rest, 2)
    pct = lambda s: f"{min(100.0, 100 * s / T):.3f}%"
    clear_at = build + hold

    css, body = [], []
    css.append(f"""
.mono{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.pc,.flake,.sway{{transform-box:fill-box;transform-origin:center;will-change:transform}}
.flake{{animation:fall linear infinite}}
.sway{{animation:sway ease-in-out infinite alternate}}
@keyframes fall{{from{{transform:translateY(-20px)}}to{{transform:translateY({H + 20}px)}}}}
@keyframes sway{{from{{transform:translateX(-6px)}}to{{transform:translateX(6px)}}}}
.row{{opacity:0;animation:rowflash {T}s linear infinite}}
.tetris{{opacity:0;transform-box:fill-box;transform-origin:center;animation:tetris {T}s ease-out infinite}}
@keyframes tetris{{0%,{pct(clear_at)}{{opacity:0;transform:scale(.6)}}
{pct(clear_at + .25)}{{opacity:1;transform:scale(1.12)}}{pct(clear_at + 1.2)}{{opacity:1;transform:scale(1)}}
{pct(clear_at + 1.6)},100%{{opacity:0;transform:scale(1)}}}}
""")

    # pieces
    for i, p in enumerate(pieces):
        r0 = min(r for r, _ in p["cells"])
        c0 = min(c for _, c in p["cells"])
        drop = board_y + r0 * P - well_y + 2 * P       # from just above the well
        dx = rng.randint(-4, 4) * P
        rot = rng.choice([0, 90, -90, 180]) if p["kind"] not in "OX" else 0
        a = i * stagger
        b = a + fall
        css.append(
            f"@keyframes p{i}{{0%,{pct(a)}{{opacity:0;transform:translate({dx}px,-{drop}px) rotate({rot}deg)}}"
            f"{pct(a + .01)}{{opacity:1;transform:translate({dx}px,-{drop}px) rotate({rot}deg);animation-timing-function:cubic-bezier(.45,0,.55,1)}}"
            f"{pct(a + fall * .35)}{{opacity:1;transform:translate(0px,-{drop * .55:.0f}px) rotate(0deg);animation-timing-function:cubic-bezier(.55,0,1,.45)}}"
            f"{pct(b)},{pct(clear_at + .45)}{{opacity:1;transform:translate(0,0) rotate(0deg)}}"
            f"{pct(clear_at + 1.0)},100%{{opacity:0;transform:translate(0,0) scale(.2)}}}}"
            f".p{i}{{animation:p{i} {T}s linear infinite}}")
        lock = pct(b)
        css.append(f"@keyframes c{i}{{0%,{pct(b - .02)}{{opacity:1}}{pct(b + .35)},100%{{opacity:0}}}}"
                   f"@keyframes f{i}{{0%,{pct(b - .02)}{{opacity:0}}{pct(b + .35)},100%{{opacity:1}}}}")
        cs = set(p["cells"])
        hot, cold = [], []
        for r, c in p["cells"]:
            x, y, col = well_x + c * P, board_y + r * P, t["lv"][grid[r][c]]
            w = CELL + (GAP if (r, c + 1) in cs else 0)
            h = CELL + (GAP if (r + 1, c) in cs else 0)
            hot.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{t["fall"]}"/>'
                       f'<rect x="{x + 2}" y="{y + 2}" width="{CELL - 4}" height="{CELL - 4}" rx="1" fill="#fff" fill-opacity=".18"/>')
            cold.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{col}"/>'
                        f'<path d="M{x + 2} {y + CELL - 2}V{y + 2}H{x + CELL - 2}" fill="none" '
                        f'stroke="#fff" stroke-opacity=".22" stroke-width="1.2"/>')
        g = [f'<g class="pc p{i}">',
             f'<g style="animation:c{i} {T}s linear infinite">{"".join(hot)}</g>',
             f'<g style="animation:f{i} {T}s linear infinite;opacity:0">{"".join(cold)}</g>']
        g.append("</g>")
        body.append("".join(g))

    bgcells = "".join(
        f'<rect x="{well_x + c * P}" y="{board_y + r * P}" width="{CELL}" height="{CELL}" rx="2" fill="{t["empty"]}"/>'
        for r in range(rows) for c in range(cols) if grid[r][c] is not None)
    body.insert(0, bgcells)

    # line-clear flashes
    for r in range(rows):
        s = clear_at + r * 0.05
        css.append(f"@keyframes rf{r}{{0%,{pct(s)}{{opacity:0}}{pct(s + .12)}{{opacity:.85}}"
                   f"{pct(s + .3)}{{opacity:.1}}{pct(s + .42)}{{opacity:.7}}{pct(s + .7)},100%{{opacity:0}}}}")
        body.append(f'<rect class="row" style="animation-name:rf{r}" x="{well_x - 3}" '
                    f'y="{board_y + r * P - 1}" width="{bw + 6}" height="{CELL + 2}" rx="2" fill="{t["flash"]}"/>')
    body.append(f'<text class="tetris mono" x="{well_x + bw / 2}" y="{board_y + rows * P / 2 + 9}" '
                f'text-anchor="middle" font-size="30" font-weight="700" fill="{t["accent"]}" '
                f'letter-spacing="6" stroke="{t["bg"]}" stroke-width="5" paint-order="stroke">TETRIS!</text>')

    # simulated hover: a cursor visits the busiest days, ring + GitHub-style tooltip
    if stops:
        h0, dwell = build + 0.6, 1.25
        cx = lambda c: well_x + c * P + CELL / 2
        cy = lambda r: board_y + r * P + CELL / 2
        kf = [f"0%,{pct(h0 - .3)}{{transform:translate({cx(stops[0][1]) + 60}px,{cy(stops[0][0]) + 40}px);opacity:0}}"]
        for k, (r, c, _, _) in enumerate(stops):
            a = h0 + k * dwell
            kf.append(f"{pct(a)},{pct(a + dwell - .35)}{{transform:translate({cx(c)}px,{cy(r)}px);opacity:1}}")
        end = h0 + len(stops) * dwell
        kf.append(f"{pct(end)},100%{{transform:translate({cx(stops[-1][1]) + 50}px,{cy(stops[-1][0]) + 30}px);opacity:0}}")
        css.append("@keyframes cur{" + "".join(kf) + "}"
                   f".cur{{animation:cur {T}s cubic-bezier(.45,0,.25,1) infinite}}")
        ring = (f'<rect x="{-CELL / 2 - 3}" y="{-CELL / 2 - 3}" width="{CELL + 6}" height="{CELL + 6}" rx="3" '
                f'fill="none" stroke="{t["text"]}" stroke-width="1.6"/>'
                f'<rect x="{-CELL / 2 - 6}" y="{-CELL / 2 - 6}" width="{CELL + 12}" height="{CELL + 12}" rx="5" '
                f'fill="none" stroke="{t["accent"]}" stroke-opacity=".45" stroke-width="2"/>')
        arrow = (f'<path transform="translate(4,5)" d="M0 0V15L4 11L7 18L9.6 17L6.7 10.2L12 10Z" '
                 f'fill="{t["text"]}" stroke="{t["bg"]}" stroke-width="1.2" stroke-linejoin="round"/>')
        body.append(f'<g class="cur" style="opacity:0">{ring}{arrow}</g>')
        for k, (r, c, label, _) in enumerate(stops):
            a = h0 + k * dwell
            w = 14 + 6.6 * len(label)
            x = min(max(cx(c) - w / 2, well_x - 4), well_x + bw + 4 - w)
            y = cy(r) - CELL / 2 - 36
            css.append(f"@keyframes tt{k}{{0%,{pct(a + .15)}{{opacity:0;transform:translateY(4px)}}"
                       f"{pct(a + .3)},{pct(a + dwell - .4)}{{opacity:1;transform:translateY(0)}}"
                       f"{pct(a + dwell - .25)},100%{{opacity:0;transform:translateY(0)}}}}")
            body.append(f'<g style="animation:tt{k} {T}s ease-out infinite;opacity:0">'
                        f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="24" rx="6" fill="{t["tip"]}" stroke="{t["frame"]}"/>'
                        f'<path d="M{cx(c) - 5:.0f} {y + 24:.0f}l5 5 5-5z" fill="{t["tip"]}"/>'
                        f'<text class="mono" x="{x + w / 2:.0f}" y="{y + 16:.0f}" text-anchor="middle" font-size="11" '
                        f'fill="{t["tiptext"]}">{label}</text></g>')

    # HUD
    def stat(y, label, val):
        return (f'<text class="mono" x="{hud_x}" y="{y}" font-size="10" fill="{t["muted"]}" letter-spacing="2">{label}</text>'
                f'<text class="mono" x="{hud_x}" y="{y + 20}" font-size="18" font-weight="700" fill="{t["text"]}">{val}</text>')
    hud = [stat(well_y + 14, "CONTRIBUTIONS", f'{data["total"]:,}'),
           stat(well_y + 56, "CURRENT STREAK", f"{now}d"),
           stat(well_y + 98, "LONGEST STREAK", f"{best}d"),
           f'<text class="mono" x="{hud_x}" y="{well_y + 140}" font-size="10" fill="{t["muted"]}" letter-spacing="2">NEXT</text>']
    nxt = ["T", "S", "L", "I", "O", "Z", "J"]
    seg = T / len(nxt)
    for k, kind in enumerate(nxt):
        cells = BASE[kind]
        a, b = k * seg, (k + 1) * seg
        css.append(f"@keyframes n{k}{{0%,{pct(a)}{{opacity:0}}{pct(a + .01)},{pct(b)}{{opacity:1}}"
                   f"{pct(b + .01)},100%{{opacity:0}}}}")
        g = [f'<g style="animation:n{k} {T}s linear infinite;opacity:0">']
        for r, c in cells:
            x, y = hud_x + c * P, well_y + 150 + r * P
            g.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{t["fall"]}"/>')
        hud.append("".join(g) + "</g>")

    # month labels
    months, last = [], None
    start = dt.date.fromisoformat(min(d["date"] for d in data["days"]))
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    for c in range(cols):
        m = (start + dt.timedelta(weeks=c)).strftime("%b")
        if m != last and c < cols - 2:
            months.append(f'<text class="mono" x="{well_x + c * P}" y="{board_y + rows * P + 14}" '
                          f'font-size="10" fill="{t["muted"]}">{m}</text>')
        last = m

    # snow
    srng = random.Random(7)
    snow = []
    for _ in range(150):
        x, rr = srng.uniform(0, W), srng.choice([0.6, 0.8, 1.0, 1.2, 1.5])
        dur, sway = srng.uniform(9, 20), srng.uniform(2.5, 5)
        snow.append(f'<g class="flake" style="animation-duration:{dur:.1f}s;animation-delay:-{srng.uniform(0, dur):.1f}s">'
                    f'<g class="sway" style="animation-duration:{sway:.1f}s;animation-delay:-{srng.uniform(0, sway):.1f}s">'
                    f'<circle cx="{x:.0f}" cy="0" r="{rr}" fill="{t["snow"]}" opacity="{srng.uniform(.45, 1):.2f}"/></g></g>')

    # snow caps on the well frame
    x0, x1, y0 = well_x - 8, well_x + bw + 8, well_y + 1
    d, x = [f"M{x0} {y0}"], x0
    while x < x1:
        step = srng.uniform(18, 46)
        nx = min(x1, x + step)
        d.append(f"Q{(x + nx) / 2:.0f} {y0 - srng.uniform(2, 6.5):.1f} {nx:.0f} {y0 - srng.uniform(0, 1.5):.1f}")
        x = nx
    d.append(f"L{x1} {y0 + 2}L{x0} {y0 + 2}Z")
    caps = f'<path d="{" ".join(d)}" fill="{t["snow"]}" opacity=".75"/>'

    gdefs, gcss, gbody = grid_glow(dict(grid=t["gridline"], green=t["accent"], ice=t["ice"]),
                                   W, H, 9, "tt", cell=24, r=170, dur=18)
    css.append(gcss)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution graph rebuilt as a Tetris game">
<style>{"".join(css)}</style>
<defs>{gdefs}</defs><rect width="{W}" height="{H}" rx="14" fill="{t["bg"]}"/>{gbody}
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{t["frame"]}"/>
<text class="mono" x="{pad}" y="29" font-size="12" fill="{t["accent"]}" letter-spacing="2">CONTRIB.TETRIS</text>
<text class="mono" x="{pad + 140}" y="29" font-size="12" fill="{t["muted"]}">rebuilt daily from {data["days"][0]["date"][:4]}–{data["days"][-1]["date"][:4]} commits</text>
<rect x="{well_x - 8}" y="{well_y}" width="{bw + 16}" height="{board_y - well_y + rows * P + 4}" rx="6" fill="{t["well"]}" fill-opacity=".72" stroke="{t["frame"]}"/>
<clipPath id="well"><rect x="{well_x - 8}" y="{well_y}" width="{bw + 16}" height="{board_y - well_y + rows * P + 4}" rx="6"/></clipPath>
<g clip-path="url(#well)">{"".join(body)}</g>
{caps}
{"".join(months)}
{"".join(hud)}
{"".join(snow)}
</svg>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--user", default=os.environ.get("GITHUB_REPOSITORY_OWNER"))
    ap.add_argument("--input")
    ap.add_argument("--out", default="assets")
    a = ap.parse_args()
    data = json.load(open(a.input)) if a.input else fetch(a.user, os.environ["GITHUB_TOKEN"])
    seed = data["days"][-1]["date"]  # new piece layout every day
    os.makedirs(a.out, exist_ok=True)
    for theme in THEMES:
        with open(os.path.join(a.out, f"tetris-{theme}.svg"), "w") as f:
            f.write(render(data, theme, seed))


if __name__ == "__main__":
    main()
