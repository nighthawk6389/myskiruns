"""Homewood: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the 2026-27 map as skimap.org has it (4200 x 3615 px), whole.
- Lines: the drawn lines (lines.py), picked as names.py says (tools/trailmap/join_names.py): each is carried through its name by the
  letters' middles.

Writes in $HOMEWOOD_WORK (default work/homewood): map.png (the picture, for the checking tools), pieces.json (one line per line of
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

W = os.path.abspath(os.environ.get('HOMEWOOD_WORK', os.path.join(REPO, 'work/homewood')))


if __name__ == '__main__':
    im = Image.open(os.path.join(W, 'map_2026-27.jpg')).convert('RGB')
    assert im.size == tuple(v * drawn.UNIT for v in resort.CLIP[2:])
    im.save(os.path.join(W, 'map.png'))
    L, letters = drawn.lines(W)
    join_names.pieces([row for rows in names.READING.values() for row in rows], L, lambda colour: letters, resort.CLIP, resort.SCALE, W,
                      "Homewood: the map's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
