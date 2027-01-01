"""Sunrise Park: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the map as the resort has it (2500 x 1406 px), whole.
- Lines: the drawn lines (lines.py), picked as names.py says (tools/trailmap/join_names.py): each is carried through its name by the
  letters' middles.

Writes in $SUNRISE_PARK_WORK (default work/sunrise-park): map.png (the picture, for the checking tools), pieces.json (one line per line of
names.py, with its run's name), printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('SUNRISE_PARK_WORK', os.path.join(REPO, 'work/sunrise-park')))


if __name__ == '__main__':
    im = Image.open(os.path.join(W, 'map.jpg')).convert('RGB')
    assert im.size == tuple(v * drawn.UNIT for v in resort.CLIP[2:])
    im.save(os.path.join(W, 'map.png'))
    found, letters = drawn.marks(os.path.join(W, 'map.jpg'))
    L = [(k, q) for k in found for q in found[k]]
    join_names.pieces([row for rows in names.READING.values() for row in rows], L, lambda colour: letters, resort.CLIP, resort.SCALE, W,
                      "Sunrise Park: the map's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
