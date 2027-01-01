"""The Highlands: the map image and its runs' lines, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/the-highlands/prepare.py      # regen.sh runs it

- Image: the winter trail map PDF's page in resort.CLIP, with the 2023 PDF's copy of its painting, the same one half as large again, in
  place of its own (tools/trailmap/matte_pdf_layer.py --replace).
- Lines: the map draws none for its runs: they are names.py's points, read down the middle of each painted slope, joined and smoothed
  (tools/trailmap/slope_trace.py).

Writes in $THE_HIGHLANDS_WORK (default work/the-highlands): painting.png, map.png, bare.png (the painting on the map's grid), pieces.json
(one line per line of names.py, with its run's name), printed.json (a label for each run).
"""
import os
import subprocess
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path[:0] = [HERE, T]
import join_names  # noqa: E402
import names  # noqa: E402
import resort as R  # noqa: E402
from slope_trace import Slopes  # noqa: E402

W = os.path.abspath(os.environ.get('THE_HIGHLANDS_WORK', os.path.join(REPO, 'work/the-highlands')))
PDF, OLD = os.path.join(W, 'map.pdf'), os.path.join(W, 'map23.pdf')


def largest(pdf):
    return max(pymupdf.open(pdf)[0].get_image_info(xrefs=True), key=lambda i: i['width'] * i['height'])


def images():
    paint, out, bare = (os.path.join(W, f) for f in ('painting.png', 'map.png', 'bare.png'))
    if all(map(os.path.exists, (paint, out, bare))) and not os.environ.get('IMAGES'):
        return bare
    new, old = largest(PDF), largest(OLD)
    pm = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(pymupdf.open(OLD), old['xref']))  # Adobe RGB in the file
    pm.save(paint)
    subprocess.run([sys.executable, os.path.join(T, 'matte_pdf_layer.py'), '--pdf', PDF, '--out', out, '--scale', str(R.SCALE),
                    '--clip', ','.join(map(str, R.CLIP)), '--replace', f'{new["xref"]}={paint}'], check=True)
    im = Image.open(out).convert('RGB').crop((0, 0, *R.IMAGE))
    im.save(out)
    p, (x0, y0, x1, y1) = np.asarray(Image.open(paint).convert('RGB')), new['bbox']
    k, m = R.SCALE * (x1 - x0) / p.shape[1], R.SCALE * (y1 - y0) / p.shape[0]
    A = np.array([[k, 0, (x0 - R.CLIP[0]) * R.SCALE], [0, m, (y0 - R.CLIP[1]) * R.SCALE]])
    Image.fromarray(cv2.warpAffine(p, A, R.IMAGE, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)).save(bare)
    return bare


def reading(bare):
    """names.py's runs: (name, rating, lines), the lines in the page's points."""
    slopes = Slopes(bare)
    for runs in names.READING.values():
        for nm, (rating, lines) in runs.items():
            got = []
            for _how, pts in lines:
                q = slopes.trace(pts, straight=True)
                got.append([[(x / R.SCALE + R.CLIP[0], y / R.SCALE + R.CLIP[1]) for x, y in q]])
            yield nm, rating, got


if __name__ == '__main__':
    bare = images()
    join_names.pieces(list(reading(bare)), [], lambda c: [], R.CLIP, R.SCALE, W,
                      "The Highlands: the middles of its painted slopes, each with its run's name (prepare.py)", ink={'expert': 'black', 'park': 'orange'})
