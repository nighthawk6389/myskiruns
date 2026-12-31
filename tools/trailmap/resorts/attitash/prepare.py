"""Attitash: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: this season's, from Vail Resorts' image server (4990 x 3539 px, sharper than the PDF's painting), without the sponsors below it.
- Lines: the 2023-24 web export's strokes laid on it, and the few drawn since (lines.py), picked as names.py says
  (tools/trailmap/join_names.py): each is carried through its name by the letters' middles.

Writes in $ATTITASH_WORK (default work/attitash): map.png (what the app shows), pieces.json (one line per line of names.py, with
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

W = os.path.abspath(os.environ.get('ATTITASH_WORK', os.path.join(REPO, 'work/attitash')))

if __name__ == '__main__':
    whole = Image.open(os.path.join(W, 'scene7.png')).convert('RGB')
    box = [v * drawn.IMAGE_UNIT for v in resort.CLIP]
    whole.resize(resort.IMAGE, Image.LANCZOS, box=box, reducing_gap=3).save(os.path.join(W, 'map.png'))
    old = os.path.join(W, 'map23.pdf')
    letters = drawn.letters(old)
    join_names.pieces([(nm, *v) for area in names.READING.values() for nm, v in area.items()], drawn.lines(old),
                      lambda colour: letters, resort.CLIP, resort.SCALE, W,
                      "Attitash: the map's drawn lines, each with its run's name (prepare.py)", ink={'park': 'orange'})
