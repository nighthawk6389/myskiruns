"""Welch Village: its two maps, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Front: the JPEG on the resort's trail map page, as it is (1,500 px wide; the same map in the PDF is smaller).
- Back Bowl: the picture on the PDF's second page (1,584 px wide; the one on the web page is half that), cut out of its black frame.
- Lines: lines.py finds them and the letters by their inks; names.py says which are which run, joined on through the names (join_names.py).

Writes, per panel, in $WELCH_WORK (default work/welch-village): <panel>/map.png (what the app shows), <panel>/pieces.json (one line per line of
names.py, with its run's name), <panel>/printed.json (a label where each name is printed).
"""
import os
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import lines as drawn  # noqa: E402
import names  # noqa: E402
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('WELCH_WORK', os.path.join(REPO, 'work/welch-village')))
FRAME = (153, 65, 1428, 1097)  # px of the PDF's second picture: the map in its black frame


def pictures():
    """{panel: its picture}"""
    doc = pymupdf.open(os.path.join(W, 'map.pdf'))
    (picture,) = doc[1].get_images()
    p = pymupdf.Pixmap(doc, picture[0])
    return {'front': Image.open(os.path.join(W, 'front.jpg')).convert('RGB'),
            'back': Image.frombytes('RGB', (p.width, p.height), p.samples).crop(FRAME)}


def panel(name, im):
    folder = os.path.join(W, name)
    os.makedirs(folder, exist_ok=True)
    assert im.size == resort.SHOWN[name], im.size
    im.save(os.path.join(folder, 'map.png'))
    L, letters, _symbols = drawn.read(W, name)
    join_names.pieces(names.READING[name], L, lambda colour: letters[colour], resort.box(name), resort.SCALE[name], folder,
                      f"Welch Village {name}: the map's drawn lines, each with its run's name (prepare.py)",
                      ink={'expert': 'black', 'park': 'orange'})


if __name__ == '__main__':
    for p, picture in pictures().items():
        assert resort.SCALE[p] == drawn.UNIT / drawn.ZOOM[p]
        panel(p, picture)
