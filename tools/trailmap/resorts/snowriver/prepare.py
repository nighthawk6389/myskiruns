"""Snowriver: per panel the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the PDF's page in the panel's box (resort.CLIPS), rendered at twice its size and reduced.
- Lines: the PDF's strokes (lines.py), picked as names.py says (tools/trailmap/join_names.py). Nearly all of them stop at their
  names and go on below: each is carried through its name by the letters' middles.

Writes in $SNOWRIVER_WORK/<panel> (default work/snowriver): map.png, pieces.json (one line per line of names.py, with its run's name),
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

W = os.path.abspath(os.environ.get('SNOWRIVER_WORK', os.path.join(REPO, 'work/snowriver')))


def image(pdf, clip, png):
    z, (x0, y0, x1, y1) = 2 * resort.SCALE, clip
    w, h = ((b - a) * resort.SCALE for a, b in ((x0, x1), (y0, y1)))
    p = pymupdf.open(pdf)[0].get_pixmap(matrix=pymupdf.Matrix(z, 0, 0, z, -x0 * z, -y0 * z), clip=pymupdf.Rect(*clip))
    assert (p.x, p.y, p.width, p.height) == (0, 0, 2 * w, 2 * h), (p.x, p.y, p.width, p.height)
    Image.frombytes('RGB', (p.width, p.height), p.samples).resize((w, h), Image.LANCZOS).save(png)


if __name__ == '__main__':
    pdf = os.path.join(W, 'map.pdf')
    L, letters = drawn.lines(pdf), drawn.letters(pdf)
    for panel, _name in resort.PANELS:
        folder, clip = os.path.join(W, panel), resort.CLIPS[panel]
        os.makedirs(folder, exist_ok=True)
        png = os.path.join(folder, 'map.png')
        if not os.path.exists(png) or os.environ.get('IMAGES'):
            image(pdf, clip, png)
        runs = [(nm, *v) for area, r in names.READING.items() if names.PANEL_OF[area] == panel for nm, v in r.items()]
        join_names.pieces(runs, L, lambda _colour: letters, clip, resort.SCALE, folder,
                          "Snowriver: the PDF's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
