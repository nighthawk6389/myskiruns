"""Bretton Woods: the two map images, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

The PDF's map is one flattened image (5426 x 3414 px over 1233 pt) with the lines and names baked in, the Rosebrook
Glades inset under it another at the same scale; a few symbols lie over them as images of their own. The page is
rendered at the image's own resolution (NATIVE), the runs read on it (names.py) are routed along the painted lines,
and the map is written at SCALE (resort.py). The lines are solid, 9 to 10 px wide at NATIVE (the inset's 6 px), in the
PDF's exact blue, green and black (INK): a mask of the pixels near the ink, opened with a 3 px square and without its
specks (the dark trees), keeps the lines, and a cost that falls towards a line's middle keeps a route off its edges.

Writes, in $BRETTON_WOODS_WORK/<panel> (default work/bretton-woods/<panel>): native.png, map.png, pieces.json (one
line per entry of names.py, with its name), printed.json ({labels, symbols}, map px).
"""
import json
import math
import os
import sys

import cv2
import fitz
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import names  # noqa: E402
import resort  # noqa: E402
from route_trace import OFF, Router  # noqa: E402

ROOT = os.path.abspath(os.environ.get('BRETTON_WOODS_WORK', os.path.join(REPO, 'work/bretton-woods')))
PDF = os.path.join(ROOT, 'bw_2026-27.pdf')
INK = {'blue': (0, 174, 239), 'green': (0, 166, 81), 'black': (35, 31, 32)}
NEAR = 48  # how far each channel may be from the ink's
SPECK = 60  # px: smaller blobs are no line
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}
HALF = 5  # px: half a line's width at NATIVE
SYMBOL = 28  # px: round a glade's letters in its diamond or square
SNAP = 14  # px: how far a point read on a crop is moved onto its line


def image(panel, clip, scale):
    W = os.path.join(ROOT, panel)
    os.makedirs(W, exist_ok=True)
    native, png = os.path.join(W, 'native.png'), os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        page = fitz.open(PDF)[0]
        n = resort.NATIVE
        page.get_pixmap(matrix=fitz.Matrix(n, n), clip=fitz.Rect(clip), alpha=False).save(native)
        im = Image.open(native).convert('RGB')
        k = scale / n
        (im if k == 1 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)).save(png)
    return native


def centred(R, cls):
    """The router's cost for a class: 1 along the middle of its lines, 3 at their edges, OFF off them. Returns how far
    inside a line each pixel is."""
    m = (np.abs(R.A.astype(np.int16) - INK[cls]).max(axis=2) <= NEAR).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    _n, blob, stats, _c = cv2.connectedComponentsWithStats(m, connectivity=8)
    m[stats[blob, cv2.CC_STAT_AREA] < SPECK] = 0
    d = np.minimum(cv2.distanceTransform(m, cv2.DIST_L2, 5), HALF)
    c = np.full(m.shape, OFF)
    c[m > 0] = 1 + 2 * (HALF - d[m > 0]) / HALF
    R.costs[(cls, False)] = c
    return d


def snap(d, q):
    """The point moved to the middle of the line nearest it (SNAP px), or as read where there is none (a gap)."""
    x, y = q
    x0, y0 = max(0, x - SNAP), max(0, y - SNAP)
    win = d[y0:y + SNAP + 1, x0:x + SNAP + 1]
    ys, xs = np.mgrid[y0:y0 + win.shape[0], x0:x0 + win.shape[1]]
    score = np.where(win > 0, win - 0.35 * np.hypot(xs - x, ys - y), -1e9)
    i = np.unravel_index(int(np.argmax(score)), score.shape)
    return (int(xs[i]), int(ys[i])) if win[i] > 0 else (x, y)


def traced(R, d, cls, line):
    """names.py's line as points: routed between single points, straight along a list of them."""
    out, run = [], []

    def flush():
        nonlocal run
        if len(run) > 1:
            pts = R.route(cls, run)
            out.extend(pts if not out or tuple(out[-1]) != tuple(pts[0]) else pts[1:])
        elif run and (not out or tuple(out[-1]) != tuple(run[0])):
            out.append(list(run[0]))
        run = []
    for p in line:
        if isinstance(p, list):
            flush()
            out.extend(list(q) for q in p)
            continue
        run.append(snap(d, p))
    flush()
    return out


def spread(pts, pitch):
    """Points along the polyline through pts, about pitch px apart: a point per letter."""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / pitch))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def panel(name, clip, scale):
    native = image(name, clip, scale)
    R = Router(native, 'vail')
    R.snap = lambda cls, q, r=0: q  # the points are moved to their lines' middles here
    H, Wd = R.A.shape[:2]
    inside = {c: centred(R, c) for c in ('green', 'blue', 'black')}
    k = scale / resort.NATIVE
    lines, labels, off = [], [], []
    for seq, (nm, rating, labs, runs) in enumerate(names.READING[name]):
        cls = CLS[rating]
        # a glade's symbol on its line: straight through it, not round its white letters
        keep = (R.costs[(cls, False)].copy(), inside[cls].copy())
        for (x, y) in (lab[0] for lab in labs if len(lab) == 1 and runs):
            yy, xx = np.ogrid[:H, :Wd]
            disc = (xx - x) ** 2 + (yy - y) ** 2 <= SYMBOL ** 2
            R.costs[(cls, False)][disc] = 1
            inside[cls][disc] = HALF
        for ln in runs:
            pts = traced(R, inside[cls], cls, ln)
            c = R.costs[(cls, False)]
            bad = [p for p in ln if isinstance(p, tuple) and c[snap(inside[cls], p)[::-1]] >= OFF]
            if bad:
                off.append((nm, bad))
            lines.append({'id': len(lines), 'cls': cls, 'name': nm,
                          'lengthPx': round(k * sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                          'points': [[round(100 * x / Wd, 3), round(100 * y / H, 3)] for x, y in pts]})
        R.costs[(cls, False)], inside[cls] = keep
        for j, lab in enumerate(labs):
            pts = [[round(k * x, 1), round(k * y, 1)] for x, y in (spread(lab, 24) if len(lab) > 1 else lab)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                           'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
    W = os.path.join(ROOT, name)
    json.dump({'_source': f'Bretton Woods {name}: names.py lines routed along the painted ones (prepare.py)',
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {name}: {len(names.READING[name])} names, {len(lines)} lines, {len(labels)} labels')
    if os.environ.get('VERBOSE'):
        for nm, bad in off:
            print('    off any line:', nm, bad)


if __name__ == '__main__':
    for p, (clip, scale) in resort.SHEETS.items():
        panel(p, clip, scale)
