"""Draws the running tally as an SVG: one ball for every claim audited."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

GLYPHS = json.loads((Path(__file__).parent / "glyphs.json").read_text())
BINS = {"SAFE": ("#1fd18e", "#0b8a59"), "EDIT": ("#74a6ff", "#2459d8"), "BLOCK": ("#ff6d89", "#c4163c"), "HUMAN": ("#ffb964", "#d06e06")}
WIDTH, HEIGHT, WALL = 846, 330, "#0e174b"
BIN, GAP, LEFT, FLOOR, RADIUS, PER_ROW, ROWS = 176, 20, 41, 246, 13, 6, 6


def outline(text: str, x: float, y: float, size: float, fill: str) -> str:
    scale, out = size / GLYPHS["upem"], []
    for char in text:
        path, width = GLYPHS["g"][char]
        out.append(f'<path transform="translate({x:.1f} {y}) scale({scale:.4f} {-scale:.4f})" d="{path}"/>')
        x += width * scale
    return f'<g fill="{fill}">{"".join(out)}</g>'


def text_width(text: str, size: float) -> float:
    return sum(GLYPHS["g"][c][1] for c in text) * size / GLYPHS["upem"]


def balls(verdict: str, count: int, x: float) -> str:
    out, step = [], (BIN - 2 * RADIUS - 12) / (PER_ROW - 1)
    for i in range(min(count, PER_ROW * ROWS)):
        row, col = divmod(i, PER_ROW)
        cx, cy = x + 6 + RADIUS + col * step, FLOOR - 3 - RADIUS - row * (RADIUS * 2 + 1)
        out.append(f'<circle class="b" style="animation-delay:{i * .035:.2f}s" cx="{cx:.1f}" cy="{cy}" r="{RADIUS}" fill="url(#{verdict})"/>')
    return "".join(out)


def render(counts: dict[str, int]) -> str:
    label = ", ".join(f"{counts.get(v, 0):,} {v.lower()}" for v in BINS)
    defs = "".join(f'<radialGradient id="{v}" cx=".35" cy=".28" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".22" stop-color="{a}"/>'
                   f'<stop offset="1" stop-color="{b}"/></radialGradient>' for v, (a, b) in BINS.items())
    body = []
    for i, (verdict, (light, dark)) in enumerate(BINS.items()):
        x, count, name = LEFT + i * (BIN + GAP), counts.get(verdict, 0), verdict.capitalize()
        number = f"{count:,}"
        body.append(f'<rect x="{x}" y="66" width="{BIN}" height="{FLOOR - 66}" rx="6" fill="#8fb0ff" fill-opacity=".09"/>' + balls(verdict, count, x)
                    + f'<rect x="{x}" y="{FLOOR}" width="{BIN}" height="52" rx="8" fill="{dark}"/>'
                    + outline(name, x + (BIN - text_width(name, 30)) / 2, FLOOR + 36, 30, "#fff")
                    + outline(number, x + (BIN - text_width(number, 44)) / 2, 50, 44, light))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Claims audited so far: {label}">'
            f'<title>Claims audited so far: {label}</title><style>@keyframes drop{{from{{transform:translateY(-260px)}}60%{{transform:none}}76%{{transform:translateY(-9px)}}to{{transform:none}}}}'
            f'.b{{animation:drop .7s cubic-bezier(.5,0,.9,.6) backwards}}@media(prefers-reduced-motion:reduce){{.b{{animation:none}}}}</style>'
            f'<defs>{defs}</defs><rect width="{WIDTH}" height="{HEIGHT}" fill="{WALL}"/>{"".join(body)}</svg>\n')


def main() -> None:
    counts = {verdict: int(number) for verdict, number in re.findall(r"^(SAFE|EDIT|BLOCK|HUMAN)=(\d+)$", sys.stdin.read(), re.M)}
    Path(sys.argv[1]).write_text(render(counts))


if __name__ == "__main__":
    main()
