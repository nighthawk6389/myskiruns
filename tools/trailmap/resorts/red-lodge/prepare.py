"""Red Lodge Mountain: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: this season's PDF is flat pictures at 2808 x 1368 px. The 2024 one is the same artwork in the same frame at 5850 x 2850, twice as
  sharp: that one, with the one strip the two differ in taken from this season's (CHANGED: it paints trees over what was left of the
  old line of Lower Buckin' Chute).
- Lines: the painted lines (lines.py) and the short ones it leaves out (names.SHORT_LINES), cut where one is two runs' (names.SPLITS) and
  picked as names.py says (tools/trailmap/join_names.py): each is carried through its name by the letters' middles.

Writes in $RED_LODGE_WORK (default work/red-lodge): painting.png (the whole page: lines.py's units), map.png (what the app
shows), pieces.json (one line per line of names.py, with its run's name), printed.json (a label where each name is printed).
"""
import os
import sys

import cv2
import fitz
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import lines as drawn  # noqa: E402
import names  # noqa: E402
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('RED_LODGE_WORK', os.path.join(REPO, 'work/red-lodge')))
PAGE = 5850  # px across, the 2024 PDF's own
CHANGED = (1880, 585, 2350, 735)  # px of this season's pictures


def page(pdf, across):
    p = fitz.open(os.path.join(W, pdf))[0]
    z = across / p.rect.width
    pix = p.get_pixmap(matrix=fitz.Matrix(z, z))
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)


def painting():
    sharp, now = page('map24.pdf', PAGE), page('map.pdf', 2808)
    k = sharp.width / now.width
    small = np.asarray(sharp.resize(now.size, Image.LANCZOS)).astype(int)
    differ = (np.abs(small - np.asarray(now).astype(int)).max(2) > 30).astype(np.uint8)
    differ = cv2.dilate(cv2.morphologyEx(differ, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((13, 13), np.uint8))
    soft = cv2.GaussianBlur(cv2.resize(differ.astype(np.float32), sharp.size, interpolation=cv2.INTER_LINEAR), (0, 0), 5)
    m = np.zeros(soft.shape, np.float32)
    x0, y0, x1, y1 = (round(v * k) for v in CHANGED)
    m[y0:y1, x0:x1] = np.clip(soft[y0:y1, x0:x1], 0, 1)
    m = m[..., None]
    a, b = (np.asarray(im).astype(np.float32) for im in (sharp, now.resize(sharp.size, Image.LANCZOS)))
    return Image.fromarray(np.clip(np.round(a * (1 - m) + b * m), 0, 255).astype(np.uint8))


def split(L, colour, at):
    """The line of that colour nearest the place, cut in two there."""
    i = min((i for i, (c, _p) in enumerate(L) if c == colour), key=lambda i: join_names.away(at, L[i][1])[0])
    p = L[i][1]
    far, s = join_names.away(at, p)
    assert far < 1, f'no {colour} line to cut at {at}: the nearest is {far:.1f} away'
    return L[:i] + [(colour, join_names.cut(p, 0, s)), (colour, join_names.cut(p, s, join_names.along(p)[1][-1]))] + L[i + 1:]


if __name__ == '__main__':
    png = os.path.join(W, 'painting.png')
    whole = painting()
    whole.save(png)
    assert drawn.UNIT == resort.SCALE
    shown = whole.crop([v * resort.SCALE for v in resort.CLIP])
    assert shown.size == resort.IMAGE, shown.size
    shown.save(os.path.join(W, 'map.png'))
    lines, letters, _symbols = drawn.marks(png)
    L = [(c, p) for c in lines for p in lines[c]] + names.SHORT_LINES
    for colour, at in names.SPLITS:
        L = split(L, colour, at)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], L,
                      lambda colour: letters[colour], resort.CLIP, resort.SCALE, W,
                      "Red Lodge Mountain: the map's painted lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
