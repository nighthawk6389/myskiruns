"""Cypress Mountain: its two mountains' map images, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Black Mountain: the PDF's page above its legend, rendered; its strokes (lines.py), which lie whole under the names.
- Mount Strachan: the flat picture (painting.py), its lines found by their ink (lines.py) and joined through the names.

Writes, per panel, in $CYPRESS_WORK (default work/cypress): <panel>/map.png (what the app shows), <panel>/pieces.json (one line per line
of names.py, with its run's name), <panel>/printed.json (a label where each name is printed).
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
import painting  # noqa: E402
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('CYPRESS_WORK', os.path.join(REPO, 'work/cypress')))


def image(panel):
    if panel == 'strachan':
        return painting.compose(os.path.join(W, 'map-2024.jpg'), os.path.join(W, 'map-2026.jpg'))[0]
    z, (w, h) = resort.SCALE[panel] / drawn.PT, resort.SHOWN[panel]
    p = pymupdf.open(os.path.join(W, 'black.pdf'))[0].get_pixmap(matrix=pymupdf.Matrix(2 * z, 2 * z))
    return Image.frombytes('RGB', (p.width, p.height), p.samples).crop((0, 0, 2 * w, 2 * h)).resize((w, h), Image.LANCZOS)


if __name__ == '__main__':
    for panel, _name in resort.PANELS:
        folder = os.path.join(W, panel)
        os.makedirs(folder, exist_ok=True)
        im = image(panel)
        assert im.size == resort.SHOWN[panel], im.size
        im.save(os.path.join(folder, 'map.png'))
        L, letters = drawn.read(W, panel)
        join_names.pieces(names.READING[panel], L, lambda colour, letters=letters: letters[colour], resort.box(panel), resort.SCALE[panel],
                          folder, f"Cypress Mountain {panel}: the map's drawn lines, each with its run's name (prepare.py)",
                          ink={'expert': 'black', 'park': 'black'})
