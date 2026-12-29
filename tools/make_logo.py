"""Make the FM monogram: Source Serif 4 capitals, with the arm of the F running into the serif of the M.

Reads assets/fonts/source-serif-4-latin.woff2 (SIL Open Font Licence) and converts the letters to outlines.
Writes assets/logo-mark.svg (white letters, for the header and footer), assets/logo.svg (navy tile, for the
browser tab), assets/logo-180.png and assets/favicon-32.png.
Run:  python3 tools/make_logo.py   (needs fonttools, brotli, skia-pathops and Pillow)
"""
from pathlib import Path

import pathops
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[1] / "assets"
NAVY = "#1b2f63"


def rectangle(x0, y0, x1, y1):
    path = pathops.Path()
    pen = path.getPen()
    pen.moveTo((x0, y0))
    for point in ((x1, y0), (x1, y1), (x0, y1)):
        pen.lineTo(point)
    pen.closePath()
    return path


def monogram(weight, optical_size):
    font = instancer.instantiateVariableFont(
        TTFont(ASSETS / "fonts/source-serif-4-latin.woff2"), {"wght": weight, "opsz": optical_size})
    glyphs, outlines = font.getGlyphSet(), font["glyf"]
    f, m = outlines["F"], outlines["M"]
    top, end = f.yMax, f.xMax
    bar = 37 if weight < 500 else 60.5                   # thickness of the shared arm
    letter = pathops.Path()
    glyphs["F"].draw(letter.getPen(glyphSet=glyphs))
    # Cut the hanging serif from the arm of the F, then extend the arm into the M.
    letter = pathops.op(letter, rectangle(end - 110, top - 190, end + 20, top - bar), pathops.PathOp.DIFFERENCE)
    shift = end - m.xMin - 40
    second = pathops.Path()
    glyphs["M"].draw(TransformPen(second.getPen(glyphSet=glyphs), (1, 0, 0, 1, shift, 0)))
    result = pathops.op(letter, rectangle(end - 130, top - bar, shift + m.xMin + 90, top), pathops.PathOp.UNION)
    result = pathops.op(result, second, pathops.PathOp.UNION)
    return result


def placed(path, width, height, box_w, box_h):
    """Transform that centres the letters at the given width or height, whichever is smaller."""
    x0, y0, x1, y1 = path.bounds
    s = min(width / (x1 - x0), height / (y1 - y0))
    return (s, 0, 0, -s, box_w / 2 - s * (x0 + x1) / 2, box_h / 2 + s * (y0 + y1) / 2)


def svg_data(path, transform):
    pen = SVGPathPen(None, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    path.draw(TransformPen(pen, transform))
    return pen.getCommands()


class Polygons(BasePen):
    """Flatten the outlines for Pillow."""
    def __init__(self):
        super().__init__(None)
        self.shapes = []

    def _moveTo(self, p):
        self.shapes.append([p])

    def _lineTo(self, p):
        self.shapes[-1].append(p)

    def _curveToOne(self, b, c, d):
        a = self.shapes[-1][-1]
        for i in range(1, 13):
            t = i / 12
            u = 1 - t
            self.shapes[-1].append(tuple(u**3*a[k] + 3*u*u*t*b[k] + 3*u*t*t*c[k] + t**3*d[k] for k in (0, 1)))


def png(path, size, width, radius, name):
    big = size * 8
    image = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, big - 1, big - 1), radius * big, fill=NAVY)
    pen = Polygons()
    path.draw(TransformPen(pen, placed(path, width * big, big, big, big)))
    for shape in pen.shapes:
        draw.polygon(shape, fill="white")
    image.resize((size, size), Image.LANCZOS).save(ASSETS / name, optimize=True)


if __name__ == "__main__":
    mark, small = monogram(400, 40), monogram(600, 14)
    (ASSETS / "logo-mark.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 40" role="img" aria-label="FM">'
        f'<path fill="#fffaf0" d="{svg_data(mark, placed(mark, 72, 40, 72, 40))}"/></svg>\n')
    (ASSETS / "logo.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="FM">'
        f'<rect width="64" height="64" rx="8" fill="{NAVY}"/>'
        f'<path fill="#fff" d="{svg_data(small, placed(small, 54, 64, 64, 64))}"/></svg>\n')
    png(mark, 180, .7, 0, "logo-180.png")
    png(small, 32, .86, .12, "favicon-32.png")
