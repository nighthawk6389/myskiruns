"""Ski Santa Fe: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the one in the resort's 2024 PDF, as it is.
- Lines: the 2019-20 PDF's (lines.py), picked as names.py says and joined through the printed names
  (tools/trailmap/join_names.py), in that page's points; resort.CLIP and SCALE lay them on the image.

Writes in $SKI_SANTA_FE_WORK (default work/ski-santa-fe): map.png, pieces.json (one line per line of names.py, with its
run's name), printed.json (a label where each name is printed).
"""
import io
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

W = os.path.abspath(os.environ.get('SKI_SANTA_FE_WORK', os.path.join(REPO, 'work/ski-santa-fe')))


def image(png):
    doc = pymupdf.open(os.path.join(W, 'ski-santa-fe_2024.pdf'))
    xref = max(doc[0].get_images(full=True), key=lambda v: v[2] * v[3])[0]
    im = Image.open(io.BytesIO(doc.extract_image(xref)['image'])).convert('RGB')
    assert im.size == resort.IMAGE, f'an image of {im.size}, not {resort.IMAGE}'
    im.save(png)


if __name__ == '__main__':
    png, old = os.path.join(W, 'map.png'), os.path.join(W, 'ski-santa-fe_2019-20.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(png)
    letters = drawn.letters(old)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], drawn.lines(old),
                      lambda k: letters, resort.CLIP, resort.SCALE, W,
                      "Ski Santa Fe: the 2019-20 PDF's drawn lines, joined through their printed names (prepare.py)",
                      ink={'expert': 'black'})
