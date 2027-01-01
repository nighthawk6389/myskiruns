"""Mt. Spokane: its two sides' map images, their runs' lines and printed names, for tools/trailmap/pdf_resort.py: each PDF's page, rendered and
cut to the mountain, and its strokes (lines.py), picked and joined through the printed names as names.py says (tools/trailmap/join_names.py).

Writes, per panel, in $MT_SPOKANE_WORK (default work/mt-spokane): <panel>/map.png (what the app shows), <panel>/pieces.json (one line per line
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
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('MT_SPOKANE_WORK', os.path.join(REPO, 'work/mt-spokane')))


def image(panel):
    z, clip = resort.SCALE[panel], pymupdf.Rect(*resort.box(panel))
    p = pymupdf.open(os.path.join(W, f'{panel}.pdf'))[0].get_pixmap(matrix=pymupdf.Matrix(2 * z, 2 * z), clip=clip)
    return Image.frombytes('RGB', (p.width, p.height), p.samples).resize((round(clip.width * z), round(clip.height * z)), Image.LANCZOS)


if __name__ == '__main__':
    for panel, _name in resort.PANELS:
        folder = os.path.join(W, panel)
        os.makedirs(folder, exist_ok=True)
        image(panel).save(os.path.join(folder, 'map.png'))
        L, letters = drawn.read(W, panel)
        join_names.pieces(names.READING[panel], L, lambda _colour, letters=letters: letters, resort.box(panel), resort.SCALE[panel],
                          folder, f"Mt. Spokane {panel}: the map's drawn lines, each with its run's name (prepare.py)")
