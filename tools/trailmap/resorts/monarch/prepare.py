"""Monarch Mountain: its three maps, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

Each PDF is one flat picture, taken out of it as it is: a panel. lines.py finds the drawn lines, the green arrows and the letters by their
inks, and names.py says which of them are which run: joined on through the names (tools/trailmap/join_names.py).

Writes, per panel, in $MONARCH_WORK (default work/monarch): <panel>.jpg (the PDF's picture), <panel>/map.png (what the app shows),
<panel>/pieces.json (one line per line of names.py, with its run's name), <panel>/printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('MONARCH_WORK', os.path.join(REPO, 'work/monarch')))


def panel(name):
    folder = os.path.join(W, name)
    os.makedirs(folder, exist_ok=True)
    doc = pymupdf.open(folder + '.pdf')
    (picture,) = doc[0].get_images(full=True)
    with open(folder + '.jpg', 'wb') as f:
        f.write(doc.extract_image(picture[0])['image'])
    im = Image.open(folder + '.jpg').convert('RGB')
    assert im.size == resort.SHOWN[name], im.size
    im.save(os.path.join(folder, 'map.png'))
    L, letters, _symbols = drawn.read(W, name)
    join_names.pieces(names.READING[name], L, lambda colour: letters['black'],
                      resort.box(name), resort.SCALE, folder,
                      f"Monarch {name}: the map's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black', 'park': 'orange'})


if __name__ == '__main__':
    assert drawn.UNIT == resort.SCALE
    for p in resort.SHOWN:
        panel(p)
