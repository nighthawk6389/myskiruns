"""Belleayre: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: painting.py's picture (the older edition's sharper copy with this season's changes laid on), reduced to resort.IMAGE.
- Lines: the drawn ones (lines.py), picked as names.py says (tools/trailmap/join_names.py): each is carried through its name by the
  letters' middles.

Writes in $BELLEAYRE_WORK (default work/belleayre): whole.png (the picture at full size, which lines.py reads), map.png (what the app shows),
pieces.json (one line per line of names.py, with its run's name), printed.json (a label where each name is printed).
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
import painting  # noqa: E402
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('BELLEAYRE_WORK', os.path.join(REPO, 'work/belleayre')))

if __name__ == '__main__':
    whole = Image.fromarray(painting.compose(os.path.join(W, 'map.pdf'), os.path.join(W, 'older.pdf')))
    assert whole.size == (4757, 3165), whole.size
    whole.save(os.path.join(W, 'whole.png'), compress_level=1)
    whole.resize(resort.IMAGE, Image.LANCZOS).save(os.path.join(W, 'map.png'))
    L, letters = drawn.read(W)
    ink = {'expert': 'black'}
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], L, lambda colour: letters.get(colour, []),
                      resort.CLIP, resort.SCALE, W, "Belleayre: the map's drawn lines, each with its run's name (prepare.py)", ink)
