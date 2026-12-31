"""Bolton Valley: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the PDF's page in resort.CLIP, rendered at twice its size and reduced.
- Lines: the PDF's strokes (lines.py), joined through the names as names.py says (tools/trailmap/join_names.py). Where the map
  draws none, the middle of the run's painted slope (tools/trailmap/slope_trace.py, on that slope alone).

Writes in $BOLTON_VALLEY_WORK (default work/bolton-valley): map.png, pieces.json (one line per line of names.py, with its
run's name), printed.json (a label where each name is printed).
"""
import os
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import lines as drawn  # noqa: E402
import names  # noqa: E402
import resort  # noqa: E402
import slope_trace  # noqa: E402

W = os.path.abspath(os.environ.get('BOLTON_VALLEY_WORK', os.path.join(REPO, 'work/bolton-valley')))


def image(pdf, png):
    z, (x0, y0, x1, y1), (w, h) = 2 * resort.SCALE, resort.CLIP, resort.IMAGE
    p = pymupdf.open(pdf)[0].get_pixmap(matrix=pymupdf.Matrix(z, 0, 0, z, -x0 * z, -y0 * z), clip=pymupdf.Rect(x0, y0, x1, y1))
    assert (p.x, p.y) == (0, 0) and p.width >= 2 * w and p.height >= 2 * h, (p.x, p.y, p.width, p.height)
    Image.frombytes('RGB', (p.width, p.height), p.samples).crop((0, 0, 2 * w, 2 * h)).resize((w, h), Image.LANCZOS).save(png)


def reading(D):
    """names.py's runs, a slope's stretch as its points and a park's strokes in their orange."""
    z, slopes = drawn.ZOOM, {}
    for area in names.READING.values():
        for nm, (rating, ls) in area.items():
            out = []
            for line in ls:
                parts = []
                for it in line:
                    if it[0] == 'slope':
                        _s, steps, points = it
                        steps = steps if isinstance(steps, tuple) else (steps,)
                        if steps not in slopes:
                            slopes[steps] = slope_trace.Slopes(drawn.slope(D, steps))
                        it = [(x / z, y / z) for x, y in slopes[steps].trace([(round(x * z), round(y * z)) for x, y in points])]
                    elif rating == 'park' and not isinstance(it, list):
                        it = (it, 'park')
                    parts.append(it)
                out.append(parts)
            yield nm, 'blue' if rating == 'park' else rating, out


if __name__ == '__main__':
    png, pdf = os.path.join(W, 'map.png'), os.path.join(W, 'map.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(pdf, png)
    D = drawn.drawings(pdf)
    at = drawn.letters(D)
    at['blue'] += at['park']
    join_names.pieces(list(reading(D)), drawn.lines(D), at.get, resort.CLIP, resort.SCALE, W,
                      "Bolton Valley: the PDF's drawn lines and the middles of its slopes, each with its run's name (prepare.py)",
                      ink={'expert': 'black'})
