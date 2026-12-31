"""Mt. Hood Skibowl: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the resort's own full-size picture of its map, 6691 x 4138 px, made smaller (resort.IMAGE): what lies between is a photograph.
- Lines: the drawn lines (lines.py) and the short ones it leaves out (names.SHORT_LINES), picked as names.py says
  (tools/trailmap/join_names.py): each is carried through its name by the letters' middles.

Writes in $SKIBOWL_WORK (default work/skibowl): map.png (what the app shows), pieces.json (one line per line of names.py, with its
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

W = os.path.abspath(os.environ.get('SKIBOWL_WORK', os.path.join(REPO, 'work/skibowl')))


if __name__ == '__main__':
    full = os.path.join(W, 'full.png')
    im = Image.open(full).convert('RGB')
    assert im.size == tuple(round(v * drawn.UNIT) for v in resort.CLIP[2:])
    im.resize(resort.IMAGE, Image.LANCZOS).save(os.path.join(W, 'map.png'))
    lines, letters, _symbols = drawn.marks(full)
    L = [(c, p) for c in lines for p in lines[c]] + names.SHORT_LINES
    join_names.pieces([row for rows in names.READING.values() for row in rows], L, lambda colour: letters, resort.CLIP, resort.SCALE, W,
                      "Mt. Hood Skibowl: the map's drawn lines, each with its run's name (prepare.py)",
                      ink={'expert': 'black', 'park': 'orange'}, reach=6)
