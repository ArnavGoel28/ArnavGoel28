"""Add falling snow to the snake images. Run after they are drawn: python scripts/snake_snow.py"""
import re

from brand import OUT, PALETTES, snow

for theme, p in PALETTES.items():
    path = f"{OUT}/snake-{theme}.svg"
    with open(path, encoding="utf-8") as f:
        image = f.read()
    x, y, w, h = map(int, re.search(r'viewBox="(-?\d+) (-?\d+) (\d+) (\d+)"', image).groups())
    css, flakes = snow(p["snow"], w, h, 45, 61)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(image.replace("</svg>", f'<style>{css}</style><g transform="translate({x},{y})">{flakes}</g></svg>'))
