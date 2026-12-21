import random

T = 14  # seconds per incident cycle


def pct(s):
    return f"{100 * s / T:.2f}%"


def banner(th):
    bg, panel, fg, muted, a1, ok, bad, warn, grid, snow = (th[k] for k in
        "bg panel fg muted a1 ok bad warn grid snow".split())
    PX, PY, PW, PH = 690, 26, 474, 248
    nodes = {  # name: (x, y) centre, panel-local
        "gateway": (62, 98), "api": (172, 72), "auth": (172, 124),
        "cache": (290, 50), "db": (290, 98), "queue": (290, 146),
        "worker": (404, 146), "search": (404, 72),
    }
    edges = [("gateway", "api"), ("gateway", "auth"), ("api", "cache"), ("api", "db"),
             ("api", "search"), ("auth", "db"), ("api", "queue"), ("queue", "worker"),
             ("worker", "db")]
    css = [f"""
.t{{white-space:pre;font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.s{{font-family:-apple-system,"Segoe UI",Helvetica,Arial,sans-serif}}
.cursor{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.flake{{animation:fall linear infinite}}
.sway{{animation:sway ease-in-out infinite alternate}}
@keyframes fall{{from{{transform:translateY(-10px)}}to{{transform:translateY(310px)}}}}
@keyframes sway{{from{{transform:translateX(-5px)}}to{{transform:translateX(5px)}}}}
.ring{{transform-box:fill-box;transform-origin:center;opacity:0;animation:ring {T}s ease-out infinite}}
@keyframes ring{{0%,{pct(3.4)}{{opacity:0;transform:scale(.6)}}{pct(3.5)}{{opacity:.9;transform:scale(.6)}}
{pct(4.6)}{{opacity:0;transform:scale(2.4)}}{pct(4.7)}{{opacity:.9;transform:scale(.6)}}{pct(5.8)},100%{{opacity:0;transform:scale(2.4)}}}}
.dbfill{{animation:dbfill {T}s linear infinite}}
@keyframes dbfill{{0%,{pct(2)}{{fill:{panel};stroke:{grid}}}{pct(2.1)},{pct(6)}{{fill:{bad};stroke:{bad}}}
{pct(6.1)},{pct(8)}{{fill:{warn};stroke:{warn}}}{pct(8.1)},{pct(11)}{{fill:{ok};stroke:{ok}}}{pct(12)},100%{{fill:{panel};stroke:{grid}}}}}
.dbtxt{{animation:dbtxt {T}s linear infinite}}
@keyframes dbtxt{{0%,{pct(2)}{{fill:{fg}}}{pct(2.1)},{pct(11)}{{fill:{bg}}}{pct(12)},100%{{fill:{fg}}}}}
.blip{{transform-box:fill-box;transform-origin:center;animation:blip .8s ease-in-out infinite alternate}}
@keyframes blip{{to{{opacity:.35}}}}
.status{{animation:status {T}s linear infinite}}
@keyframes status{{0%,{pct(2)}{{fill:{ok}}}{pct(2.1)},{pct(6)}{{fill:{bad}}}{pct(6.1)},{pct(8)}{{fill:{warn}}}{pct(8.1)},100%{{fill:{ok}}}}}
.agent{{animation:agent {T}s cubic-bezier(.6,0,.3,1) infinite}}
@keyframes agent{{0%,{pct(2.4)}{{transform:translate(0,0)}}{pct(3.3)},{pct(8.6)}{{transform:translate(228px,-19px)}}
{pct(9.6)},100%{{transform:translate(0,0)}}}}
"""]
    # traffic dots along edges (red while the db is down)
    traffic = []
    rng = random.Random(3)
    for k, (a, b) in enumerate(edges):
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        dur = rng.uniform(1.4, 2.4)
        css.append(f"@keyframes e{k}{{from{{transform:translate({x1}px,{y1}px)}}to{{transform:translate({x2}px,{y2}px)}}}}")
        tint = f"animation:tr{k} {T}s linear infinite" if "db" in (a, b) else ""
        if tint:
            css.append(f"@keyframes tr{k}{{0%,{pct(2)}{{fill:{a1}}}{pct(2.1)},{pct(8)}{{fill:{bad}}}{pct(8.1)},100%{{fill:{a1}}}}}")
        for j in range(2):
            traffic.append(f'<g style="animation:e{k} {dur:.2f}s linear infinite;animation-delay:-{j * dur / 2:.2f}s">'
                           f'<circle r="2" fill="{a1}" style="{tint}"/></g>')

    def node(name):
        x, y = nodes[name]
        cls = ' class="dbfill"' if name == "db" else ""
        tcls = ' class="dbtxt t"' if name == "db" else ' class="t"'
        return (f'<rect{cls} x="{x - 36}" y="{y - 12}" width="72" height="24" rx="6" fill="{panel}" stroke="{grid}" stroke-width="1.5"/>'
                f'<text{tcls} x="{x}" y="{y + 4}" font-size="11" text-anchor="middle" fill="{fg}">{name}</text>')

    logs = [
        (2.1, bad, "!  alert    db p99 latency 2.4s (slo 300ms)"),
        (3.6, a1, "»  diagnose conn pool exhausted 50/50"),
        (6.1, warn, "»  act      scale pool 50→120 · shed 5% load"),
        (8.1, ok, "✓  verify   p99 180ms · resolved in 6.0s"),
    ]
    log_svg = []
    for k, (start, col, msg) in enumerate(logs):
        css.append(f"@keyframes l{k}{{0%,{pct(start)}{{opacity:0;transform:translateX(-6px)}}"
                   f"{pct(start + .3)},{pct(12)}{{opacity:1;transform:translateX(0)}}{pct(12.6)},100%{{opacity:0}}}}")
        log_svg.append(f'<text class="t" x="22" y="{186 + k * 15}" font-size="11" fill="{col}" '
                       f'style="animation:l{k} {T}s linear infinite;opacity:0">{msg}</text>')
    css.append(f"@keyframes idle{{0%,{pct(1.9)}{{opacity:1}}{pct(2)},{pct(12.6)}{{opacity:0}}{pct(12.8)},100%{{opacity:1}}}}")

    flakes = []
    srng = random.Random(11)
    for _ in range(55):
        x, r = srng.uniform(0, 1200), srng.choice([.8, 1.1, 1.5, 2, 2.4])
        d, sw = srng.uniform(8, 17), srng.uniform(1.8, 3.6)
        flakes.append(f'<g class="flake" style="animation-duration:{d:.1f}s;animation-delay:-{srng.uniform(0, d):.1f}s">'
                      f'<g class="sway" style="animation-duration:{sw:.1f}s;animation-delay:-{srng.uniform(0, sw):.1f}s">'
                      f'<circle cx="{x:.0f}" cy="0" r="{r}" fill="{snow}" opacity="{srng.uniform(.3, .85):.2f}"/></g></g>')

    edge_svg = "".join(
        f'<line x1="{nodes[a][0]}" y1="{nodes[a][1]}" x2="{nodes[b][0]}" y2="{nodes[b][1]}" stroke="{grid}" stroke-width="1.5"/>'
        for a, b in edges)
    ax, ay = 62, 150
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="300" viewBox="0 0 1200 300" role="img" aria-label="Arnav Goel: backend, agentic AI, reliability engineering. An SRE agent detects, diagnoses and fixes a database incident.">
<style>{"".join(css)}</style>
<defs><pattern id="g" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="{grid}"/></pattern>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="{bg}"/><stop offset=".5" stop-color="{bg}" stop-opacity=".85"/><stop offset="1" stop-color="{bg}" stop-opacity="0"/></linearGradient></defs>
<rect width="1200" height="300" rx="14" fill="{bg}"/><rect width="1200" height="300" rx="14" fill="url(#g)"/><rect width="1200" height="300" rx="14" fill="url(#fade)"/>
<rect x=".5" y=".5" width="1199" height="299" rx="14" fill="none" stroke="{grid}"/>
<text x="64" y="86" class="t" font-size="15" fill="{a1}" letter-spacing="2">ARNAVGOEL28 / README</text>
<text x="62" y="150" class="s" font-size="58" font-weight="700" fill="{fg}">Arnav Goel</text>
<text x="64" y="192" class="t" font-size="19" fill="{muted}">backend <tspan fill="{a1}">·</tspan> agentic AI <tspan fill="{a1}">·</tspan> reliability engineering</text>
<text x="64" y="240" class="t" font-size="15" fill="{muted}"><tspan fill="{ok}">&gt;</tspan> building agents you can trust in production<tspan class="cursor" fill="{ok}"> _</tspan></text>
<g transform="translate({PX},{PY})">
  <rect width="{PW}" height="{PH}" rx="12" fill="{panel}" stroke="{grid}"/>
  <text class="t" x="18" y="24" font-size="11" fill="{muted}">sre-agent · on-call · prod-ap-south-1</text>
  <circle class="status" cx="{PW - 22}" cy="20" r="5" fill="{ok}"/>
  <line x1="0" y1="34" x2="{PW}" y2="34" stroke="{grid}"/>
  <g transform="translate(0,6)">
    {edge_svg}
    {"".join(traffic)}
    {"".join(node(n) for n in nodes)}
    <circle class="ring" cx="{nodes['db'][0]}" cy="{nodes['db'][1]}" r="16" fill="none" stroke="{a1}" stroke-width="2"/>
  </g>
  <g class="agent"><g class="blip">
    <path d="M{ax} {ay - 8}L{ax + 8} {ay}L{ax} {ay + 8}L{ax - 8} {ay}Z" fill="{a1}"/>
  </g><text class="t" x="{ax + 13}" y="{ay + 4}" font-size="10" fill="{a1}">agent</text></g>
  <line x1="0" y1="168" x2="{PW}" y2="168" stroke="{grid}" stroke-dasharray="3 4"/>
  <text class="t" x="22" y="186" font-size="11" fill="{muted}" style="animation:idle {T}s linear infinite">·  watching 8 services · all SLOs green</text>
  {"".join(log_svg)}
</g>
{"".join(flakes)}
</svg>
'''


DARK = dict(bg="#0d1015", panel="#12161d", fg="#e8e6e1", muted="#8b929c", a1="#7cc6ff",
            ok="#3ecf8e", bad="#f25f5c", warn="#f2a541", grid="#232a35", snow="#ffffff")
LIGHT = dict(bg="#fbfaf7", panel="#f3f1ec", fg="#1d2127", muted="#5d646e", a1="#1f6fb5",
             ok="#18925c", bad="#d23f3c", warn="#c7761a", grid="#dcd8d0", snow="#9fb6cc")
for name, th in (("dark", DARK), ("light", LIGHT)):
    open(f"assets/banner-{name}.svg", "w").write(banner(th))
