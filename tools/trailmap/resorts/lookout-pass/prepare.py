"""Lookout Pass: its two paintings' map images, their runs' lines and printed names, for tools/trailmap/pdf_resort.py: the brochure's second
page, rendered and cut per panel, and its strokes (lines.py), picked and joined through the printed names as names.py says
(tools/trailmap/join_names.py).

The page is a whole painting of the front side with layers laid on it: the Northstar side's inset and the logo, the key, then the title, the
compass and the sponsor. The front's picture is drawn with the painting and the key alone, so that nothing covers it; the inset is a panel of
its own.

Writes, per panel, in $LOOKOUT_PASS_WORK (default work/lookout-pass): <panel>/map.png (what the app shows), <panel>/pieces.json (one line per
line of names.py, with its run's name), <panel>/printed.json (a label where each name is printed).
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

W = os.path.abspath(os.environ.get('LOOKOUT_PASS_WORK', os.path.join(REPO, 'work/lookout-pass')))
PDF = os.path.join(W, 'brochure.pdf')
INSET, KEY = b'/PlacedGraphic /MC0 BDC', b'/PlacedGraphic /MC1 BDC'  # where the two placed layers begin in the page's content


def image(panel):
    z, clip = resort.SCALE[panel], pymupdf.Rect(*resort.box(panel))
    doc = pymupdf.open(PDF)
    page = doc[1]
    if panel == 'front':
        content, (own, *others) = page.read_contents(), page.get_contents()
        inset, key = content.index(INSET), content.index(KEY)
        doc.update_stream(own, content[:inset] + content[key:content.index(b'/Artifact', key)])  # up to what follows the key
        for x in others:
            doc.update_stream(x, b' ')
    p = doc[1].get_pixmap(matrix=pymupdf.Matrix(2 * z, 2 * z), clip=clip)
    return Image.frombytes('RGB', (p.width, p.height), p.samples).resize((round(clip.width * z), round(clip.height * z)), Image.LANCZOS)


if __name__ == '__main__':
    for panel, _name in resort.PANELS:
        folder = os.path.join(W, panel)
        os.makedirs(folder, exist_ok=True)
        image(panel).save(os.path.join(folder, 'map.png'))
        L, letters = drawn.read(PDF, panel)
        join_names.pieces(names.READING[panel], L, lambda _colour, letters=letters: letters, resort.box(panel), resort.SCALE[panel],
                          folder, f"Lookout Pass {panel}: the map's drawn lines, each with its run's name (prepare.py)")
