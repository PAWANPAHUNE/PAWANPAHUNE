"""Draws the README's vector graphics. Text becomes outlines, so it looks the same on every machine."""
import sys, pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import uharfbuzz as hb, io

HERE = pathlib.Path(__file__).parent
OUT = pathlib.Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
FONTS = {"display": ("bricolage-grotesque-latin.woff2", 800), "text": ("geist-latin.woff2", 450), "bold": ("geist-latin.woff2", 650)}

def load(name, wght):
    font = instantiateVariableFont(TTFont(HERE / "fonts" / name), {"wght": wght}); font.flavor = None
    buf = io.BytesIO(); font.save(buf)
    return font.getGlyphSet(), font.getGlyphOrder(), hb.Font(hb.Face(buf.getvalue())), font["head"].unitsPerEm
LOADED = {k: load(*v) for k, v in FONTS.items()}

THEMES = {
    "light": dict(ink="#0b0e17", soft="#475069", line="#c9d1e6", accent="#1d3bff", ground="#ffffff", hot="#d02548", ball="#ffc81a", safe="#078a5f", on="#ffffff"),
    "dark": dict(ink="#eef1fb", soft="#a3aecf", line="#364066", accent="#5c8aff", ground="#0d1117", hot="#ff6b86", ball="#ffd23f", safe="#5ff0b4", on="#0b0e17"),
}

def text(s, x, y, size, fill, font="text", anchor="start", track=0.0, extra=""):
    glyphs, order, shaper, upem = LOADED[font]
    buf = hb.Buffer(); buf.add_str(s); buf.guess_segment_properties(); hb.shape(shaper, buf)
    k = size / upem; pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    width = sum(p.x_advance * k + track * size for p in buf.glyph_positions)
    cx = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
    for i, p in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs[order[i.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, cx + p.x_offset * k, y - p.y_offset * k)))
        cx += p.x_advance * k + track * size
    return f'<path fill="{fill}" {extra} d="{pen.getCommands()}"/>'

def save(name, w, h, body, title, css=""):
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}"><title>{title}</title><style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>')

# ---------------------------------------------------------------- link buttons
def buttons():
    for name, w, main in (("Portfolio", 124, True), ("Resume", 112, False), ("LinkedIn", 114, False), ("Email", 92, False)):
        fill, ink = ("#1d3bff", "#ffffff") if main else ("#ffd23f", "#0b0e17")
        save(f"button-{name.lower()}.svg", w, 44, f'<rect width="{w}" height="44" rx="8" fill="{fill}"/>' + text(name, w / 2, 28, 17, ink, "bold", "middle"), name)
buttons()
