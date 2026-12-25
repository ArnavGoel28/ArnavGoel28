#!/usr/bin/env python3
"""Draw the profile's images, each with snow and as a "-plain" copy without it.

Run from the repo root:  python scripts/brand.py && python scripts/banner.py
"""
import hashlib
import json
import random
import textwrap
from html import escape

OUT = "assets/v8"
PALETTES = {
    "dark": dict(bg="#0d1117", surface="#161b22", line="#30363d", text="#e6edf3", muted="#8b949e",
                 ice="#7cc6ff", blue="#8ab4f8", green="#39d353", snow="#ffffff", hills=("#232d3b", "#1c2430", "#161b22")),
    "light": dict(bg="#ffffff", surface="#f6f8fa", line="#d0d7de", text="#1f2328", muted="#59636e",
                  ice="#0969da", blue="#3b5bb5", green="#1a7f37", snow="#9fb3c8", hills=("#dde3ea", "#eaeef2", "#f6f8fa")),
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


LOOP = 18  # seconds: the card builds, stays finished for most of the loop, then starts again


def step(name, start, hidden="opacity:0", shown="opacity:1", takes=.4):
    """Keyframes that reveal something at `start` seconds and hide it as the loop ends.

    The finished look is the default, so reduced-motion readers get the complete card.
    """
    def pct(s):
        return f"{100 * s / LOOP:.2f}%"
    return (f"@keyframes {name}{{0%,{pct(start)}{{{hidden}}}{pct(start + takes)},{pct(LOOP - .6)}{{{shown}}}100%{{{hidden}}}}}"
            f".{name}{{animation:{name} {LOOP}s linear infinite}}")


STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def window(p, W, H, title, body, css, flakes, label):
    dots = "".join(f'<circle cx="{24 + i * 18}" cy="21" r="5" fill="{p["line"]}"/>' for i in range(3))
    return svg(W, H, label, css + STILL, f'''<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8" fill="{p["surface"]}" stroke="{p["line"]}"/>
{dots}<text x="{W / 2}" y="26" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{p["muted"]}">{escape(title)}</text>
<path d="M1 42H{W - 1}" stroke="{p["line"]}"/>
{body}
{flakes}''')


def terminal(p, snowy):
    W, H = 900, 66 + 28 * sum(1 + len(out) for _, out in TERMINAL) + 40
    css, flakes = snow(p["snow"], W, H, 40 if snowy else 0, 31)
    body, y, t, n = [], 74, .4, 0
    for command, output in TERMINAL:
        takes = len(command) * .05
        css += step(f"t{n}", t, "clip-path:inset(0 100% 0 0)", "clip-path:inset(0 0 0 0)", takes)
        body.append(f'<text x="24" y="{y}" font-family="{MONO}" font-size="16" fill="{p["green"]}">$</text>'
                    f'<text class="t{n}" x="46" y="{y}" font-family="{MONO}" font-size="16" fill="{p["text"]}">{escape(command)}</text>')
        y, t, n = y + 28, t + takes + .3, n + 1
        for key, value in output:
            css += step(f"t{n}", t)
            x = 46 if not key else 170
            body.append(f'<g class="t{n}" font-family="{MONO}" font-size="16"><text x="46" y="{y}" fill="{p["ice"]}">{escape(key)}</text>'
                        f'<text x="{x}" y="{y}" fill="{p["muted"]}">{escape(value)}</text></g>')
            y, t, n = y + 28, t + .25, n + 1
        t += .3
    css += "@keyframes cur{50%{opacity:0}}.cur{animation:cur 1.1s steps(1) infinite}"
    body.append(f'<text x="24" y="{y}" font-family="{MONO}" font-size="16" fill="{p["green"]}">$</text>'
                f'<rect class="cur" x="46" y="{y - 13}" width="9" height="16" fill="{p["text"]}"/>')
    label = " ".join(f"{k} {v}." for _, out in TERMINAL for k, v in out)
    return window(p, W, H, "arnav@github: ~", "".join(body), css, flakes, label)


def gitlog(p, snowy):
    W, H, gap = 900, 82 + 34 * len(COMMITS), 34
    css, flakes = snow(p["snow"], W, H, 40 if snowy else 0, 41)
    length = gap * (len(COMMITS) - 1)
    css += step("line", .4, f"stroke-dashoffset:{length}", "stroke-dashoffset:0", .5 * len(COMMITS))
    body = [f'<path class="line" d="M32 72v{length}" stroke="{p["blue"]}" stroke-width="2" stroke-dasharray="{length}"/>']
    for i, (date, message) in enumerate(COMMITS):
        y = 72 + i * gap
        css += step(f"c{i}", .4 + i * .5)
        head = f'<tspan fill="{p["green"]}">(HEAD -&gt; main) </tspan>' if i == 0 else ""
        body.append(f'<g class="c{i}" font-family="{MONO}" font-size="15"><circle cx="32" cy="{y}" r="6" fill="{p["surface"] if i == 0 else p["blue"]}" '
                    f'stroke="{p["blue"]}" stroke-width="2"/><text x="54" y="{y + 5}" fill="{p["ice"]}">{hashlib.sha1(message.encode()).hexdigest()[:7]}</text>'
                    f'<text x="130" y="{y + 5}" fill="{p["text"]}">{head}{escape(message)}</text>'
                    f'<text x="{W - 24}" y="{y + 5}" text-anchor="end" fill="{p["muted"]}">{date}</text></g>')
    return window(p, W, H, "git log --graph --oneline", "".join(body), css, flakes, " ".join(f"{d}: {m}." for d, m in COMMITS))


def contrast(a, b):
    def light(colour):
        parts = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in parts)
        return .2126 * r + .7152 * g + .0722 * b
    hi, lo = sorted((light(a), light(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def stack(p, snowy):
    with open("scripts/icons.json", encoding="utf-8") as f:
        icons = json.load(f)
    per_row, size, gap = 7, 116, 12
    W, H = 900, len(icons) // per_row * (size - 6 + gap) - gap + 4
    css, flakes = snow(p["snow"], W, H, 45 if snowy else 0, 51)
    body = []
    for i, icon in enumerate(icons):
        x, y = 8 + i % per_row * (size + gap), 2 + i // per_row * (size - 6 + gap)
        colour = icon["colour"]
        if not colour or contrast(colour, p["surface"]) < 2.5:  # brand colour would vanish on this background
            colour = p["text"]
        css += step(f"i{i}", .3 + i * .12, "opacity:0;transform:translateY(8px)", "opacity:1;transform:none")
        body.append(f'<g class="i{i}"><rect x="{x}" y="{y}" width="{size}" height="{size - 6}" rx="8" fill="{p["surface"]}" stroke="{p["line"]}"/>'
                    f'<path transform="translate({x + size / 2 - 19},{y + 20}) scale(1.6)" d="{icon["path"]}" fill="{colour}"/>'
                    f'<text x="{x + size / 2}" y="{y + 90}" text-anchor="middle" font-family="{SANS}" font-size="13.5" fill="{p["text"]}">{icon["name"]}</text></g>')
    return svg(W, H, "Tools: " + ", ".join(i["name"] for i in icons), css + STILL, "".join(body) + flakes)


TERMINAL = [  # command, [(key, value)]
    ("whoami", [("", "Arnav Goel, computer science undergrad at LNMIIT Jaipur, India")]),
    ("cat now.txt", [
        ("working on", "FastAPI and Node.js microservices at NR Eternal Technologies"),
        ("building", "DevVerse, a developer platform with specialist AI agents"),
        ("studying", "agent evals, AI system design, AI security"),
        ("mentoring", "students at GDG On Campus LNMIIT")]),
    ("cat goal.txt", [("", "SRE agents that watch, reason about and repair production systems")]),
    ("cat status.txt", [("", "open to remote software and AI engineering roles")]),
]
COMMITS = [  # newest first
    ("Dec 2026", "open fixes to SREGym, MAWS and niu-assistant"),
    ("Dec 2026", "ship Khandani Nuskha on AWS for Winter Hacks 2026"),
    ("Dec 2026", "build Coding Task Factory at the Innodata AI Hackathon"),
    ("Sep 2026", "build CineOps Guard for the Agentic Cinema hackathon"),
    ("Jun 2026", "join NR Eternal Technologies as a remote intern"),
    ("Jan 2026", "join Mentox Labs as a software engineering intern"),
    ("Nov 2025", "build VedAI with a team for Smart India Hackathon 2025"),
    ("Jun 2025", "write about ScholarMate, a study assistant for documents"),
]
CARDS = [  # slug, width, name, tag, description, stack
    ("khandani-nuskha", 900, "Khandani Nuskha", "latest",
     "Turns a video of someone cooking by feel into a recipe a first-time cook can follow. It listens for vague words like "
     "\"thoda sa\", looks closely at just those moments, and marks every amount as said, estimated or not verified.",
     "Python · AWS Lambda · Bedrock · Transcribe · DynamoDB · CloudFront"),
    ("tinylm", 440, "TinyLM", "LLM research",
     "What makes a small language model learn efficiently? Measured on one laptop GPU: the baseline trains 3.7x faster, and "
     "the final model needs 9% fewer bits per byte.", "Python · PyTorch · TinyStories"),
    ("devverse", 440, "DevVerse", "in progress",
     "One place for developers to learn, build and ship. An orchestrator sends each question to a specialist agent, and all "
     "agents share one developer profile.", "TypeScript · Google ADK · Gemini · Firebase"),
    ("kalasarthi", 440, "KalaSarthi", "team project",
     "A marketplace for Indian artisans, with voice navigation in Indian languages, product stories written from "
     "photos and help with government schemes.", "TypeScript · Gemini"),
    ("cineops-guard", 440, "CineOps Guard", "reliability",
     "A safety gate for film shoots. The agent can't approve a stunt scene without a compliance check, and every decision "
     "shows up live in Grafana.", "Python · Google ADK · Grafana · Cloud Run"),
    ("task-factory", 440, "Coding Task Factory", "evals",
     "Turns a real repository into coding tasks for evaluating AI agents. Each task is validated in Docker before it is saved.",
     "Python · Docker · Gemini · Harbor"),
    ("loop-agents", 440, "Loop Agents", "agents",
     "A writer drafts, a reviewer checks it against strict rules and a reviser fixes it, until it passes or hits the "
     "revision limit.", "Python · LangGraph · FastAPI · Groq"),
    ("scholarmate", 900, "ScholarMate", "RAG",
     "A study assistant over your own documents. It answers questions, summarises and writes quizzes, with a confidence "
     "score on each answer.", "Python · LangChain · FAISS · Streamlit"),
]

if __name__ == "__main__":
    for theme, p in PALETTES.items():
        with open(f"{OUT}/strip-{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(strip(p))
        for i, (slug, w, *rest) in enumerate(CARDS):
            save(f"card-{slug}", theme, lambda snowy: card(p, w, *rest, i + 3, snowy))
        for name, draw in (("terminal", terminal), ("gitlog", gitlog), ("stack", stack)):
            save(name, theme, lambda snowy: draw(p, snowy))
        save("footer", theme, lambda snowy: footer(p, snowy))
