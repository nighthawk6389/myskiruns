"""Saddleback: the map image and its runs' lines, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/saddleback/prepare.py      # regen.sh runs it

- Painting: twice as sharp as the PDF has it, from last season's picture (painting.py).
- Image: the PDF's second page in resort.CLIP with that painting in place of its own (tools/trailmap/matte_pdf_layer.py --replace).
- Lines: the map draws none but three dotted traverses, whose strokes are taken as they are. The others are the middles of the painted
  slopes through names.py's points (tools/trailmap/slope_trace.py), on the bare painting, or those points themselves.

Writes in $SADDLEBACK_WORK (default work/saddleback): painting.png, map.png, bare.png (the painting on the map's grid), pieces.json (one
line per line of names.py, with its run's name), printed.json (a label for each run).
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

W = os.path.abspath(os.environ.get('SADDLEBACK_WORK', os.path.join(REPO, 'work/saddleback')))
PDF, OLD = os.path.join(W, 'map.pdf'), os.path.join(W, 'map25.png')
ORANGE = (0.96, 0.51, 0.12)
# the dotted traverses, by the height (map px) of their two ends; Dazzler's goes on from its dots down the ridge's slope to Muleskinner
DOTS = {'Dazzler': (354, 311), 'Firefly': (454, 411), 'NW Pass': (554, 609)}
ON = {'Dazzler': [(1040, 356), (1000, 360), (950, 363), (905, 364)]}


def px(x, y):
    return (x - R.CLIP[0]) * R.SCALE, (y - R.CLIP[1]) * R.SCALE


def point(x, y):
    return x / R.SCALE + R.CLIP[0], y / R.SCALE + R.CLIP[1]


def images():
    paint, out, bare = (os.path.join(W, f) for f in ('painting.png', 'map.png', 'bare.png'))
    if all(map(os.path.exists, (paint, out, bare))) and not os.environ.get('IMAGES'):
        return bare
    subprocess.run([sys.executable, os.path.join(HERE, 'painting.py'), PDF, OLD, paint], check=True)
    page = pymupdf.open(PDF)[R.PAGE]
    info = max(page.get_image_info(xrefs=True), key=lambda i: i['width'] * i['height'])
    subprocess.run([sys.executable, os.path.join(T, 'matte_pdf_layer.py'), '--pdf', PDF, '--page', str(R.PAGE), '--out', out, '--scale',
                    str(R.SCALE), '--clip', ','.join(map(str, R.CLIP)), '--replace', f'{info["xref"]}={paint}'], check=True)
    im = Image.open(out).convert('RGB').crop((0, 0, *R.IMAGE))
    im.save(out)
    p, (x0, y0, x1, y1) = np.asarray(Image.open(paint).convert('RGB')), info['bbox']
    k, m = R.SCALE * (x1 - x0) / p.shape[1], R.SCALE * (y1 - y0) / p.shape[0]
    A = np.array([[k, 0, px(x0, y0)[0]], [0, m, px(x0, y0)[1]]])
    Image.fromarray(cv2.warpAffine(p, A, R.IMAGE, flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)).save(bare)
    return bare


def dotted():
    """The three traverses' strokes, east to west (NW Pass west to east on the page, so turned), map px."""
    got = {}
    for d in pymupdf.open(PDF)[R.PAGE].get_drawings():
        if d['type'] != 's' or not d['color'] or max(abs(a - b) for a, b in zip(d['color'], ORANGE)) > 0.02 or abs(d['width'] - 2) > 0.1:
            continue
        ends = [q for it in d['items'] for q in it[1:] if isinstance(q, pymupdf.Point)]
        a, b = sorted((px(q.x, q.y) for q in (ends[0], ends[-1])))
        for nm, (left, right) in DOTS.items():
            if abs(a[1] - left) < 3 and abs(b[1] - right) < 3:
                got[nm] = [b, a]
    assert set(got) == set(DOTS), got
    return got


def reading(bare):
    slopes, dots = Slopes(bare), dotted()

    def line(kind, what):
        if kind == 'marker':
            return [what]
        if kind == 'dots':
            return slopes.trace(dots[what] + ON.get(what, []), straight=True)
        return slopes.trace(what, straight=kind == 'points')
    for runs in names.READING.values():
        for nm, (rating, ls) in runs.items():
            out = []
            for it in ls:
                pts = line(*it) if isinstance(it[0], str) else [q for part in it for q in line(*part)]
                out.append([[point(x, y) for x, y in pts]])
            yield nm, rating, out


if __name__ == '__main__':
    runs = list(reading(images()))
    join_names.pieces(runs, [], lambda c: [], R.CLIP, R.SCALE, W,
                      "Saddleback: the middles of its painted slopes and its dotted traverses, each with its run's name (prepare.py)",
                      ink={'expert': 'black'})
