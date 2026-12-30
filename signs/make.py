"""Draws the signpost of the README: python3 make.py overpass-latin-wght-normal.woff2 (needs fonttools and brotli).
The signs are flat boards turned around the post and drawn in perspective.
Text becomes outlines, as GitHub loads no fonts in images."""
import pathlib
import sys
from math import cos, radians, sin

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

OUT = pathlib.Path(__file__).parent
FONTS = {w: instantiateVariableFont(TTFont(sys.argv[1]), {"wght": w}) for w in (500, 800)}
WIDTH, POST, ROW = 640, 14, 104
CAMERA = 1500  # Distance of the viewer: smaller means stronger perspective
INK = "#14110a"

# file, name, question, direction of the arrow, turn in degrees (positive: right end further away)
SIGNS = [
    ("tools", "tools.korhan.org", "Why should your data leave your device?", 1, -24),
    ("distile", "distile", "What are your logs actually saying?", -1, 30),
    ("lexsearch", "lex-retrieval-demo", "Which search finds the right article of law?", 1, 20),
    ("fonts", "latent-space-fonts", "What lies between two typefaces?", -1, -34),
    ("quietedit", "quietedit", "Who changed the news, and kept quiet?", 1, -38),
    ("simple-case", "simple-case", "Can an agent build it, from specs to tests?", -1, -18),
    ("grad-cam", "grad-cam-xai", "What is the model really looking at?", 1, 33),
]


class ProjectPen(BasePen):
    """Collects an outline as SVG path, with every point put through `project`."""

    def __init__(self, glyphs, project):
        super().__init__(glyphs)
        self.project, self.parts = project, []

    def add(self, command, *points):
        self.parts.append(command + " ".join("%.1f %.1f" % self.project(*p) for p in points))

    def _moveTo(self, p): self.add("M", p)
    def _lineTo(self, p): self.add("L", p)
    def _qCurveToOne(self, a, b): self.add("Q", a, b)
    def _curveToOne(self, a, b, c): self.add("C", a, b, c)
    def _closePath(self): self.parts.append("z")


def text(string, x, y, size, weight, project=lambda x, y: (x, y), centred=False):
    font = FONTS[weight]
    scale, cmap, glyphs = size / font["head"].unitsPerEm, font.getBestCmap(), font.getGlyphSet()
    names = [cmap[ord(c)] for c in string]
    width = sum(glyphs[n].width for n in names) * scale
    if centred:
        x -= width / 2
    path = ""
    for name in names:
        pen = ProjectPen(glyphs, lambda gx, gy, x=x: project(x + gx * scale, y - gy * scale))
        glyphs[name].draw(pen)
        path += "".join(pen.parts)
        x += glyphs[name].width * scale
    return f'<path fill="{INK}" d="{path}"/>', width


def save(name, height, body, label):
    left = (WIDTH - POST) / 2
    (OUT / f"{name}.svg").write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" width="{WIDTH}" height="{height}" role="img" aria-label="{label}">
<defs><linearGradient id="p"><stop stop-color="#6f7a7d"/><stop offset=".4" stop-color="#b9c2c4"/><stop offset="1" stop-color="#6f7a7d"/></linearGradient></defs>
<path fill="url(#p)" d="M{left} 0h{POST}v{height}h-{POST}z"/>
{body}
</svg>
''')


def shade(color, factor):
    return "#" + "".join(f"{min(255, round(c * factor)):02x}" for c in color)


def sign(row, file, name, question, direction, turn):
    angle = radians(turn)
    # The viewer looks at the middle of the post, so upper and lower boards slope differently.
    horizon = (len(SIGNS) / 2 - row) * 26

    def at(depth):
        """Maps the board, with the post at x = 0 and its centre at y = 0, to the image."""
        def project(x, y):
            px = x * cos(angle) + depth * sin(angle)
            pz = x * sin(angle) - depth * cos(angle)
            k = CAMERA / (CAMERA + pz)
            return WIDTH / 2 + px * k, ROW / 2 + horizon + (y - horizon) * k
        return project

    front, back = at(12), at(5)
    short, long, tip, half = 128, 312, 42, 37
    outline = [(-short, -half), (long - tip, -half), (long, 0), (long - tip, half), (-short, half)]
    if direction < 0:
        outline = [(-x, y) for x, y in outline]
    start = -short + 20 if direction > 0 else -long + tip + 12
    a, b = [front(*p) for p in outline], [back(*p) for p in outline]
    body = ""
    for i in range(len(outline)):
        j = (i + 1) % len(outline)
        quad = [a[i], a[j], b[j], b[i]]
        body += f'<path fill="#a88600" d="M{"L".join("%.1f %.1f" % p for p in quad)}z"/>'
    face = shade((255, 207, 0), 1 - 0.16 * max(0, sin(angle)))
    body += f'<path fill="{face}" d="M{"L".join("%.1f %.1f" % p for p in a)}z"/>'
    ys = [p[1] for p in a + b]
    xs = [p[0] for p in a + b]
    assert min(ys) >= 0 and max(ys) <= ROW and min(xs) >= 0 and max(xs) <= WIDTH, (name, min(xs), max(xs), min(ys), max(ys))
    title, w1 = text(name, start, -4, 31, 800, front)
    line, w2 = text(question, start, 24, 19, 500, front)
    assert start + max(w1, w2) < (long - tip if direction > 0 else short - 10), name
    save(file, ROW, body + title + line, f"{name}: {question}")


place, _ = text("Bern", WIDTH / 2, 44, 27, 800, centred=True)
height, _ = text("540 m", WIDTH / 2, 66, 17, 500, centred=True)
save("bern", 84, f'<path fill="#fff" stroke="{INK}" stroke-width="2" d="M240 16h160v60h-160z"/>{place}{height}', "Bern, 540 m")
for row, data in enumerate(SIGNS):
    sign(row, *data)
save("foot", 36, "", "")
