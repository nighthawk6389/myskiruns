"""Wolf Creek: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the PDF's page in resort.CLIP, rendered at twice its size and reduced (at its size the painting's pixels come out uneven).
  The resort's 10,800 px JPEG of the map is the same page, the PDF's 3,741 px painting enlarged: the PDF is all it takes. The
  older maps' copies of the painting are smaller still.
- Lines: the PDF's strokes (lines.py), picked as names.py says (tools/trailmap/join_names.py). They are drawn whole under the
  names, but for five that stop at one and are carried through it: Charisma, Thumper, Bunny Hop, Kelly Boyce Trail and 4x4.

Writes in $WOLF_CREEK_WORK (default work/wolf-creek): map.png, pieces.json (one line per line of names.py, with its run's name),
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

W = os.path.abspath(os.environ.get('WOLF_CREEK_WORK', os.path.join(REPO, 'work/wolf-creek')))


def image(pdf, png):
    z, (x0, y0, x1, y1), (w, h) = 2 * resort.SCALE, resort.CLIP, resort.IMAGE
    p = pymupdf.open(pdf)[0].get_pixmap(matrix=pymupdf.Matrix(z, 0, 0, z, -x0 * z, -y0 * z), clip=pymupdf.Rect(x0, y0, x1, y1))
    assert (p.x, p.y) == (0, 0) and p.width >= 2 * w and p.height >= 2 * h, (p.x, p.y, p.width, p.height)
    Image.frombytes('RGB', (p.width, p.height), p.samples).crop((0, 0, 2 * w, 2 * h)).resize((w, h), Image.LANCZOS).save(png)


if __name__ == '__main__':
    png, pdf = os.path.join(W, 'map.png'), os.path.join(W, 'map.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(pdf, png)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], drawn.lines(pdf),
                      lambda _colour: [], resort.CLIP, resort.SCALE, W,
                      "Wolf Creek: the PDF's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
