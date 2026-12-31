"""Whitewater: the four photographs of its trail map, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

Each photograph is a panel. lines.py finds the drawn lines and the labels by their inks, and names.py says which of them are which run:
joined end to end (tools/trailmap/join_names.py), straight on where a line stops short of a chair, a symbol or a line above it.

Writes, per panel, in $WHITEWATER_WORK/<panel> (default work/whitewater/<panel>): map.png (what the app shows), pieces.json (one line per
line of names.py, with its run's name), printed.json (a label where each name is printed).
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

ROOT = os.path.abspath(os.environ.get('WHITEWATER_WORK', os.path.join(REPO, 'work/whitewater')))


def panel(name):
    folder = os.path.join(ROOT, name)
    os.makedirs(folder, exist_ok=True)
    w, h, scale = resort.SHOWN[name]
    size = (round(w * scale), round(h * scale))
    im = drawn.picture(ROOT, name)
    (im if im.size == size else im.resize(size, Image.LANCZOS)).save(os.path.join(folder, 'map.png'))
    L, labels = drawn.read(ROOT, name)
    join_names.pieces(names.READING[name], L + labels, lambda colour: [], (0, 0, w, h), scale, folder,
                      f"Whitewater {name}: the map's drawn lines, each with its run's name (prepare.py)", ink={'expert': 'black'})


if __name__ == '__main__':
    for p in resort.SHOWN:
        panel(p)
