"""Magic Mountain: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the PDF's one picture, as it is (3,000 px wide).
- Lines: the drawn ones and the name tags on them (lines.py), picked as names.py says and joined (tools/trailmap/join_names.py).

Writes in $MAGIC_WORK (default work/magic-mountain): map.png (what the app shows), pieces.json (one line per line of names.py, with its run's
name), printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('MAGIC_WORK', os.path.join(REPO, 'work/magic-mountain')))

if __name__ == '__main__':
    A = drawn.picture(W)
    assert A.shape[1::-1] == resort.IMAGE, A.shape
    Image.fromarray(A).save(os.path.join(W, 'map.png'))
    L, tags = drawn.marks(A)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], L + tags, lambda colour: [], resort.CLIP,
                      resort.SCALE, W, "Magic Mountain: the map's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})
