#!/usr/bin/env python3
"""Generate the profile's static brand assets: section headers, project cards, footer.

One palette drives everything (frost + GitHub green), in dark and light variants.
Run:  python scripts/brand.py   ->  writes into assets/
"""
import random
import textwrap
from html import escape

PALETTES = {
    "dark": dict(bg="#0d1117", surface="#161b22", line="#30363d", text="#e6edf3", muted="#8b949e",
                 green="#39d353", green2="#26a641", ice="#7cc6ff", amber="#f2a541", red="#f85149",
                 snow="#ffffff", grid="#ffffff14", hill1="#161b22", hill2="#1c2430", hill3="#232d3b"),
    "light": dict(bg="#ffffff", surface="#f6f8fa", line="#d0d7de", text="#1f2328", muted="#59636e",
                  green="#1a7f37", green2="#2da44e", ice="#0969da", amber="#9a6700", red="#cf222e",
                  snow="#b8c4d0", grid="#1f232814", hill1="#f6f8fa", hill2="#eaeef2", hill3="#dde3ea"),
}
GRID_ENABLED = False  # grid + drifting glow layer (switched off)
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def snow(p, w, h, n, seed, rmax=1.4):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        x, r = rng.uniform(0, w), rng.choice([.6, .8, 1.0, 1.2, rmax])
        d, s = rng.uniform(6, 14), rng.uniform(2.5, 4.5)
        out.append(f'<g class="fl" style="animation-duration:{d:.1f}s;animation-delay:-{rng.uniform(0, d):.1f}s">'
                   f'<g class="sw" style="animation-duration:{s:.1f}s;animation-delay:-{rng.uniform(0, s):.1f}s">'
                   f'<circle cx="{x:.0f}" cy="0" r="{r}" fill="{p["snow"]}" opacity="{rng.uniform(.4, .95):.2f}"/></g></g>')
    css = (f".fl{{animation:fl linear infinite}}.sw{{animation:sw ease-in-out infinite alternate}}"
           f"@keyframes fl{{from{{transform:translateY(-6px)}}to{{transform:translateY({h + 6}px)}}}}"
           f"@keyframes sw{{from{{transform:translateX(-4px)}}to{{transform:translateX(4px)}}}}")
    return css, "".join(out)


def grid_glow(p, W, H, seed, uid, cell=24, r=150, dur=None, strength=.75):
    """Light grid over the panel background, plus a drifting 'cursor' spotlight that
    makes nearby grid lines glow. Returns (defs, css, body)."""
    if not GRID_ENABLED:
        return "", "", ""
    rng = random.Random(seed)
    dur = dur or rng.uniform(13, 19)
    pts = [(rng.uniform(.08, .92) * W, rng.uniform(.15, .85) * H) for _ in range(6)]
    n = len(pts)
    kf = "".join(f"{100 * i / n:.1f}%{{transform:translate({x:.0f}px,{y:.0f}px)}}" for i, (x, y) in enumerate(pts))
    kf += f"100%{{transform:translate({pts[0][0]:.0f}px,{pts[0][1]:.0f}px)}}"
    css = (f"@keyframes sp{uid}{{{kf}}}.sp{uid}{{animation:sp{uid} {dur:.1f}s ease-in-out infinite;"
           f"animation-delay:-{rng.uniform(0, dur):.1f}s}}")
    defs = (f'<pattern id="gr{uid}" width="{cell}" height="{cell}" patternUnits="userSpaceOnUse">'
            f'<path d="M{cell} 0H0V{cell}" fill="none" stroke="{p["grid"]}" stroke-width="1"/></pattern>'
            f'<pattern id="gb{uid}" width="{cell}" height="{cell}" patternUnits="userSpaceOnUse">'
            f'<path d="M{cell} 0H0V{cell}" fill="none" stroke="{p["green"]}" stroke-width="1.2"/>'
            f'<rect x="-1.5" y="-1.5" width="3" height="3" fill="{p["ice"]}"/></pattern>'
            f'<radialGradient id="rg{uid}"><stop offset="0" stop-color="#fff" stop-opacity="1"/>'
            f'<stop offset=".55" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="rh{uid}"><stop offset="0" stop-color="{p["green"]}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{p["green"]}" stop-opacity="0"/></radialGradient>'
            f'<mask id="mk{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}">'
            f'<g class="sp{uid}"><circle r="{r}" fill="url(#rg{uid})"/></g></mask>')
    body = (f'<rect width="{W}" height="{H}" fill="url(#gr{uid})"/>'
            f'<g class="sp{uid}"><circle r="{r * 1.2:.0f}" fill="url(#rh{uid})"/></g>'
            f'<rect width="{W}" height="{H}" fill="url(#gb{uid})" mask="url(#mk{uid})" opacity="{strength}"/>')
    return defs, css, body


# ---------- section header ----------------------------------------------------
def header(p, idx, title, caption, seed):
    W, H = 900, 72
    scss, flakes = snow(p, W, H, 10, seed, 1.1)
    gdefs, gcss, gbody = grid_glow(p, W, H, seed + 50, f"h{seed}", r=110)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
<style>{scss}{gcss}
.sweep{{animation:sweep 6s cubic-bezier(.65,0,.35,1) infinite}}
@keyframes sweep{{0%{{transform:translateX(-180px)}}100%{{transform:translateX({W}px)}}}}
.dot{{animation:dot 2.4s ease-in-out infinite}}@keyframes dot{{50%{{opacity:.25}}}}
</style>
<defs><linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="{p["green"]}" stop-opacity="0"/>
<stop offset=".5" stop-color="{p["green"]}"/><stop offset="1" stop-color="{p["ice"]}" stop-opacity="0"/></linearGradient>{gdefs}</defs>
<rect width="{W}" height="{H}" fill="{p["bg"]}"/>{gbody}
<text x="0" y="36" font-family="{MONO}" font-size="14" fill="{p["green"]}" letter-spacing="1">{idx}</text>
<text x="28" y="36" font-family="{MONO}" font-size="14" fill="{p["line"]}">/</text>
<text x="44" y="37" font-family="{SANS}" font-size="23" font-weight="650" fill="{p["text"]}">{escape(title)}</text>
<circle class="dot" cx="{W - 8}" cy="31" r="3.5" fill="{p["green"]}"/>
<text x="{W - 20}" y="36" text-anchor="end" font-family="{MONO}" font-size="12" fill="{p["muted"]}">{escape(caption)}</text>
<rect x="0" y="56" width="{W}" height="1" fill="{p["line"]}"/>
<rect class="sweep" x="0" y="55" width="180" height="3" rx="1.5" fill="url(#gl)"/>
{flakes}
</svg>'''


# ---------- project card --------------------------------------------------------
LANG_DOT = {"Python": "#3572A5", "TypeScript": "#3178c6", "AWS": "#ff9900", "Docker": "#2496ed"}


def card(p, name, tags, desc, stack, lang, seed):
    W, H = 440, 176
    lines = textwrap.wrap(desc, 56)[:3]
    tag_svg, x = [], W - 18
    for t in reversed(tags):
        w = 9 + 7.2 * len(t)
        x -= w
        tag_svg.append(f'<rect x="{x:.0f}" y="20" width="{w:.0f}" height="20" rx="10" fill="none" stroke="{p["green"]}" stroke-opacity=".55"/>'
                       f'<text x="{x + w / 2:.0f}" y="34" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{p["green"]}">{t}</text>')
        x -= 6
    desc_svg = "".join(f'<text x="22" y="{78 + i * 20}" font-family="{SANS}" font-size="13.5" fill="{p["muted"]}">{escape(l)}</text>'
                       for i, l in enumerate(lines))
    per = 2 * (W + H) - 40
    scss, flakes = snow(p, W, H, 7, seed, 1.0)
    gdefs, gcss, gbody = grid_glow(p, W, H, seed + 70, f"c{seed}", cell=22, r=120, strength=.4)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(name)}: {escape(desc)}">
<style>{scss}{gcss}
.trace{{stroke-dasharray:90 {per - 90};animation:trace 7s linear infinite;animation-delay:-{seed % 7}s}}
@keyframes trace{{to{{stroke-dashoffset:-{per}}}}}
</style>
<defs>{gdefs}<clipPath id="cc{seed}"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/></clipPath></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{p["surface"]}"/>
<g clip-path="url(#cc{seed})">{gbody}</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="none" stroke="{p["line"]}"/>
<rect class="trace" x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="none" stroke="{p["green"]}" stroke-width="1.6" stroke-linecap="round"/>
<g transform="translate(22,21)" fill="none" stroke="{p["muted"]}" stroke-width="1.4"><path d="M2 1h10l4 4v12H2z"/><path d="M5 7h8M5 10.5h8M5 14h5"/></g>
<text x="46" y="36" font-family="{SANS}" font-size="18" font-weight="650" fill="{p["text"]}">{escape(name)}</text>
{"".join(tag_svg)}
{desc_svg}
<circle cx="27" cy="{H - 26}" r="5" fill="{LANG_DOT.get(lang, p["ice"])}"/>
<text x="40" y="{H - 22}" font-family="{MONO}" font-size="11.5" fill="{p["muted"]}">{escape(stack)}</text>
<text x="{W - 20}" y="{H - 22}" text-anchor="end" font-family="{MONO}" font-size="11.5" fill="{p["ice"]}">view repo →</text>
{flakes}
</svg>'''


# ---------- footer ----------------------------------------------------------------
def footer(p):
    W, H = 1200, 170
    scss, flakes = snow(p, W, H, 70, 99, 1.6)
    gdefs, gcss, gbody = grid_glow(p, W, H, 301, "ft", r=170)

    def hills(seed, base, amp, step):
        rng = random.Random(seed)
        pts, x = [f"M0 {H}", f"L0 {base}"], 0
        while x < W * 2:
            nx = x + step
            pts.append(f"Q{x + step / 2:.0f} {base - rng.uniform(amp * .4, amp):.0f} {nx:.0f} {base - rng.uniform(0, amp * .3):.0f}")
            x = nx
        pts.append(f"L{W * 2} {H}Z")
        return " ".join(pts)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Thanks for visiting">
<style>{scss}{gcss}
.h1{{animation:drift 60s linear infinite}}.h2{{animation:drift 90s linear infinite}}.h3{{animation:drift 140s linear infinite}}
@keyframes drift{{to{{transform:translateX(-{W}px)}}}}
.glow{{animation:glow 4s ease-in-out infinite}}@keyframes glow{{50%{{opacity:.45}}}}
</style>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["bg"]}"/><stop offset="1" stop-color="{p["surface"]}"/></linearGradient>
<linearGradient id="aur" x1="0" x2="1"><stop offset="0" stop-color="{p["green"]}" stop-opacity="0"/><stop offset=".35" stop-color="{p["green"]}" stop-opacity=".35"/>
<stop offset=".7" stop-color="{p["ice"]}" stop-opacity=".3"/><stop offset="1" stop-color="{p["ice"]}" stop-opacity="0"/></linearGradient></defs>
{"<defs>" + gdefs + "</defs>"}<rect width="{W}" height="{H}" fill="url(#sky)"/>{gbody}
<path class="glow" d="M0 40 C240 4 420 62 640 30 S1000 6 1200 34" fill="none" stroke="url(#aur)" stroke-width="18" stroke-linecap="round" opacity=".8"/>
<g class="h3"><path d="{hills(1, 146, 34, 160)}" fill="{p["hill3"]}"/></g>
<g class="h2"><path d="{hills(2, 156, 24, 120)}" fill="{p["hill2"]}"/></g>
<g class="h1"><path d="{hills(3, 166, 14, 90)}" fill="{p["hill1"]}"/></g>
<text x="{W / 2}" y="84" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="650" fill="{p["text"]}">Thanks for stopping by.</text>
<text x="{W / 2}" y="108" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{p["muted"]}">profile rebuilt nightly by GitHub Actions · the Tetris board updates itself</text>
{flakes}
</svg>'''


def panel(p, rows, seed, uid, key_w, H=None, title_col=None):
    """Two-column grid panel. rows: list of (key, value, value2/None)."""
    W = 900
    lh = 30 if not any(r[2] for r in rows) else 46
    H = H or 34 + lh * len(rows) + 10
    scss, flakes = snow(p, W, H, 14, seed, 1.1)
    gdefs, gcss, gbody = grid_glow(p, W, H, seed + 90, uid, r=150, strength=.5)
    out = []
    for i, (k, v, v2) in enumerate(rows):
        y = 44 + i * lh
        out.append(f'<text x="28" y="{y}" font-family="{MONO}" font-size="13" fill="{p["green"]}">{escape(k)}</text>'
                   f'<text x="{key_w}" y="{y}" font-family="{SANS}" font-size="14.5" font-weight="600" fill="{p["text"]}">{escape(v)}</text>')
        if v2:
            out.append(f'<text x="{key_w}" y="{y + 19}" font-family="{SANS}" font-size="13" fill="{p["muted"]}">{escape(v2)}</text>')
        if i < len(rows) - 1:
            out.append(f'<rect x="28" y="{y + lh - (16 if v2 else 12)}" width="{W - 56}" height="1" fill="{p["line"]}" opacity=".6"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(" ; ".join(r[0] + ": " + r[1] for r in rows))}">
<style>{scss}{gcss}
.blink{{{{animation:bl 1.1s steps(1) infinite}}}}@keyframes bl{{{{50%{{{{opacity:0}}}}}}}}
</style>
<defs>{gdefs}<clipPath id="pc{uid}"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/></clipPath></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{p["surface"]}"/>
<g clip-path="url(#pc{uid})">{gbody}</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="none" stroke="{p["line"]}"/>
{"".join(out)}
<rect class="blink" x="{W - 34}" y="{H - 26}" width="8" height="14" fill="{p["green"]}"/>
{flakes}
</svg>'''


NOW_ROWS = [
    ("role", "Remote intern @ NR Eternal Technologies", None),
    ("stack", "FastAPI · Node.js · microservices · CI/CD on AWS and GCP", None),
    ("building", "DevVerse, an AI-native engineering-intelligence platform", None),
    ("community", "Technical Mentor @ GDG On Campus LNMIIT", None),
    ("studying", "evals · AI system design · AI security · distributed systems", None),
    ("open_source", "Target: GSoC 2027 · reading mesa and mesa-llm", None),
    ("long_term", "SRE agents that watch, reason about and repair infrastructure", None),
]
RECORD_ROWS = [
    ("Jun 2026 → now", "Remote Intern · NR Eternal Technologies", "FastAPI and Node.js microservices, CI/CD on AWS and GCP"),
    ("Jan → Feb 2026", "Software Engineering Intern · Mentox Labs", "Backend middleware; automated unit and integration tests with pytest"),
    ("ongoing", "Technical Mentor · GDG On Campus LNMIIT", "Workshops and mentoring for the campus developer community"),
    ("hackathons", "SIH 2025 (VedAI) · Winter Hacks 2026 · Innodata AI · Agentic Cinema", "Built and shipped under hackathon deadlines"),
    ("dsa", "Daily C++ practice", "Solutions logged in NeetCode-Submissions"),
]


# ---------- project card, nmap style ----------------------------------------------
NMAP = {
    "loop-agents": ("10.28.0.11", "0.012s", [("8000/tcp", "http", "FastAPI REST API (uvicorn)")], "LangGraph · Groq · writer → reviewer → reviser"),
    "cineops-guard": ("10.28.0.12", "0.018s", [("8080/tcp", "http", "Cloud Run service"), ("3000/tcp", "http", "Grafana dashboard")], "Google ADK agent · compliance gate"),
    "task-factory": ("10.28.0.13", "0.021s", [("2375/tcp", "docker", "Docker (task sandboxes)")], "Gemini · Harbor 0.25 · pallets/click"),
    "khandani-nuskha": ("10.28.0.14", "0.034s", [("443/tcp", "https", "AWS transcription pipeline")], "Python · AWS · Winter Hacks 2026"),
    "kalasarthi": ("10.28.0.15", "0.027s", [("443/tcp", "https", "web app (TypeScript)")], "offline-first · multilingual · voice"),
    "scholarmate": ("10.28.0.16", "0.015s", [("8501/tcp", "http", "Streamlit app")], "LangChain · FAISS · Llama 3 via Groq"),
}


NMAP_DESC = {'loop-agents': 'Self-correcting agent loop: a writer drafts, a reviewer grades, a reviser fixes it until it passes.', 'cineops-guard': 'Safety gate for film shoots: no stunt scene is approved without a compliance check.', 'task-factory': 'Turns a real repo into validated, resumable coding tasks for an agent benchmark.', 'khandani-nuskha': 'Turns a home-cooking video into a written recipe a first-time cook can follow.', 'kalasarthi': 'AI marketplace for Indian artisans, with voice navigation and product stories from photos.', 'scholarmate': 'Study assistant over your own documents: answers, summaries, MCQs and explanations.'}


def card_nmap(p, slug, name, desc, seed):
    ip, lat, ports, info = NMAP[slug]
    desc = NMAP_DESC[slug]
    W, H = 440, 236
    T = 9.0
    rng = random.Random(seed)
    off = rng.uniform(0, T)
    lines = textwrap.wrap(desc, 58)[:2]
    css = [f".mono{{font-family:{MONO}}}.sans{{font-family:{SANS}}}"]
    rows, k = [], 0

    def reveal(i):
        a = 0.35 + i * 0.32
        css.append(f"@keyframes r{i}{{0%,{100 * a / T:.2f}%{{opacity:0}}{100 * (a + .08) / T:.2f}%,100%{{opacity:1}}}}")
        return f'style="animation:r{i} {T}s linear infinite;animation-delay:-{off:.2f}s;opacity:0"'

    y = 70
    rows.append(f'<text class="mono" x="22" y="{y}" font-size="11.5" {reveal(k)}><tspan fill="{p["green"]}">Host is up</tspan>'
                f'<tspan fill="{p["muted"]}"> ({lat} latency).</tspan></text>'); k += 1
    y += 22
    rows.append(f'<text class="mono" x="22" y="{y}" font-size="11" fill="{p["muted"]}" {reveal(k)}>'
                f'PORT<tspan x="102">STATE</tspan><tspan x="160">SERVICE</tspan><tspan x="232">VERSION</tspan></text>'); k += 1
    for port, svc, ver in ports:
        y += 17
        rows.append(f'<text class="mono" x="22" y="{y}" font-size="11.5" fill="{p["text"]}" {reveal(k)}>{port}'
                    f'<tspan x="102" fill="{p["green"]}">open</tspan><tspan x="160">{svc}</tspan>'
                    f'<tspan x="232" fill="{p["muted"]}">{escape(ver)}</tspan></text>'); k += 1
    y += 20
    rows.append(f'<text class="mono" x="22" y="{y}" font-size="11" {reveal(k)}><tspan fill="{p["muted"]}">Service Info: </tspan>'
                f'<tspan fill="{p["ice"]}">{escape(info)}</tspan></text>'); k += 1
    y = 162
    rows.append(f'<line x1="22" y1="{y}" x2="{W - 22}" y2="{y}" stroke="{p["line"]}" stroke-dasharray="2 4"/>')
    for i, l in enumerate(lines):
        rows.append(f'<text class="sans" x="22" y="{y + 22 + i * 18}" font-size="13" fill="{p["text"]}" opacity=".88">{escape(l)}</text>')
    scss, flakes = snow(p, W, H, 7, seed, 1.0)
    css.append(scss)
    css.append(f"@keyframes scan{{0%{{transform:translateY(-10px);opacity:0}}6%{{opacity:.9}}40%{{transform:translateY({H}px);opacity:.9}}41%,100%{{opacity:0}}}}"
               f".scan{{animation:scan {T}s linear infinite;animation-delay:-{off:.2f}s}}"
               f"@keyframes pd{{50%{{opacity:.3}}}}.pd{{animation:pd 1.8s ease-in-out infinite}}")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(name)}: {escape(desc)}">
<style>{"".join(css)}</style>
<defs><linearGradient id="sl" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{p["green"]}" stop-opacity="0"/><stop offset="1" stop-color="{p["green"]}" stop-opacity=".25"/></linearGradient>
<clipPath id="cl"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10"/></clipPath></defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="{p["surface"]}" stroke="{p["line"]}"/>
<g clip-path="url(#cl)"><g class="scan"><rect x="0" y="-24" width="{W}" height="24" fill="url(#sl)"/><rect x="0" y="0" width="{W}" height="1" fill="{p["green"]}" opacity=".6"/></g></g>
<text class="mono" x="22" y="27" font-size="11" fill="{p["muted"]}">Nmap scan report for</text>
<circle class="pd" cx="{W - 24}" cy="23" r="4" fill="{p["green"]}"/>
<text class="sans" x="22" y="49" font-size="18" font-weight="650" fill="{p["text"]}">{escape(name)}<tspan class="mono" font-size="11.5" font-weight="400" fill="{p["muted"]}">  ({ip})</tspan></text>
{"".join(rows)}
<text class="mono" x="{W - 22}" y="{H - 14}" text-anchor="end" font-size="11.5" fill="{p["ice"]}">view repo →</text>
{flakes}
</svg>'''


# ---------- toolbox as systemctl -------------------------------------------------------
UNITS = [
    ("lang", "python.service", "Python 3 · primary language"),
    ("lang", "cpp.service", "C++ · DSA and competitive programming"),
    ("lang", "c.service", "C · systems and OS labs"),
    ("lang", "typescript.service", "TypeScript · web apps"),
    ("lang", "javascript.service", "JavaScript"),
    ("back", "fastapi.service", "FastAPI · REST APIs and microservices"),
    ("back", "nodejs.service", "Node.js · services"),
    ("back", "mysql.service", "MySQL · relational data"),
    ("back", "mongodb.service", "MongoDB · document data"),
    ("back", "pytest.service", "pytest · unit and integration tests"),
    ("agent", "langgraph.service", "LangGraph · multi-agent workflows"),
    ("agent", "langchain.service", "LangChain · LLM tooling"),
    ("agent", "crewai.service", "CrewAI · agent crews"),
    ("agent", "faiss.service", "FAISS · vector search for RAG"),
    ("agent", "streamlit.service", "Streamlit · AI app frontends"),
    ("infra", "docker.service", "Docker · containers"),
    ("infra", "aws.service", "AWS · cloud deploys"),
    ("infra", "gcp.service", "Google Cloud · Cloud Run"),
    ("infra", "github-actions.service", "GitHub Actions · CI/CD"),
    ("infra", "grafana.service", "Grafana · observability"),
    ("infra", "linux.service", "Linux · daily driver for dev"),
]


def toolbox(p, seed=41):
    W, lh, top = 900, 17.5, 74
    H = int(top + lh * len(UNITS) + 70)
    T = 12.0
    pc = lambda t: f"{100 * t / T:.2f}%"
    tag = {"lang": p["ice"], "back": p["green"], "agent": p["amber"], "infra": p["muted"]}
    name = {"lang": "lang ", "back": "back ", "agent": "agent", "infra": "infra"}
    css = [f".m{{font-family:{MONO};font-size:12px}}"]
    rows = []
    for i, (g, unit, desc) in enumerate(UNITS):
        a = 0.4 + i * 0.13
        b = a + 0.45
        css.append(f"@keyframes u{i}{{0%,{pc(a)}{{opacity:0}}{pc(a + .03)},{pc(11.3)}{{opacity:1}}{pc(11.7)},100%{{opacity:0}}}}"
                   f"@keyframes s{i}{{0%,{pc(b)}{{opacity:1}}{pc(b + .02)},100%{{opacity:0}}}}"
                   f"@keyframes g{i}{{0%,{pc(b)}{{opacity:0}}{pc(b + .02)},100%{{opacity:1}}}}")
        y = top + i * lh
        rows.append(
            f'<g style="animation:u{i} {T}s linear infinite;opacity:0">'
            f'<g style="animation:s{i} {T}s linear infinite"><text class="m" x="24" y="{y}" fill="{p["amber"]}">●</text>'
            f'<text class="m" x="288" y="{y}" fill="{p["amber"]}">activating</text><text class="m" x="390" y="{y}" fill="{p["amber"]}">start</text></g>'
            f'<g style="animation:g{i} {T}s linear infinite;opacity:0"><text class="m" x="24" y="{y}" fill="{p["green"]}">●</text>'
            f'<text class="m" x="288" y="{y}" fill="{p["green"]}">active</text><text class="m" x="390" y="{y}" fill="{p["green"]}">running</text></g>'
            f'<text class="m" x="40" y="{y}" fill="{p["text"]}">{unit}</text>'
            f'<text class="m" x="232" y="{y}" fill="{p["muted"]}">loaded</text>'
            f'<text class="m" x="468" y="{y}"><tspan fill="{tag[g]}">[{name[g]}]</tspan><tspan fill="{p["text"]}" fill-opacity=".85"> {escape(desc)}</tspan></text></g>')
    end = top + lh * len(UNITS) + 14
    css.append(f"@keyframes ft{{0%,{pc(3.8)}{{opacity:0}}{pc(3.85)},{pc(11.3)}{{opacity:1}}{pc(11.7)},100%{{opacity:0}}}}"
               f".bl{{animation:bl 1.1s steps(1) infinite}}@keyframes bl{{50%{{opacity:0}}}}")
    scss, flakes = snow(p, W, H, 16, seed, 1.1)
    css.append(scss)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Toolbox: {escape(", ".join(u[2].split(" · ")[0] for u in UNITS))}">
<style>{"".join(css)}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="{p["surface"]}" stroke="{p["line"]}"/>
<text class="m" x="24" y="30"><tspan fill="{p["green"]}" font-weight="700">arnav@lnmiit</tspan><tspan fill="{p["muted"]}">:</tspan><tspan fill="{p["ice"]}" font-weight="700">~</tspan><tspan fill="{p["muted"]}">$ </tspan><tspan fill="{p["text"]}">systemctl list-units --type=service --state=running</tspan></text>
<text class="m" x="40" y="54" fill="{p["muted"]}" font-weight="700">UNIT<tspan x="232">LOAD</tspan><tspan x="288">ACTIVE</tspan><tspan x="390">SUB</tspan><tspan x="468">DESCRIPTION</tspan></text>
{"".join(rows)}
<g style="animation:ft {T}s linear infinite;opacity:0">
<text class="m" x="24" y="{end}" fill="{p["muted"]}">LOAD   = Reflects whether the unit definition was properly loaded.</text>
<text class="m" x="24" y="{end + 17}" fill="{p["text"]}">{len(UNITS)} loaded units listed.</text>
<text class="m" x="24" y="{end + 38}"><tspan fill="{p["green"]}" font-weight="700">arnav@lnmiit</tspan><tspan fill="{p["muted"]}">:</tspan><tspan fill="{p["ice"]}" font-weight="700">~</tspan><tspan fill="{p["muted"]}">$ </tspan></text>
<rect class="bl" x="140" y="{end + 27}" width="8" height="14" fill="{p["green"]}"/>
</g>
{flakes}
</svg>'''


# ---------- toolbox: readable logo grid -------------------------------------------------
import json as _json
import os as _os
_ICONS = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "icons.json")))
_CLOUD = ("M6.5 19h11a4.5 4.5 0 0 0 .6-8.96A6.5 6.5 0 0 0 5.6 8.6 5.2 5.2 0 0 0 6.5 19z", "FF9900")
STACK = [
    ("Languages", [("Python", "siPython"), ("C++", "siCplusplus"), ("C", "siC"), ("TypeScript", "siTypescript"), ("JavaScript", "siJavascript")]),
    ("Backend", [("FastAPI", "siFastapi"), ("Node.js", "siNodedotjs"), ("MySQL", "siMysql"), ("MongoDB", "siMongodb"), ("pytest", "siPytest")]),
    ("AI & Agents", [("LangGraph", "siLanggraph"), ("LangChain", "siLangchain"), ("CrewAI", "siCrewai"), ("FAISS", "siMeta"), ("Streamlit", "siStreamlit")]),
    ("Cloud & DevOps", [("Docker", "siDocker"), ("AWS", None), ("Google Cloud", "siGooglecloud"), ("GitHub Actions", "siGithubactions"), ("Grafana", "siGrafana"), ("Linux", "siLinux")]),
]


def _lum(hexs):
    r, g, b = (int(hexs[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return .2126 * r + .7152 * g + .0722 * b


def toolbox_grid(p, theme, seed=41):
    W, cw, ch, gap = 900, 204, 36, 10
    x0, top = 24, 86
    rows = max(len(items) for _, items in STACK)
    H = top + rows * (ch + gap) + 14
    css = [f".s{{font-family:{SANS}}}.m{{font-family:{MONO}}}"
           f"@keyframes led{{0%,100%{{opacity:.25}}12%{{opacity:1}}30%{{opacity:.25}}}}"]
    out = []
    for ci, (label, items) in enumerate(STACK):
        x = x0 + ci * (cw + 14)
        out.append(f'<text class="s" x="{x + 2}" y="{top - 14}" font-size="12" font-weight="700" letter-spacing="1.2" fill="{p["muted"]}">{escape(label.upper())}</text>')
        for ri, (name, key) in enumerate(items):
            y = top + ri * (ch + gap)
            if key:
                path, hexs = _ICONS[key]["path"], _ICONS[key]["hex"]
            else:
                path, hexs = _CLOUD
            col = f"#{hexs}"
            if theme == "dark" and _lum(hexs) < .2:
                col = p["text"]
            if theme == "light" and _lum(hexs) > .75:
                col = "#b08800"
            delay = (ci * 0.35 + ri * 0.22) % 3.2
            out.append(
                f'<rect x="{x}" y="{y}" width="{cw}" height="{ch}" rx="8" fill="{p["bg"]}" stroke="{p["line"]}"/>'
                f'<g transform="translate({x + 11},{y + 8}) scale(.8333)"><path d="{path}" fill="{col}"/></g>'
                f'<text class="s" x="{x + 40}" y="{y + 23}" font-size="14.5" font-weight="600" fill="{p["text"]}">{escape(name)}</text>'
                f'<circle cx="{x + cw - 14}" cy="{y + ch / 2}" r="3.2" fill="{p["green"]}" style="animation:led 3.2s ease-in-out infinite;animation-delay:{delay:.2f}s;opacity:.25"/>')
    scss, flakes = snow(p, W, H, 14, seed, 1.1)
    css.append(scss)
    names = ", ".join(n for _, items in STACK for n, _ in items)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack: {escape(names)}">
<style>{"".join(css)}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="{p["surface"]}" stroke="{p["line"]}"/>
<text class="m" x="24" y="32" font-size="12.5"><tspan fill="{p["green"]}" font-weight="700">arnav@lnmiit</tspan><tspan fill="{p["muted"]}">:</tspan><tspan fill="{p["ice"]}" font-weight="700">~</tspan><tspan fill="{p["muted"]}">$ </tspan><tspan fill="{p["text"]}">ls ~/stack</tspan></text>
{"".join(out)}
{flakes}
</svg>'''


# ---------- section header as a mounted drive -------------------------------------------
MOUNTS = {
    "featured": ("/dev/nvme0n1p1", "/projects", "6 repos", "disk"),
    "toolbox": ("/dev/nvme0n1p2", "/stack", "21 tools", "disk"),
    "tetris": ("/dev/fb0", "/tetris", "framebuffer · live", "screen"),
    "connect": ("/dev/tty1", "/contact", "session open", "tty"),
}


def header_mount(p, slug, idx, title, seed):
    dev, mnt, note, kind = MOUNTS[slug]
    W, H, T = 900, 74, 8.0
    pc = lambda t: f"{100 * t / T:.2f}%"
    bw, bx = 170, W - 170 - 150
    icon = {
        "disk": f'<rect x="0" y="3" width="22" height="16" rx="3" fill="none" stroke="{p["muted"]}" stroke-width="1.5"/>'
                f'<line x1="4" y1="14" x2="13" y2="14" stroke="{p["muted"]}" stroke-width="1.5"/>'
                f'<circle class="act" cx="17.5" cy="14" r="1.8" fill="{p["green"]}"/>',
        "screen": f'<rect x="0" y="2" width="22" height="14" rx="2" fill="none" stroke="{p["muted"]}" stroke-width="1.5"/>'
                  f'<line x1="7" y1="20" x2="15" y2="20" stroke="{p["muted"]}" stroke-width="1.5"/>'
                  f'<rect class="act" x="4" y="5" width="5" height="4" fill="{p["green"]}"/><rect x="11" y="9" width="5" height="4" fill="{p["green"]}" opacity=".5"/>',
        "tty": f'<rect x="0" y="2" width="22" height="16" rx="2" fill="none" stroke="{p["muted"]}" stroke-width="1.5"/>'
               f'<path d="M4 7l3 3-3 3" fill="none" stroke="{p["green"]}" stroke-width="1.5"/><rect class="act" x="9" y="12" width="6" height="1.8" fill="{p["green"]}"/>',
    }[kind]
    css = (f".m{{font-family:{MONO}}}.s{{font-family:{SANS}}}"
           f".act{{animation:act 1.3s steps(2,end) infinite}}@keyframes act{{50%{{opacity:.15}}}}"
           f"@keyframes fill{{0%{{transform:scaleX(0)}}{pc(1.6)},100%{{transform:scaleX(1)}}}}"
           f".fill{{transform-box:fill-box;transform-origin:left;animation:fill {T}s cubic-bezier(.3,.6,.4,1) infinite}}"
           f"@keyframes st1{{0%,{pc(1.6)}{{opacity:1}}{pc(1.7)},100%{{opacity:0}}}}@keyframes st2{{0%,{pc(1.6)}{{opacity:0}}{pc(1.7)},100%{{opacity:1}}}}")
    scss, flakes = snow(p, W, H, 8, seed, 1.0)
    segs = "".join(f'<rect x="{bx + 2 + i * 8.4:.1f}" y="31" width="6.4" height="10" rx="1" fill="{p["green"]}"/>' for i in range(20))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
<style>{css}{scss}</style>
<g transform="translate(2,24)">{icon}</g>
<text class="m" x="36" y="30" font-size="11.5" fill="{p["muted"]}">{dev} <tspan fill="{p["line"]}">→</tspan> <tspan fill="{p["ice"]}">{mnt}</tspan></text>
<text class="s" x="36" y="52" font-size="23" font-weight="700" fill="{p["text"]}"><tspan fill="{p["green"]}" class="m" font-size="14" font-weight="400">{idx}  </tspan>{escape(title)}</text>
<rect x="{bx}" y="29" width="{bw}" height="14" rx="3" fill="none" stroke="{p["line"]}"/>
<g class="fill">{segs}</g>
<text class="m" x="{bx + bw + 12}" y="40" font-size="11.5" fill="{p["amber"]}" style="animation:st1 {T}s linear infinite">mounting…</text>
<text class="m" x="{bx + bw + 12}" y="40" font-size="11.5" fill="{p["green"]}" style="animation:st2 {T}s linear infinite;opacity:0">mounted ✓</text>
<text class="m" x="{bx}" y="60" font-size="11" fill="{p["muted"]}">{escape(note)}</text>
<rect x="0" y="{H - 6}" width="{W}" height="1" fill="{p["line"]}"/>
{flakes}
</svg>'''


SECTIONS = [
    ("featured", "01", "Featured work", "6 projects"),
    ("toolbox", "02", "Toolbox", "what I ship with"),
    ("tetris", "03", "This year, as Tetris", "live from my commits"),
    ("connect", "04", "Let's talk", "open to remote roles"),
]
CARDS = [
    ("loop-agents", "Loop Agents", ["agents"], "A Writer drafts, a Reviewer grades it against criteria, a Reviser fixes it, and the loop repeats until the output passes. Browser UI, REST API and CLI.", "Python · LangGraph · FastAPI · Groq", "Python"),
    ("cineops-guard", "CineOps Guard", ["agents", "reliability"], "A safety gate for film shoots: the agent can't approve a stunt scene without a compliance check, enforced in code and in the model, with live Grafana status.", "Python · Google ADK · Grafana · Cloud Run", "Python"),
    ("task-factory", "Coding Task Factory", ["evals"], "Turns a real repo (pallets/click) into validated, resumable feature-development tasks for the Harbor agent benchmark harness.", "Python · Docker · Gemini · Harbor", "Docker"),
    ("khandani-nuskha", "Khandani Nuskha", ["AWS"], "Turns a home-cooking video into a written recipe a first-time cook can follow: transcribes the audio, finds cooking cues, captures key frames.", "Python · AWS", "AWS"),
    ("kalasarthi", "KalaSarthi", ["product"], "An AI marketplace for Indian artisans: voice navigation, product stories from photos, trend spotting and a scheme assistant. Offline-first, multilingual.", "TypeScript", "TypeScript"),
    ("scholarmate", "ScholarMate", ["RAG"], "A study assistant over your own documents: answers questions, summarises, generates MCQs and explains topics, each with a confidence score.", "Python · LangChain · FAISS · Streamlit", "Python"),
]

if __name__ == "__main__":
    for theme, p in PALETTES.items():
        for i, (slug, idx, title, cap) in enumerate(SECTIONS):
            open(f"assets/v5/h-{slug}-{theme}.svg", "w").write(header_mount(p, slug, idx, title, i))
        for i, (slug, name, tags, desc, stack, lang) in enumerate(CARDS):
            open(f"assets/v5/card-{slug}-{theme}.svg", "w").write(card_nmap(p, slug, name, desc, i + 3))
        open(f"assets/v5/footer-{theme}.svg", "w").write(footer(p))
        open(f"assets/v5/toolbox-{theme}.svg", "w").write(toolbox_grid(p, theme))
