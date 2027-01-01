"""Mad River Glen: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the full-size picture in resort.CROP, reduced to resort.IMAGE.
- Lines: the drawn ones (lines.py), picked as names.py says (tools/trailmap/join_names.py): each is carried through its name by the
  letters' middles.

Writes in $MAD_RIVER_GLEN_WORK (default work/mad-river-glen): map.png (what the app shows), pieces.json (one line per line of names.py,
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

W = os.path.abspath(os.environ.get('MAD_RIVER_GLEN_WORK', os.path.join(REPO, 'work/mad-river-glen')))

if __name__ == '__main__':
    png = os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        whole = Image.open(os.path.join(W, 'map.jpg')).convert('RGB')
        assert whole.size == (14758, 14700), whole.size
        whole.crop(resort.CROP).resize(resort.IMAGE, Image.LANCZOS).save(png)
    L, letters = drawn.read(W)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], L, lambda colour: letters.get(colour, []),
                      resort.CLIP, resort.SCALE, W, "Mad River Glen: the map's drawn lines, each with its run's name (prepare.py)")
