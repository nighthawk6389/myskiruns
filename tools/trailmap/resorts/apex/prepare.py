"""Apex: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the 2023 PDF's page, rendered in the 2022 page's frame (resort.CLIP, IMAGE, PAGE_2023).
- Lines: the 2022 PDF's strokes (lines.py), picked as names.py says and joined through the printed names
  (tools/trailmap/join_names.py), in that page's points.

Writes in $APEX_WORK (default work/apex): map.png, pieces.json (one line per line of names.py, with its run's name),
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

W = os.path.abspath(os.environ.get('APEX_WORK', os.path.join(REPO, 'work/apex')))


def image(png):
    (x, y), (zx, zy) = resort.PAGE_2023
    page = pymupdf.open(os.path.join(W, 'map_2023.pdf'))[0]
    w, h = resort.IMAGE
    # the corner on a whole pixel: get_pixmap starts at the pixel its box begins in
    p = page.get_pixmap(matrix=pymupdf.Matrix(zx, 0, 0, zy, -x * zx, -y * zy), clip=pymupdf.Rect(x, y, x + w / zx, y + h / zy))
    assert (p.x, p.y) == (0, 0) and p.width >= w and p.height >= h, (p.x, p.y, p.width, p.height)
    Image.frombytes('RGB', (p.width, p.height), p.samples).crop((0, 0, w, h)).save(png)


if __name__ == '__main__':
    png, pdf = os.path.join(W, 'map.png'), os.path.join(W, 'map_2022.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(png)
    letters = drawn.letters(pdf)
    letters = {k: v + letters['orange'] for k, v in letters.items()}  # the parks' names, whatever their rating
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], drawn.lines(pdf),
                      letters.get, resort.CLIP, resort.SCALE, W,
                      "Apex: the 2022 PDF's drawn lines, joined through their printed names (prepare.py)",
                      ink={'expert': 'black'})
