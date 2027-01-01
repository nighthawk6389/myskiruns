"""Cranmore: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: this season's PNG from the resort's trail map page, whole, as it is.
- Lines: the painted ones (lines.py), picked as names.py says (tools/trailmap/join_names.py): each is carried through its name by the
  letters' middles.

Writes in $CRANMORE_WORK (default work/cranmore): map.png (what the app shows), pieces.json (one line per line of names.py, with
its run's name), printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('CRANMORE_WORK', os.path.join(REPO, 'work/cranmore')))

if __name__ == '__main__':
    png = os.path.join(W, 'map-2627.png')
    whole = Image.open(png).convert('RGB')
    assert whole.size == resort.IMAGE, whole.size
    whole.save(os.path.join(W, 'map.png'))
    L, letters = drawn.marks(png)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], L, lambda colour: letters.get(colour, []),
                      resort.CLIP, resort.SCALE, W, "Cranmore: the map's painted lines, each with its run's name (prepare.py)",
                      ink={'park': 'orange'})
