"""Silver Mountain Resort: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the resort's own picture of its map, 1920 x 1198 px, as it is.
- Lines: the drawn lines (lines.py) and the short ones it leaves out (names.SHORT_LINES), picked as names.py says
  (tools/trailmap/join_names.py): each is carried through its name by the middles of the letters.

Writes in $SILVER_MOUNTAIN_WORK (default work/silver-mountain): map.png (what the app shows), pieces.json (one line per line of names.py,
with its run's name), printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('SILVER_MOUNTAIN_WORK', os.path.join(REPO, 'work/silver-mountain')))


if __name__ == '__main__':
    png = os.path.join(W, 'map.png')
    Image.open(os.path.join(W, 'full.webp')).convert('RGB').save(png)
    assert drawn.UNIT == resort.SCALE and Image.open(png).size == resort.IMAGE
    lines, letters, _symbols = drawn.marks(png)
    L = [(c, p) for c in lines for p in lines[c]] + names.SHORT_LINES
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], L,
                      lambda _colour: letters['black'], resort.CLIP, resort.SCALE, W,
                      "Silver Mountain: the map's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
