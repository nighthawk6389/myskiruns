"""Sunlight Mountain Resort: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the resort's own JPEG of its map, 3000 x 1515 px, as it is.
- Lines: the drawn lines (lines.py) and the short ones it leaves out (names.SHORT_LINES), cut where one is two runs' (names.SPLITS) and
  picked as names.py says (tools/trailmap/join_names.py): each is carried through its name by the letters' middles.

Writes in $SUNLIGHT_WORK (default work/sunlight): map.png (what the app shows), pieces.json (one line per line of names.py, with its
run's name), printed.json (a label where each name is printed).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import lines as drawn  # noqa: E402
import names  # noqa: E402
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('SUNLIGHT_WORK', os.path.join(REPO, 'work/sunlight')))


def split(L, colour, at):
    """The line of that colour nearest the place, cut in two there."""
    i = min((i for i, (c, _p) in enumerate(L) if c == colour), key=lambda i: join_names.away(at, L[i][1])[0])
    p = L[i][1]
    far, s = join_names.away(at, p)
    assert far < 1, f'no {colour} line to cut at {at}: the nearest is {far:.1f} away'
    return L[:i] + [(colour, join_names.cut(p, 0, s)), (colour, join_names.cut(p, s, join_names.along(p)[1][-1]))] + L[i + 1:]


if __name__ == '__main__':
    png = os.path.join(W, 'map.png')
    Image.open(os.path.join(W, 'map.jpg')).convert('RGB').save(png)
    assert drawn.UNIT == resort.SCALE and Image.open(png).size == resort.IMAGE
    lines, letters, _symbols = drawn.marks(png)
    L = [(c, p) for c in lines for p in lines[c]] + names.SHORT_LINES
    for colour, at in names.SPLITS:
        L = split(L, colour, at)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], L,
                      lambda colour: letters[colour], resort.CLIP, resort.SCALE, W,
                      "Sunlight: the map's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black', 'park': 'orange'})
