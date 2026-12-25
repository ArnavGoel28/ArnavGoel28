#!/usr/bin/env python3
"""Draw the profile's images, each with snow and as a "-plain" copy without it.

Run from the repo root:  python scripts/brand.py && python scripts/banner.py
"""
import random
import textwrap
from html import escape

OUT = "assets/v8"
PALETTES = {
    "dark": dict(bg="#0d1117", surface="#161b22", line="#30363d", text="#e6edf3", muted="#8b949e",
                 ice="#7cc6ff", blue="#8ab4f8", snow="#ffffff", hills=("#232d3b", "#1c2430", "#161b22")),
    "light": dict(bg="#ffffff", surface="#f6f8fa", line="#d0d7de", text="#1f2328", muted="#59636e",
                  ice="#0969da", blue="#3b5bb5", snow="#9fb3c8", hills=("#dde3ea", "#eaeef2", "#f6f8fa")),
}
MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def save(name, theme, draw):
    """Write the snowy and the plain copy of one image. draw(snowy) returns the SVG."""
    for snowy, suffix in ((True, ""), (False, "-plain")):
        with open(f"{OUT}/{name}-{theme}{suffix}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(draw(snowy))


def snow(colour, w, h, n, seed, rmax=1.6):
    """Return (css, svg) for n falling flakes; n=0 draws none."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        x, r = rng.uniform(0, w), rng.choice([.8, 1.0, 1.3, rmax])
        d, s = rng.uniform(7, 16) * max(1, h / 200), rng.uniform(2.5, 4.5)
        out.append(f'<g class="fl" style="animation-duration:{d:.1f}s;animation-delay:-{rng.uniform(0, d):.1f}s">'
                   f'<g class="sw" style="animation-duration:{s:.1f}s;animation-delay:-{rng.uniform(0, s):.1f}s">'
                   f'<circle cx="{x:.0f}" cy="0" r="{r}" fill="{colour}" opacity="{rng.uniform(.4, .95):.2f}"/></g></g>')
    css = (".fl{animation:fl linear infinite}.sw{animation:sw ease-in-out infinite alternate}"
           f"@keyframes fl{{from{{transform:translateY(-6px)}}to{{transform:translateY({h + 6}px)}}}}"
           "@keyframes sw{from{transform:translateX(-4px)}to{transform:translateX(4px)}}"
           "@media (prefers-reduced-motion:reduce){.fl{display:none}}")
    return css, "".join(out)


def svg(w, h, label, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{escape(label)}">\n<style>{css}</style>\n{body}\n</svg>\n')


def strip(p):
    """Transparent band of falling snow, placed between sections."""
    css, flakes = snow(p["snow"], 1200, 70, 55, 21, 2)
    return svg(1200, 70, "Falling snow", css, flakes)


def card(p, W, name, tag, desc, stack, seed, snowy):
    H = 176
    lines = textwrap.wrap(desc, W // 8)[:4]
    css, flakes = snow(p["snow"], W, H, W // 28 if snowy else 0, seed)
    tw = 18 + 7 * len(tag)
    text = "".join(f'<text x="22" y="{68 + i * 20}" font-family="{SANS}" font-size="14" fill="{p["muted"]}">{escape(l)}</text>'
                   for i, l in enumerate(lines))
    return svg(W, H, f"{name}: {desc}", css, f'''<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8" fill="{p["surface"]}" stroke="{p["line"]}"/>
<text x="22" y="38" font-family="{SANS}" font-size="18" font-weight="650" fill="{p["text"]}">{escape(name)}</text>
<rect x="{W - 20 - tw}" y="22" width="{tw}" height="22" rx="11" fill="none" stroke="{p["blue"]}" stroke-opacity=".6"/>
<text x="{W - 20 - tw / 2}" y="37" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{p["blue"]}">{escape(tag)}</text>
{text}
<text x="22" y="{H - 18}" font-family="{MONO}" font-size="11.5" fill="{p["ice"]}">{escape(stack)}</text>
{flakes}''')


def footer(p, snowy):
    W, H = 1200, 170
    css, flakes = snow(p["snow"], W, H, 80 if snowy else 0, 99, 2)

    def hill(seed, base, height, step, colour):
        rng = random.Random(seed)
        d = f"M0 {H}L0 {base}" + "".join(
            f"Q{x + step // 2} {base - rng.randint(height // 2, height)} {x + step} {base}" for x in range(0, W, step))
        return f'<path d="{d}L{W} {H}Z" fill="{colour}"/>'
    hills = "".join(hill(*a, c) for a, c in zip(((1, 140, 70, 300), (2, 155, 46, 240), (3, 166, 24, 200)), p["hills"]))
    return svg(W, H, "Thanks for stopping by", css, f'''{hills}
<text x="{W / 2}" y="46" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="650" fill="{p["text"]}">Thanks for stopping by.</text>
{flakes}''')


CARDS = [  # slug, width, name, tag, description, stack
    ("khandani-nuskha", 900, "Khandani Nuskha", "latest",
     "Turns a video of someone cooking by feel into a recipe a first-time cook can follow. It listens for vague words like "
     "\"thoda sa\", looks closely at just those moments, and marks every amount as said, estimated or not verified.",
     "Python · AWS Lambda · Bedrock · Transcribe · DynamoDB · CloudFront"),
    ("cineops-guard", 440, "CineOps Guard", "reliability",
     "A safety gate for film shoots. The agent can't approve a stunt scene without a compliance check, and every decision "
     "shows up live in Grafana.", "Python · Google ADK · Grafana · Cloud Run"),
    ("task-factory", 440, "Coding Task Factory", "evals",
     "Turns a real repository into coding tasks for evaluating AI agents. Each task is validated in Docker before it is saved.",
     "Python · Docker · Gemini · Harbor"),
    ("loop-agents", 440, "Loop Agents", "agents",
     "A writer drafts, a reviewer checks it against strict rules and a reviser fixes it, until it passes or hits the "
     "revision limit.", "Python · LangGraph · FastAPI · Groq"),
    ("scholarmate", 440, "ScholarMate", "RAG",
     "A study assistant over your own documents. It answers questions, summarises and writes quizzes, with a confidence "
     "score on each answer.", "Python · LangChain · FAISS · Streamlit"),
    ("kalasarthi", 900, "KalaSarthi", "team project",
     "A marketplace for Indian artisans, with voice navigation in Indian languages, product stories written from photos and "
     "help finding government schemes.", "TypeScript · Gemini"),
]

if __name__ == "__main__":
    for theme, p in PALETTES.items():
        with open(f"{OUT}/strip-{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(strip(p))
        for i, (slug, w, *rest) in enumerate(CARDS):
            save(f"card-{slug}", theme, lambda snowy: card(p, w, *rest, i + 3, snowy))
        save("footer", theme, lambda snowy: footer(p, snowy))
