import random

T = 14  # seconds per incident cycle


def pct(s):
    return f"{100 * s / T:.2f}%"


def banner(th):
    bg, panel, fg, muted, a1, ok, bad, warn, grid, snow = (th[k] for k in
        "bg panel fg muted a1 ok bad warn grid snow".split())
    PX, PY, PW, PH = 712, 46, 474, 272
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
@keyframes fall{{from{{transform:translateY(-10px)}}to{{transform:translateY(370px)}}}}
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
    W, H = 1200, 364
    boot = [
        ("muted", "[    0.000000] ", "fg", "Linux version 6.8.0-arnav (gcc 13.2.0) #2028 SMP PREEMPT_DYNAMIC"),
        ("muted", "[    0.184117] ", "fg", "lnmiit: B.Tech CSE · batch 2024–2028"),
        ("ok", "[  OK  ] ", "fg", "Started fastapi.service · backend APIs"),
        ("ok", "[  OK  ] ", "fg", "Started langgraph-agents.service · multi-agent workflows"),
        ("ok", "[  OK  ] ", "fg", "Reached target ci-cd.target · AWS / GCP pipelines"),
        ("ok", "[  OK  ] ", "fg", "Started sre-agent.service · on-call for prod"),
    ]
    col = dict(muted=muted, fg=fg, ok=ok)
    by, lh = 186, 20
    boot_svg = []
    for i, (c1, p1, c2, p2) in enumerate(boot):
        st = 0.15 + i * 0.24
        css.append(f"@keyframes b{i}{{0%,{pct(st)}{{opacity:0}}{pct(st + .04)},{pct(12.4)}{{opacity:1}}{pct(12.9)},100%{{opacity:0}}}}")
        tag = (f'<tspan fill="{muted}">[  </tspan><tspan fill="{ok}" font-weight="700">OK</tspan><tspan fill="{muted}">  ] </tspan>'
               if "OK" in p1 else f'<tspan fill="{col[c1]}">{p1}</tspan>')
        boot_svg.append(f'<text class="t" x="34" y="{by + i * lh}" font-size="12.5" style="animation:b{i} {T}s linear infinite;opacity:0">'
                        f'{tag}<tspan fill="{col[c2]}">{p2}</tspan></text>')
    py = by + len(boot) * lh + 6
    cmd = "./sre-agent --watch prod"
    cw = 7.55 * len(cmd)
    css.append(f"@keyframes pr{{0%,{pct(1.55)}{{opacity:0}}{pct(1.6)},{pct(12.4)}{{opacity:1}}{pct(12.9)},100%{{opacity:0}}}}"
               f"@keyframes ty{{0%,{pct(1.65)}{{transform:scaleX(0)}}{pct(2.05)},100%{{transform:scaleX(1)}}}}"
               f".ty{{transform-box:fill-box;transform-origin:left;animation:ty {T}s steps({len(cmd)},end) infinite}}")
    prompt = (f'<g style="animation:pr {T}s linear infinite;opacity:0">'
              f'<clipPath id="tc"><rect class="ty" x="156" y="{py - 14}" width="{cw:.0f}" height="20"/></clipPath>'
              f'<text class="t" x="34" y="{py}" font-size="12.5"><tspan fill="{ok}" font-weight="700">arnav@lnmiit</tspan>'
              f'<tspan fill="{muted}">:</tspan><tspan fill="{a1}" font-weight="700">~</tspan><tspan fill="{muted}">$ </tspan></text>'
              f'<text class="t" x="156" y="{py}" font-size="12.5" fill="{fg}" clip-path="url(#tc)">{cmd}</text>'
              f'<rect class="cursor" x="{156 + cw + 3:.0f}" y="{py - 11}" width="8" height="14" fill="{ok}"/></g>')
    PX, PY = 712, 46
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Arnav Goel: backend, agentic AI, reliability engineering. A terminal boots, then an SRE agent detects, diagnoses and fixes a database incident.">
<style>{"".join(css)}</style>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{bg}" stroke="{grid}"/>
<path d="M1 34H{W - 1}" stroke="{grid}"/>
<path d="M12.5 .5H{W - 12.5}A12 12 0 0 1 {W - .5} 12.5V34H.5V12.5A12 12 0 0 1 12.5 .5Z" fill="{panel}"/>
<circle cx="22" cy="17" r="6" fill="#ff5f57"/><circle cx="42" cy="17" r="6" fill="#febc2e"/><circle cx="62" cy="17" r="6" fill="#28c840"/>
<text class="t" x="{W / 2}" y="21" font-size="12" text-anchor="middle" fill="{muted}">arnav@lnmiit: ~ — tmux</text>
<text x="34" y="98" class="s" font-size="50" font-weight="700" fill="{fg}">Arnav Goel</text>
<text x="36" y="132" class="t" font-size="16" fill="{muted}">backend <tspan fill="{a1}">·</tspan> agentic AI <tspan fill="{a1}">·</tspan> reliability engineering</text>
<line x1="34" y1="156" x2="660" y2="156" stroke="{grid}" stroke-dasharray="2 4"/>
{"".join(boot_svg)}
{prompt}
<line x1="694" y1="35" x2="694" y2="{H - 34}" stroke="{grid}"/>
<g transform="translate({PX},{PY})">
  <rect width="{PW}" height="{PH}" rx="8" fill="{panel}" stroke="{grid}"/>
  <text class="t" x="18" y="24" font-size="11" fill="{muted}">sre-agent --watch prod · prod-ap-south-1</text>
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
<rect x="1" y="{H - 30}" width="{W - 2}" height="29" fill="{panel}"/>
<path d="M1 {H - 30}H{W - 1}V{H - 13}A12 12 0 0 1 {W - 13} {H - 1}H13A12 12 0 0 1 1 {H - 13}Z" fill="{panel}"/><line x1="1" y1="{H - 30}" x2="{W - 1}" y2="{H - 30}" stroke="{grid}"/>
<text class="t" x="16" y="{H - 11}" font-size="12" fill="{a1}" font-weight="700">[arnav]</text>
<text class="t" x="82" y="{H - 11}" font-size="12" fill="{muted}">0:boot-  <tspan fill="{fg}">1:sre-agent*</tspan>  2:projects</text>
<text class="t" x="{W - 16}" y="{H - 11}" font-size="12" fill="{muted}" text-anchor="end">"lnmiit" · prod-ap-south-1 · backend · agents · sre</text>
{"".join(flakes)}
</svg>
'''


DARK = dict(bg="#0d1117", panel="#161b22", fg="#e6edf3", muted="#8b949e", a1="#7cc6ff",
            ok="#39d353", bad="#f85149", warn="#f2a541", grid="#21262d", snow="#ffffff", gridline="#ffffff14")
LIGHT = dict(bg="#ffffff", panel="#f6f8fa", fg="#1f2328", muted="#59636e", a1="#0969da",
             ok="#1a7f37", bad="#cf222e", warn="#9a6700", grid="#d0d7de", snow="#b8c4d0", gridline="#1f232814")
for name, th in (("dark", DARK), ("light", LIGHT)):
    open(f"assets/v5/banner-term-{name}.svg", "w").write(banner(th))
