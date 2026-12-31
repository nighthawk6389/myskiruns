"""Granite Peak: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the PDF's page in resort.CLIP, rendered at twice its size and reduced.
- Lines: the PDF's strokes (lines.py), picked as names.py says (tools/trailmap/join_names.py). Nearly all of them stop at their
  names and go on below: each is carried through its name by the letters' middles.

Writes in $GRANITE_PEAK_WORK (default work/granite-peak): map.png, pieces.json (one line per line of names.py, with its run's name),
printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('GRANITE_PEAK_WORK', os.path.join(REPO, 'work/granite-peak')))


def image(pdf, png):
    z, (x0, y0, x1, y1), (w, h) = 2 * resort.SCALE, resort.CLIP, resort.IMAGE
    p = pymupdf.open(pdf)[0].get_pixmap(matrix=pymupdf.Matrix(z, 0, 0, z, -x0 * z, -y0 * z), clip=pymupdf.Rect(x0, y0, x1, y1))
    assert (p.x, p.y) == (0, 0) and p.width >= 2 * w and p.height >= 2 * h, (p.x, p.y, p.width, p.height)
    Image.frombytes('RGB', (p.width, p.height), p.samples).crop((0, 0, 2 * w, 2 * h)).resize((w, h), Image.LANCZOS).save(png)


if __name__ == '__main__':
    png, pdf = os.path.join(W, 'map.png'), os.path.join(W, 'map.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(pdf, png)
    letters = drawn.letters(pdf)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], drawn.lines(pdf),
                      lambda _colour: letters, resort.CLIP, resort.SCALE, W,
                      "Granite Peak: the PDF's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
