"""Draws the signpost of the README: python3 make.py overpass-latin-wght-normal.woff2 (needs fonttools and brotli).
Text becomes outlines, as GitHub loads no fonts in images."""
import sys, pathlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
FONT, OUT = sys.argv[1], pathlib.Path(__file__).parent
fonts = {w: instantiateVariableFont(TTFont(FONT), {"wght": w}) for w in (500, 800)}
W, POST, H = 640, 14, 92
YELLOW, INK = "#ffcf00", "#14110a"
def text(s, x, y, size, weight, anchor="start"):
    f = fonts[weight]; k = size / f["head"].unitsPerEm; cmap, gs = f.getBestCmap(), f.getGlyphSet()
    names = [cmap[ord(c)] for c in s]; width = sum(gs[n].width for n in names) * k
    x -= {"start": 0, "middle": width / 2}[anchor]; pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for n in names:
        gs[n].draw(TransformPen(pen, (k, 0, 0, -k, x, y))); x += gs[n].width * k
    return f'<path fill="{INK}" d="{pen.getCommands()}"/>', width
def save(name, h, body, alt):
    x = (W - POST) / 2
    (OUT / f"{name}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" width="{W}" height="{h}" role="img" aria-label="{alt}">
<defs><linearGradient id="p"><stop stop-color="#6f7a7d"/><stop offset=".4" stop-color="#b9c2c4"/><stop offset="1" stop-color="#6f7a7d"/></linearGradient></defs>
<path fill="url(#p)" d="M{x} 0h{POST}v{h}h-{POST}z"/>
{body}
</svg>
''')
t1, _ = text("Bern", W/2, 44, 27, 800, "middle"); t2, _ = text("540 m", W/2, 66, 17, 500, "middle")
save("bern", 84, f'<path fill="#fff" stroke="{INK}" stroke-width="2" d="M240 16h160v60h-160z"/>{t1}{t2}', "Bern, 540 m")
signs = [("tools", "tools.korhan.org", "Why should your data leave your device?"), ("distile", "distile", "What are your logs actually saying?"),
 ("lexsearch", "lex-retrieval-demo", "Which search finds the right article of law?"), ("fonts", "latent-space-fonts", "What lies between two typefaces?"),
 ("quietedit", "quietedit", "Who changed the news, and kept quiet?"), ("simple-case", "simple-case", "Can an agent build it all, from specs to tests?"),
 ("grad-cam", "grad-cam-xai", "What is the model really looking at?")]
for i, (file, name, question) in enumerate(signs):
    right = i % 2 == 0; a, b, tip = (110, 632, 44) if right else (8, 530, 44); y0, y1, m = 4, H - 4, H / 2
    shape = f"M{a} {y0}H{b-tip}L{b} {m}L{b-tip} {y1}H{a}z" if right else f"M{b} {y0}H{a+tip}L{a} {m}L{a+tip} {y1}H{b}z"
    x = a + 22 if right else a + tip + 14
    t1, w1 = text(name, x, 42, 30, 800); t2, w2 = text(question, x, 69, 19.5, 500)
    print(name, round(max(w1, w2)), "of", b - a - tip - 30); assert max(w1, w2) < b - a - tip - 24
    save(file, H, f'<path fill="{YELLOW}" d="{shape}"/>{t1}{t2}', f"{name}: {question}")
save("foot", 36, "", "")
