"""Draw the snow scene in the README. Run from the repo root: python scripts/snow.py"""
import random

W, H = 1200, 200
THEMES = {
    "dark": dict(sky="#0d1117", low="#161b22", flake="#ffffff", hills=("#232d3b", "#1c2430", "#161b22")),
    "light": dict(sky="#ffffff", low="#eef4fa", flake="#9fb3c8", hills=("#dde6ef", "#e6edf4", "#f0f5f9")),
}


def hill(seed, base, height, step):
    rng = random.Random(seed)
    path = f"M0 {H}L0 {base}"
    for x in range(0, W, step):
        path += f"Q{x + step // 2} {base - rng.randint(height // 2, height)} {x + step} {base}"
    return path + f"L{W} {H}Z"


def flakes(colour):
    rng = random.Random(7)
    out = []
    for _ in range(80):
        x, r = rng.randint(0, W), rng.choice([1, 1.4, 1.8, 2.4])
        fall, sway = rng.uniform(8, 18), rng.uniform(2.5, 4.5)
        out.append(f'<g class="fall" style="animation-duration:{fall:.1f}s;animation-delay:-{rng.uniform(0, fall):.1f}s">'
                   f'<circle class="sway" style="animation-duration:{sway:.1f}s" cx="{x}" cy="{rng.randint(0, 20)}" '
                   f'r="{r}" fill="{colour}" opacity="{rng.uniform(.4, .9):.2f}"/></g>')
    return "".join(out)


def scene(t):
    back, mid, front = t["hills"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Snow falling over hills">
<style>
.fall{{animation:fall linear infinite}}.sway{{animation:sway ease-in-out infinite alternate}}
@keyframes fall{{from{{transform:translateY(-30px)}}to{{transform:translateY({H + 10}px)}}}}
@keyframes sway{{from{{transform:translateX(-6px)}}to{{transform:translateX(6px)}}}}
@media (prefers-reduced-motion:reduce){{.fall,.sway{{animation-play-state:paused}}}}
</style>
<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{t["sky"]}"/><stop offset="1" stop-color="{t["low"]}"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<path d="{hill(1, 150, 90, 300)}" fill="{back}"/>
<path d="{hill(2, 172, 60, 240)}" fill="{mid}"/>
<path d="{hill(3, 190, 34, 200)}" fill="{front}"/>
{flakes(t["flake"])}
</svg>
'''


for name, theme in THEMES.items():
    with open(f"assets/snow-{name}.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(scene(theme))