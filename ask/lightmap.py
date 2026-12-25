"""Draws the map of passages, with one light for every visitor who asked something.

    python -m ask.lightmap <light.json>     adds that light to lights.json and redraws both pictures
    python -m ask.lightmap                  only redraws
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from random import Random
from typing import NamedTuple

HERE = Path(__file__).parent
ASSETS = HERE.parent / "assets"
LIGHTS = HERE / "lights.json"
PASSAGES = json.loads((HERE / "passages.json").read_text())
GLYPHS = json.loads((HERE / "glyphs.json").read_text())
LOGIN = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}(\[bot\])?")
NAMED, KEPT = 24, 400  # the newest lights carry names; the oldest fall off after KEPT
SPREAD, EDGE = 7.5, 4  # how far the words of one passage scatter, and the margin labels keep


class Frame(NamedTuple):
    width: int
    height: int
    pad_x: int
    pad_y: int

    def place(self, point: dict) -> tuple[float, float]:
        return self.pad_x + point["x"] * (self.width - 2 * self.pad_x), self.pad_y + point["y"] * (self.height - 2 * self.pad_y)


FRAMES = {"": Frame(846, 560, 64, 50), "-phone": Frame(420, 620, 40, 46)}
THEMES = {
    "dark": {"passage": "#74b3cf", "own": "#efe6d2", "text": "#9aa7b6", "light": "#ffb03a", "name": "#efe6d2", "halo": "#0d1117"},
    "light": {"passage": "#1d6c8c", "own": "#23262b", "text": "#5b6673", "light": "#dc2c0c", "name": "#23262b", "halo": "#ffffff"},
}


def text_width(text: str, size: float) -> float:
    return sum(GLYPHS[c][1] for c in text) * size / 1000


def outline(text: str, x: float, y: float, size: float) -> str:
    """Text as one path, so it looks the same on every machine."""
    out, k = [], size / 1000
    for char in text:
        path, advance = GLYPHS[char]
        if path:
            out.append(f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" d="{path}"/>')
        x += advance * k
    return "".join(out)


def specks(points: list[dict], frame: Frame) -> str:
    """One dot for every word, scattered around the passage it belongs to."""
    out, last = [], (0, 0)
    for point in points:
        random, (x, y) = Random(point["text"]), frame.place(point)
        for _ in point["text"].split():
            now = (round((x + random.gauss(0, SPREAD)) * 10), round((y + random.gauss(0, SPREAD)) * 10))
            out.append(f"m{now[0] - last[0]} {now[1] - last[1]}h0")
            last = now
    return "".join(out).replace(" -", "-")


def overlaps(box: tuple, boxes: list[tuple]) -> bool:
    return any(box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in boxes)


def free_spot(options: list[tuple[float, float]], text: str, size: float, taken: list[tuple], frame: Frame) -> tuple | None:
    """The first position (left end of the baseline) where the label covers no other label."""
    width = text_width(text, size)
    for x, y in options:
        x = min(max(x, EDGE), frame.width - EDGE - width)
        box = (x - 3, y - size, x + width + 3, y + 5)
        if box[1] > EDGE and box[3] < frame.height - EDGE and not overlaps(box, taken):
            return box
    return None


def around_group(points: list[tuple[float, float]], text: str, size: float) -> list[tuple[float, float]]:
    """Above the group, then below it, then beside it."""
    xs, ys = sorted(p[0] for p in points), sorted(p[1] for p in points)
    middle, half = xs[len(xs) // 2], text_width(text, size) / 2
    top, bottom = ys[len(ys) // 12] - 16, ys[-1 - len(ys) // 12] + 28
    spots = [(middle - half, y) for y in (top, bottom, top - 16, bottom + 16)]
    return spots + [(xs[-1] + 16, ys[len(ys) // 2]), (xs[0] - 16 - 2 * half, ys[len(ys) // 2]), (middle - half, ys[len(ys) // 2])]


def around_light(x: float, y: float, text: str, size: float) -> list[tuple[float, float]]:
    width = text_width(text, size)
    return [(x + 11, y + 5), (x - 11 - width, y + 5), (x - width / 2, y - 12), (x - width / 2, y + 22),
            (x + 10, y - 9), (x + 10, y + 19), (x - 10 - width, y - 9), (x - 10 - width, y + 19)]


def add_light(lights: list[dict], new: dict) -> list[dict]:
    if not LOGIN.fullmatch(new["login"]):
        raise ValueError("not a GitHub login")
    return [*(l for l in lights if l["login"] != new["login"]), new][-KEPT:]


def labelled(items: list[tuple[str, list]], size: float, taken: list[tuple], frame: Frame) -> str:
    """Writes each label at its first free position and marks that position as taken."""
    out = []
    for text, options in items:
        spot = free_spot(options, text, size, taken, frame)
        if spot:
            taken.append(spot)
            out.append(outline(text, spot[0] + 3, spot[3] - 5, size))
    return "".join(out)


def render(lights: list[dict], theme: str, frame: Frame = FRAMES[""]) -> str:
    c, newest_first = THEMES[theme], list(reversed(lights))
    named = [(light["login"], *frame.place(light)) for light in newest_first[:NAMED]]
    taken = [(x - 7, y - 7, x + 7, y + 7) for _, x, y in named]
    logins = labelled([(login, around_light(x, y, login, 15)) for login, x, y in named], 15, taken, frame)
    groups = {name: [frame.place(p) for p in PASSAGES if p["repo"] == name] for name in dict.fromkeys(p["repo"] for p in PASSAGES) if name != "Profile"}
    labels = labelled([(name, around_group(points, name, 14)) for name, points in groups.items()], 14, taken, frame)
    lines = "".join(f"M{x:.1f} {y:.1f}L{a:.1f} {b:.1f}" for light, (_, x, y) in zip(newest_first, named)
                    for i in light["near"] if i < len(PASSAGES) for a, b in [frame.place(PASSAGES[i])])
    lamps = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{5 if i < NAMED else 2.5}"/>' for i, (x, y) in enumerate(map(frame.place, newest_first)))
    ring = f'<circle class="r" cx="{named[0][1]:.1f}" cy="{named[0][2]:.1f}" r="5" fill="none" stroke="{c["light"]}" stroke-width="1.2" vector-effect="non-scaling-stroke"/>' if named else ""
    who = ", ".join(login for login, *_ in named)
    title = f"{len(PASSAGES)} passages about Pawan's work, placed by meaning. " + (f"Visitors who asked: {who}." if who else "Nobody has asked yet.")
    halo = f'stroke="{c["halo"]}" stroke-width="260" stroke-linejoin="round" paint-order="stroke"'
    clouds = "".join(f'<path transform="scale(.1)" d="{specks([p for p in PASSAGES if (p["repo"] == "Profile") == own], frame)}" stroke="{c["own" if own else "passage"]}" '
                     f'stroke-width="{15 if own else 13}" stroke-linecap="round" stroke-opacity="{.95 if own else .8}" fill="none"/>' for own in (False, True))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {frame.width} {frame.height}" role="img" aria-label="{title}"><title>{title}</title>'
            f'<style>.r{{transform-box:fill-box;transform-origin:center;animation:p 3.2s cubic-bezier(.16,1,.3,1) infinite}}@keyframes p{{from{{transform:scale(1)}}to{{transform:scale(5);opacity:0}}}}'
            f'@media(prefers-reduced-motion:reduce){{.r{{animation:none}}}}</style>{clouds}'
            f'<path d="{lines}" stroke="{c["light"]}" stroke-opacity=".5" fill="none"/>'
            f'<g fill="{c["text"]}" {halo}>{labels}</g>{ring}<g fill="{c["light"]}">{lamps}</g>'
            f'<g fill="{c["name"]}" {halo}>{logins}</g></svg>\n')


def main() -> None:
    lights = json.loads(LIGHTS.read_text()) if LIGHTS.exists() else []
    if len(sys.argv) > 1:
        lights = add_light(lights, json.loads(Path(sys.argv[1]).read_text()))
    LIGHTS.write_text("[\n" + ",\n".join("  " + json.dumps(l) for l in lights) + "\n]\n" if lights else "[]\n")
    for theme in THEMES:
        for suffix, frame in FRAMES.items():
            (ASSETS / f"map-{theme}{suffix}.svg").write_text(render(lights, theme, frame))


if __name__ == "__main__":
    main()
