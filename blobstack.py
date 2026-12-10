"""Generate a stacked 'blob' typography graphic as pure vector SVG.

Each name sits on a rotated rounded box; the boxes are merged into one
organic shape with soft fillets. Text is converted to outlines (Helvetica).

Usage: python blobstack.py [seed]
"""
import math
import random
import sys

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTCollection
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.ops import unary_union

NAMES = """Ichigo Gubser
Azra Akinaltug
Amr Shahin
Milosz Münkner
Felicidad Sommer
Belen Suarez De Lemoine
Zuzanna Grzybowska
Sarvar Istadmurodov
Sebastian Dannenfeldt
Anna Aldinger
Petr Kossyi
Aleksandra Mitrovic
Maria Paula Pereira Alves
Maxim Schroeder
Clemens Schah Sedi""".splitlines()

# ---- parameters (font size = 1 unit of everything else) -----------------
FS = 60.0            # font size in px/pt
LEADING = 2.28       # line distance / font size
PAD_X = 0.40         # horizontal padding of each box
PAD_Y = 0.42         # vertical padding above/below cap height
MAX_ANGLE = 12.0      # max rotation per line in degrees
MAX_TILT = 0.26     # max vertical lift of a line's ends (x font size)
MAX_SHIFT = 1.6      # max horizontal shift of a line's centre
FILLET = 0.55        # radius of the soft inner curves between lines
CORNER = 0.42        # radius of the outer corners
BAR_LEN = 0.45       # length of the small separator bar
BAR_W = 0.055        # thickness of the separator bar
MARGIN = 1.0
UPPERCASE = True

FONT_PATH = "/System/Library/Fonts/Helvetica.ttc"
FONT_INDEX = 0       # 0 = Helvetica Regular


def load_font():
    font = TTCollection(FONT_PATH).fonts[FONT_INDEX]
    return font


def text_path(font, text, scale):
    """Return (svg path data in font units at origin baseline, advance width)."""
    cmap = font.getBestCmap()
    gs = font.getGlyphSet()
    hmtx = font["hmtx"]
    pen = SVGPathPen(gs)
    x = 0
    for ch in text:
        gname = cmap.get(ord(ch))
        if gname is None:
            gname = ".notdef"
        tp = TransformPen(pen, (1, 0, 0, 1, x, 0))
        gs[gname].draw(tp)
        x += hmtx[gname][0]
    return pen.getCommands(), x * scale


def poly_to_path(geom):
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    parts = []
    for p in polys:
        for ring in [p.exterior, *p.interiors]:
            pts = list(ring.coords)
            d = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts[:-1]) + " Z"
            parts.append(d)
    return " ".join(parts)


def build(seed, fg, bg, out):
    rnd = random.Random(seed)
    font = load_font()
    upm = font["head"].unitsPerEm
    scale = FS / upm
    cap = font["OS/2"].sCapHeight * scale

    lines = []
    for i, name in enumerate(NAMES):
        txt = name.upper() if UPPERCASE else name
        d, w = text_path(font, txt, scale)
        # long names tilt less, so neighbouring lines don't collide
        lim = min(MAX_ANGLE, math.degrees(math.atan(MAX_TILT * FS / (w / 2))))
        angle = rnd.uniform(-lim, lim)
        cx = rnd.uniform(-MAX_SHIFT, MAX_SHIFT) * FS
        cy = i * LEADING * FS
        lines.append(dict(d=d, w=w, angle=angle, cx=cx, cy=cy))

    rects = []
    for ln in lines:
        hw = ln["w"] / 2 + PAD_X * FS
        hh = cap / 2 + PAD_Y * FS
        r = box(-hw, -hh, hw, hh)
        r = affinity.rotate(r, ln["angle"], origin=(0, 0))
        rects.append(affinity.translate(r, ln["cx"], ln["cy"]))

    blob = unary_union(rects)
    f, c = FILLET * FS, CORNER * FS
    blob = blob.buffer(f, quad_segs=24).buffer(-f, quad_segs=24)
    blob = blob.buffer(-c, quad_segs=24).buffer(c, quad_segs=24)
    blob = blob.simplify(0.05)

    minx, miny, maxx, maxy = blob.bounds
    m = MARGIN * FS
    vx, vy = minx - m, miny - m
    vw, vh = (maxx - minx) + 2 * m, (maxy - miny) + 2 * m

    out_parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.1f} {vy:.1f} {vw:.1f} {vh:.1f}" '
        f'width="{vw:.0f}" height="{vh:.0f}">'
    ]
    if bg:
        out_parts.append(f'<rect x="{vx:.1f}" y="{vy:.1f}" width="{vw:.1f}" height="{vh:.1f}" fill="{bg}"/>')
    out_parts.append(f'<path d="{poly_to_path(blob)}" fill="{fg[0]}" fill-rule="evenodd"/>')

    for i, ln in enumerate(lines):
        # text: centre horizontally, cap height centred vertically
        x0 = -ln["w"] / 2
        base = cap / 2
        out_parts.append(
            f'<g transform="translate({ln["cx"]:.2f} {ln["cy"]:.2f}) rotate({ln["angle"]:.3f})">'
            f'<path transform="translate({x0:.2f} {base:.2f}) scale({scale:.6f} {-scale:.6f})" '
            f'd="{ln["d"]}" fill="{fg[1]}"/>'
        )
        if i > 0:
            gap = LEADING * FS - cap
            bx = rnd.uniform(-0.15, 0.15) * ln["w"]
            by = -cap / 2 - gap * 0.3
            L = BAR_LEN * FS
            out_parts.append(
                f'<rect x="{bx - L / 2:.2f}" y="{by - BAR_W * FS / 2:.2f}" width="{L:.2f}" '
                f'height="{BAR_W * FS:.2f}" fill="{fg[1]}"/>'
            )
        out_parts.append("</g>")
    out_parts.append("</svg>")
    with open(out, "w") as fh:
        fh.write("\n".join(out_parts))
    print("wrote", out)


if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    build(seed, ("#000", "#fff"), "#fff", f"names_black_on_white_{seed}.svg")
    build(seed, ("#fff", "#000"), "#000", f"names_white_on_black_{seed}.svg")
