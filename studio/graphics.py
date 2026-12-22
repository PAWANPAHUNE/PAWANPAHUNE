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

# ---------------------------------------------------------------- internships: one dot per real thing
JOBS = [
    ("360", 360, "tanks to keep fuelled", "FOLIOX", "San Francisco", "Jul to Nov 2026"),
    ("2,944+", 2944, "microbial taxa", "Bioversity & CIAT", "Italy", "May to Jul 2026"),
    ("700+", 700, "listed firms", "Courser Park", "Bengaluru", "Apr to Jul 2025"),
    ("1 : 200", 201, "backorders to the rest", "Deakin University", "Australia", "Apr to Aug 2025"),
]
def field(n, cols, pitch, x, y, up, t, delay, uid):
    """n dots in rows of `cols`; grows from y upward (up) or downward."""
    full, rest = divmod(n, cols); rows = full + bool(rest); r = pitch * .36
    d = -1 if up else 1; top = y - rows * pitch if up else y
    pid = f"p{uid}"
    o = f'<pattern id="{pid}" x="{x}" y="{y}" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse"><circle cx="{pitch/2}" cy="{pitch/2}" r="{r:.2f}" fill="{t["accent"]}"/></pattern>'
    fy = y - full * pitch if up else y
    shape = f'<rect x="{x}" y="{fy:.2f}" width="{cols*pitch:.2f}" height="{full*pitch:.2f}" fill="url(#{pid})"/>'
    if rest: shape += f'<rect x="{x}" y="{(fy-pitch) if up else fy+full*pitch:.2f}" width="{rest*pitch:.2f}" height="{pitch}" fill="url(#{pid})"/>'
    o += f'<g opacity=".38">{shape}</g>'
    o += f'<g class="{"gu" if up else "gd"}" style="animation-delay:{delay}s;transform-origin:{x}px {y}px">'
    o += shape
    return o + "</g>", rows * pitch
CSS_DOTS = ("@keyframes u{from{clip-path:inset(100% 0 0 0)}to{clip-path:inset(0)}}@keyframes d{from{clip-path:inset(0 0 100% 0)}to{clip-path:inset(0)}}"
            "@keyframes ping{0%{r:4px;opacity:.9}70%,100%{r:17px;opacity:0}}.gu{animation:u 1.6s cubic-bezier(.16,1,.3,1) backwards}.gd{animation:d 1.6s cubic-bezier(.16,1,.3,1) backwards}.ping{animation:ping 2.4s ease-out infinite}")
def hot(x, y, t): return f'<circle cx="{x}" cy="{y}" r="2.4" fill="{t["ground"]}"/><circle class="ping" cx="{x}" cy="{y}" r="9" fill="none" stroke="{t["hot"]}" stroke-width="1.6"/><circle cx="{x}" cy="{y}" r="2.9" fill="{t["hot"]}"/>'
ALT = "One dot per real thing from each internship: 360 tanks at FOLIOX, over 2,944 microbial taxa at Bioversity and CIAT, over 700 listed firms at Courser Park Advisors, and one backorder for every 200 other cases at Deakin University"
def dots(theme):
    t = THEMES[theme]; pitch, cols, base = 4.8, 38, 452; step = 219
    b = ""
    for i, (big, n, unit, org, place, when) in enumerate(JOBS):
        x = i * step; g, h = field(n, cols, pitch, x, base, True, t, i * .12, i); b += g; top = base - h
        b += text(unit, x, top - 14, 15, t["soft"]) + text(big, x - 1, top - 38, 40, t["ink"], "display", track=-.02)
        if n == 201: b += hot(x + 21.5 * pitch, base - 2.5 * pitch, t)
        b += text(org, x, base + 30, 17, t["ink"], "bold") + text(place, x, base + 53, 15, t["soft"]) + text(when, x, base + 75, 15, t["soft"])
    save(f"internships-{theme}.svg", 840, 540, b, ALT, CSS_DOTS)
    # phone: the same dots in wide rows, stacked
    b, y = "", 8; pitch, cols = 5, 76
    for i, (big, n, unit, org, place, when) in enumerate(JOBS):
        b += text(big, -1, y + 30, 36, t["ink"], "display", track=-.02) + text(org, 380, y + 12, 16, t["ink"], "bold", "end") + text(f"{place}, {when}", 380, y + 32, 13.5, t["soft"], anchor="end")
        b += text(unit, 0, y + 52, 15, t["soft"]); g, h = field(n, cols, pitch, 0, y + 64, False, t, i * .12, i); b += g
        if n == 201: b += hot(37.5 * pitch, y + 64 + 1.5 * pitch, t)
        y += 64 + h + 36
    save(f"internships-{theme}-phone.svg", 380, round(y - 16), b, ALT, CSS_DOTS)

# ---------------------------------------------------------------- ControlPlane.ai signal path
LOOP = 7.0
CSS_PATH = (f"@keyframes run{{0%{{stroke-dashoffset:0;opacity:1}}72%{{stroke-dashoffset:-1;opacity:1}}73%,100%{{stroke-dashoffset:-1;opacity:0}}}}.run{{animation:run {LOOP}s linear infinite}}"
            f"@keyframes lit{{0%{{transform:scale(1)}}2%{{transform:scale(1.5)}}9%,100%{{transform:scale(1)}}}}.s{{transform-box:fill-box;transform-origin:center;animation:lit {LOOP}s cubic-bezier(.16,1,.3,1) infinite}}"
            f"@keyframes hit{{0%{{transform:scale(1.45) rotate(-7deg);opacity:0}}3%{{transform:scale(.96) rotate(-7deg);opacity:1}}5%,86%{{transform:scale(1) rotate(-7deg);opacity:1}}90%,100%{{transform:scale(1) rotate(-7deg);opacity:0}}}}.v{{transform-box:fill-box;transform-origin:center;transform:rotate(-7deg);animation:hit {LOOP}s cubic-bezier(.16,1,.3,1) infinite}}")
ALT2 = "ControlPlane.ai pipeline: a question passes guardrails, a semantic cache, a router over five knowledge bases and hybrid retrieval. The answer is then checked by two audits in parallel, one for hallucination and one for safety, and gets a verdict. A weak draft is sent back to search again."
def pipe(theme):
    t = THEMES[theme]
    def st(x, y, frac, r=9): return f'<circle class="s" style="animation-delay:{frac*.72*LOOP:.2f}s" cx="{x}" cy="{y}" r="{r}" fill="{t["ground"]}" stroke="{t["accent"]}" stroke-width="5"/>'
    def track(d, w=5): return f'<path d="{d}" fill="none" stroke="{t["line"]}" stroke-width="{w}" stroke-linecap="round"/>'
    def ball(d): return f'<path class="run" d="{d}" pathLength="1" fill="none" stroke="{t["ball"]}" stroke-width="13" stroke-linecap="round" stroke-dasharray=".001 2" opacity="0"/>'
    def lab(x, y, a, lines, anchor="middle"): return text(a, x, y, 16, t["ink"], "bold", anchor) + "".join(text(l, x, y + 20 + 18 * i, 13.5, t["soft"], anchor=anchor) for i, l in enumerate(lines))
    def verdict(x, y): return f'<g class="v" style="animation-delay:{.72*LOOP:.2f}s"><rect x="{x-52}" y="{y-25}" width="104" height="50" rx="8" fill="{t["ground"]}" stroke="{t["safe"]}" stroke-width="4"/>{text("SAFE", x, y+10, 28, t["safe"], "display", "middle", .03)}</g>'
    # ---- wide
    m = 150; b = ""
    fan = [f"M330 {m}C362 {m} 356 {m+o} 392 {m+o}C428 {m+o} 422 {m} 454 {m}" for o in (-52, -26, 0, 26, 52)]
    b += track(f"M52 {m}H330") + "".join(track(f, 3) for f in fan) + track(f"M454 {m}H566")
    up, dn = f"M566 {m}C606 {m} 596 {m-56} 640 {m-56}C684 {m-56} 674 {m} 714 {m}", f"M566 {m}C606 {m} 596 {m+56} 640 {m+56}C684 {m+56} 674 {m} 714 {m}"
    b += track(up) + track(dn) + track(f"M714 {m}H730")
    b += f'<path d="M784 {m+38}V268Q784 292 760 292H354Q330 292 330 268V{m+66}" fill="none" stroke="{t["soft"]}" stroke-width="2" stroke-dasharray="5 6"/><path d="M324 {m+74}L330 {m+64}L336 {m+74}" fill="none" stroke="{t["soft"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    b += "".join(f'<circle cx="392" cy="{m+o}" r="5" fill="{t["accent"]}"/>' for o in (-52, -26, 0, 26, 52))
    pre, mid = f"M52 {m}H330C362 {m} 356 {m-26} 392 {m-26}C428 {m-26} 422 {m} 454 {m}H566", f"H730"
    b += ball(pre + up[up.index("C"):] + mid) + ball(pre + dn[dn.index("C"):] + mid)
    for x, f in ((52, 0), (142, .125), (236, .255), (330, .385), (454, .575), (566, .73)): b += st(x, m, f)
    b += st(640, m - 56, .855) + st(640, m + 56, .855)
    b += lab(52, m + 38, "Question", []) + lab(142, m - 44, "Guardrails", ["attacks blocked"]) + lab(236, m + 38, "Cache", ["repeats reused"]) + lab(318, m - 24, "Router", []) + lab(392, m - 70, "5 knowledge bases", []) + lab(476, m + 38, "Retrieval", ["FAISS + BM25"]) + lab(560, m - 26, "Answer", [])
    b += lab(640, m - 98, "Hallucination audit", ["RAGAS + XGBoost"]) + lab(640, m + 84, "Safety audit", ["toxicity + EU AI Act"]) + verdict(784, m)
    b += text("Weak draft? Rewrite the search and answer again.", 557, 316, 14.5, t["soft"], anchor="middle")
    save(f"controlplane-{theme}.svg", 840, 330, b, ALT2, CSS_PATH)
    # ---- phone
    x = 60; b = ""
    ys = dict(q=30, g=100, c=170, r=240, s=360, a=430, j=560)
    fan = [f"M{x} {ys['r']}C{x} 275 {x+o} 268 {x+o} 300C{x+o} 332 {x} 325 {x} {ys['s']}" for o in (-44, -22, 0, 22, 44)]
    up, dn = [f"M{x} {ys['a']}C{x} 465 {x+o} 455 {x+o} 495C{x+o} 535 {x} 525 {x} {ys['j']}" for o in (-36, 36)]
    b += track(f"M{x} 30V240") + "".join(track(f, 3) for f in fan) + track(f"M{x} 360V430") + track(up) + track(dn) + track(f"M{x} 560V590")
    b += "".join(f'<circle cx="{x+o}" cy="300" r="5" fill="{t["accent"]}"/>' for o in (-44, -22, 0, 22, 44))
    pre = f"M{x} 30V240" + fan[1][fan[1].index("C"):] + "V430"
    b += ball(pre + up[up.index("C"):] + "V590") + ball(pre + dn[dn.index("C"):] + "V590")
    for y, f in ((30, 0), (100, .12), (170, .24), (240, .36), (360, .58), (430, .7)): b += st(x, y, f)
    b += st(x - 36, 495, .83) + st(x + 36, 495, .83)
    L = 128
    for y, a, c in ((30, "Question", ""), (100, "Guardrails", "attacks blocked, personal data masked"), (170, "Semantic cache", "repeat questions reused"), (240, "Router", "picks one of 5 knowledge bases"), (360, "Hybrid retrieval", "FAISS + BM25, 84,000+ passages"), (430, "Answer", ""), (495, "Two audits, in parallel", "hallucination, and safety")):
        b += text(a, L, y + (6 if not c else -1), 17, t["ink"], "bold") + (text(c, L, y + 19, 14, t["soft"]) if c else "")
    b += verdict(x, 622) + text("Weak draft? Rewrite the", L, 618, 14, t["soft"]) + text("search and answer again.", L, 637, 14, t["soft"])
    save(f"controlplane-{theme}-phone.svg", 380, 664, b, ALT2, CSS_PATH)

# ---------------------------------------------------------------- link buttons
def buttons():
    for name, w, main in (("Portfolio", 124, True), ("Resume", 112, False), ("LinkedIn", 114, False), ("Email", 92, False)):
        fill, ink = ("#1d3bff", "#ffffff") if main else ("#ffd23f", "#0b0e17")
        save(f"button-{name.lower()}.svg", w, 44, f'<rect width="{w}" height="44" rx="8" fill="{fill}"/>' + text(name, w / 2, 28, 17, ink, "bold", "middle"), name)
for th in THEMES: dots(th); pipe(th)
buttons()
