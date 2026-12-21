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
                 snow="#ffffff", hill1="#161b22", hill2="#1c2430", hill3="#232d3b"),
    "light": dict(bg="#ffffff", surface="#f6f8fa", line="#d0d7de", text="#1f2328", muted="#59636e",
                  green="#1a7f37", green2="#2da44e", ice="#0969da", amber="#9a6700", red="#cf222e",
                  snow="#b8c4d0", hill1="#f6f8fa", hill2="#eaeef2", hill3="#dde3ea"),
}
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


# ---------- section header ----------------------------------------------------
def header(p, idx, title, caption, seed):
    W, H = 900, 64
    scss, flakes = snow(p, W, H, 10, seed, 1.1)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
<style>{scss}
.sweep{{animation:sweep 6s cubic-bezier(.65,0,.35,1) infinite}}
@keyframes sweep{{0%{{transform:translateX(-180px)}}100%{{transform:translateX({W}px)}}}}
.dot{{animation:dot 2.4s ease-in-out infinite}}@keyframes dot{{50%{{opacity:.25}}}}
</style>
<defs><linearGradient id="gl" x1="0" x2="1"><stop offset="0" stop-color="{p["green"]}" stop-opacity="0"/>
<stop offset=".5" stop-color="{p["green"]}"/><stop offset="1" stop-color="{p["ice"]}" stop-opacity="0"/></linearGradient></defs>
<text x="0" y="36" font-family="{MONO}" font-size="14" fill="{p["green"]}" letter-spacing="1">{idx}</text>
<text x="28" y="36" font-family="{MONO}" font-size="14" fill="{p["line"]}">/</text>
<text x="44" y="37" font-family="{SANS}" font-size="23" font-weight="650" fill="{p["text"]}">{escape(title)}</text>
<circle class="dot" cx="{W - 8}" cy="31" r="3.5" fill="{p["green"]}"/>
<text x="{W - 20}" y="36" text-anchor="end" font-family="{MONO}" font-size="12" fill="{p["muted"]}">{escape(caption)}</text>
<rect x="0" y="54" width="{W}" height="1" fill="{p["line"]}"/>
<rect class="sweep" x="0" y="53" width="180" height="3" rx="1.5" fill="url(#gl)"/>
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
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(name)}: {escape(desc)}">
<style>{scss}
.trace{{stroke-dasharray:90 {per - 90};animation:trace 7s linear infinite;animation-delay:-{seed % 7}s}}
@keyframes trace{{to{{stroke-dashoffset:-{per}}}}}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{p["surface"]}" stroke="{p["line"]}"/>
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
<style>{scss}
.h1{{animation:drift 60s linear infinite}}.h2{{animation:drift 90s linear infinite}}.h3{{animation:drift 140s linear infinite}}
@keyframes drift{{to{{transform:translateX(-{W}px)}}}}
.glow{{animation:glow 4s ease-in-out infinite}}@keyframes glow{{50%{{opacity:.45}}}}
</style>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{p["bg"]}"/><stop offset="1" stop-color="{p["surface"]}"/></linearGradient>
<linearGradient id="aur" x1="0" x2="1"><stop offset="0" stop-color="{p["green"]}" stop-opacity="0"/><stop offset=".35" stop-color="{p["green"]}" stop-opacity=".35"/>
<stop offset=".7" stop-color="{p["ice"]}" stop-opacity=".3"/><stop offset="1" stop-color="{p["ice"]}" stop-opacity="0"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<path class="glow" d="M0 40 C240 4 420 62 640 30 S1000 6 1200 34" fill="none" stroke="url(#aur)" stroke-width="18" stroke-linecap="round" opacity=".8"/>
<g class="h3"><path d="{hills(1, 146, 34, 160)}" fill="{p["hill3"]}"/></g>
<g class="h2"><path d="{hills(2, 156, 24, 120)}" fill="{p["hill2"]}"/></g>
<g class="h1"><path d="{hills(3, 166, 14, 90)}" fill="{p["hill1"]}"/></g>
<text x="{W / 2}" y="84" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="650" fill="{p["text"]}">Thanks for stopping by.</text>
<text x="{W / 2}" y="108" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{p["muted"]}">profile rebuilt nightly by GitHub Actions · the Tetris board and writing feed update themselves</text>
{flakes}
</svg>'''


SECTIONS = [
    ("featured", "01", "Featured work", "6 projects"),
    ("now", "02", "Right now", "updated Dec 2026"),
    ("toolbox", "03", "Toolbox", "what I ship with"),
    ("record", "04", "Track record", "internships · hackathons"),
    ("tetris", "05", "This year, as Tetris", "live from my commits"),
    ("writing", "06", "Latest writing", "via Medium"),
    ("connect", "07", "Let's talk", "open to remote roles"),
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
            open(f"assets/h-{slug}-{theme}.svg", "w").write(header(p, idx, title, cap, i))
        for i, (slug, name, tags, desc, stack, lang) in enumerate(CARDS):
            open(f"assets/card-{slug}-{theme}.svg", "w").write(card(p, name, tags, desc, stack, lang, i + 3))
        open(f"assets/footer-{theme}.svg", "w").write(footer(p))
