"""Cannon Mountain: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the resort's image in resort.CLIP, pixel for pixel.
- Lines: the painted lines (lines.py) and the short ones it leaves out (names.SHORT_LINES), picked as names.py says
  (tools/trailmap/join_names.py): each is carried through its name by the letters' middles.

Writes in $CANNON_WORK (default work/cannon): painting.png (the whole painting: lines.py's units), map.png (what the app
shows), pieces.json (one line per line of names.py, with its run's name), printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('CANNON_WORK', os.path.join(REPO, 'work/cannon')))
PAINTING = (0, 0, 3600, 1664)  # px: above the facts and the notices


if __name__ == '__main__':
    png = os.path.join(W, 'painting.png')
    whole = Image.open(os.path.join(W, 'map.jpg')).convert('RGB').crop(PAINTING)
    whole.save(png)
    assert drawn.UNIT == resort.SCALE
    shown = whole.crop([v * resort.SCALE for v in resort.CLIP])
    assert shown.size == resort.IMAGE, shown.size
    shown.save(os.path.join(W, 'map.png'))
    lines, letters, _symbols = drawn.marks(png)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()],
                      [(c, p) for c in lines for p in lines[c]] + names.SHORT_LINES,
                      lambda colour: letters[colour], resort.CLIP, resort.SCALE, W,
                      "Cannon Mountain: the map's painted lines, each with its run's name (prepare.py)")
