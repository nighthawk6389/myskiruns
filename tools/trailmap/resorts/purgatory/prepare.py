"""Purgatory: the images of its two 2026-27 maps, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Images: each PDF's page, cut to resort.PAGE's box and drawn at its scale; from the main map the legend's tab is left
  out (the painting goes on under it).
- Lines: lines.py's, picked as names.py says and joined through the printed names (tools/trailmap/join_names.py).

Writes, per panel, in $PURGATORY_WORK/<panel> (default work/purgatory/<panel>): map.png, pieces.json (one line per line of
names.py, with its run's name), printed.json (a label where each name is printed, in the page's points).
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

ROOT = os.path.abspath(os.environ.get('PURGATORY_WORK', os.path.join(REPO, 'work/purgatory')))
REACH = {'main': 5, 'couloir': 14}  # pt: how far a name's letters stand from the curve through it
STEP = {'main': 1, 'couloir': 4}  # pt between a line's points before they are thinned


def image(panel, source, box, scale, png):
    doc = pymupdf.open(os.path.join(ROOT, source))
    page = doc[0]
    px = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=pymupdf.Rect(*box), alpha=False)
    im = Image.frombytes('RGB', (px.width, px.height), px.samples)
    for tab in resort.OVER.get(panel, ()):  # the painting under a box of the page
        xref = max(page.get_images(full=True), key=lambda v: v[2])[0]
        x0, y0, x1, y1 = page.get_image_rects(xref)[0]
        pm = pymupdf.Pixmap(doc, xref)
        under = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
        k = pm.width / (x1 - x0)
        spot = [round((v - o) * scale) for v, o in zip(tab, (box[0], box[1]) * 2)]
        src = [(v / scale + o - q) * k for v, o, q in zip(spot, (box[0], box[1]) * 2, (x0, y0) * 2)]
        im.paste(under.resize((spot[2] - spot[0], spot[3] - spot[1]), Image.LANCZOS, src), spot[:2])
    im.save(png)


def panel_data(panel, source, box, scale):
    W = os.path.join(ROOT, panel)
    os.makedirs(W, exist_ok=True)
    png, pdf = os.path.join(W, 'map.png'), os.path.join(ROOT, source)
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(panel, source, box, scale, png)
    L, glyphs = drawn.lines(pdf, panel), drawn.glyphs(pdf, panel)
    runs = [(nm, *v) for area in names.READING[panel].values() for nm, v in area.items()]
    print(f'  {panel}:', end='')
    join_names.pieces(runs, L, lambda k: [c for kind, c in glyphs if kind == k], box, scale, W,
                      f"Purgatory {panel}: the PDF's drawn lines, joined through their printed names (prepare.py)",
                      ink={'expert': 'black'}, reach=REACH[panel], step=STEP[panel])


if __name__ == '__main__':
    for p, v in resort.PAGE.items():
        panel_data(p, *v)
