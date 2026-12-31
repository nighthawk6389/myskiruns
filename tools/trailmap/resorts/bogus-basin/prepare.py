"""Bogus Basin: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the PDF's page in resort.CLIP, 0.9 px per pt.
- Lines: the PDF's strokes and cat tracks (lines.py), picked as names.py says (tools/trailmap/join_names.py). They are drawn whole
  under the names, so only the runs in several strokes are joined.

Writes in $BOGUS_WORK (default work/bogus-basin): map.png, pieces.json (one line per line of names.py, with its run's name),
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

W = os.path.abspath(os.environ.get('BOGUS_WORK', os.path.join(REPO, 'work/bogus-basin')))


def image(pdf, png):
    z, (x0, y0, x1, y1), (w, h) = resort.SCALE / resort.UNIT, [v * resort.UNIT for v in resort.CLIP], resort.IMAGE
    p = pymupdf.open(pdf)[0].get_pixmap(matrix=pymupdf.Matrix(z, 0, 0, z, -x0 * z, -y0 * z), clip=pymupdf.Rect(x0, y0, x1, y1))
    assert (p.x, p.y) == (0, 0) and p.width >= w and p.height >= h, (p.x, p.y, p.width, p.height)
    Image.frombytes('RGB', (p.width, p.height), p.samples).crop((0, 0, w, h)).save(png)


if __name__ == '__main__':
    png, pdf = os.path.join(W, 'map.png'), os.path.join(W, 'map.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(pdf, png)
    letters = drawn.letters(pdf)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], drawn.lines(pdf),
                      lambda _colour: letters, resort.CLIP, resort.SCALE, W,
                      "Bogus Basin: the PDF's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
