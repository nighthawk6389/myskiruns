"""Great Divide: the map image, its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

The resort's map is one flattened JPEG (6880 x 3096 px): sharp solid colours, the runs' lines about 5 px wide (Rawhide
Road's 1 or 2 px, a paler blue: 'thin') in the map's blue, green and black, Rascal's in the parks' orange: INK. The runs read on it (names.py, in px
of the whole image) are routed along the ink; a run with no line drawn is the stretch from its symbol along its name.
Trees and letters share the lines' colours, so a line is routed between points read on it, never found by colour alone.

Writes, in $GREAT_DIVIDE_WORK (default work/great-divide): native.png (the part with runs, resort.BOX), map.png (the
same, resort.SHRINK), pieces.json (one line per run, with its name), printed.json ({labels, symbols}, map px). VERBOSE=1
lists the points off any line.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import names  # noqa: E402
import resort  # noqa: E402
from route_trace import OFF, Router  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
W = os.path.abspath(os.environ.get('GREAT_DIVIDE_WORK', os.path.join(REPO, 'work/great-divide')))
JPG = os.path.join(W, 'map_2026-27.jpg')
INK = {'blue': ((0, 166, 234), 70), 'green': ((24, 178, 75), 45), 'black': ((35, 31, 32), 45),
       'orange': ((240, 135, 45), 45),
       'thin': ((90, 150, 165), 60)}  # colour, and how far each channel may be from it
AWAY = 1.5  # cost: 1 on the ink, this much more per px away from it, up to OFF
SNAP = 9  # px: how far a point read on a crop is moved onto its line
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}


def costs(R, cls):
    """The router's cost for an ink, 1 along the middle of its lines and rising away from them; returns how far inside
    a line each pixel is (0: off the ink)."""
    colour, near = INK[cls]
    m = (np.abs(R.A.astype(np.int16) - colour).max(axis=2) <= near).astype(np.uint8)
    d = np.minimum(cv2.distanceTransform(m, cv2.DIST_L2, 5), 2.5)
    c = np.minimum(3 + AWAY * cv2.distanceTransform(1 - m, cv2.DIST_L2, 5), OFF)
    c[m > 0] = 1 + (2.5 - d[m > 0]) / 2.5
    R.costs[(cls, False)] = c
    return d


def snap(d, q):
    """The point moved to the middle of the ink nearest it (SNAP px), or as read where there is none."""
    x, y = q
    x0, y0 = max(0, x - SNAP), max(0, y - SNAP)
    win = d[y0:y + SNAP + 1, x0:x + SNAP + 1]
    ys, xs = np.mgrid[y0:y0 + win.shape[0], x0:x0 + win.shape[1]]
    score = np.where(win > 0, win - 0.35 * np.hypot(xs - x, ys - y), -1e9)
    i = np.unravel_index(int(np.argmax(score)), score.shape)
    return (int(xs[i]), int(ys[i])) if win[i] > 0 else (x, y)


def spread(pts, pitch):
    """Points along the polyline through pts, about pitch px apart."""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / pitch))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def smoothed(pts):
    """The routed line without its pixel steps."""
    p = np.array(spread(pts, 3), float)
    if len(p) > 9:
        w = np.exp(-0.5 * (np.arange(-4, 5) / 2) ** 2)
        for ax in (0, 1):  # reflected about its ends, which stay where they are
            q = np.r_[2 * p[0, ax] - p[4:0:-1, ax], p[:, ax], 2 * p[-1, ax] - p[-2:-6:-1, ax]]
            p[:, ax] = np.convolve(q, w / w.sum(), mode='valid')
    return cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), 0.5, False).reshape(-1, 2).tolist()


def traced(R, d, cls, line):
    """names.py's line as points: routed between single points, straight along a list of them and across a None."""
    out, run = [], []

    def flush():
        out.extend(R.route(cls, run) if len(run) > 1 else [list(q) for q in run])
        run.clear()
    for p in line:
        if p is None or isinstance(p, list):
            flush()
            out.extend(list(q) for q in p or ())
        else:
            run.append(snap(d, p))
    flush()
    return out


def main():
    x0, y0, x1, y1 = resort.BOX
    native, png = os.path.join(W, 'native.png'), os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        im = Image.open(JPG).convert('RGB').crop(resort.BOX)
        im.save(native)
        im.resize((round(im.width * resort.SHRINK), round(im.height * resort.SHRINK)), Image.LANCZOS).save(png)
    R = Router(native, 'vail')
    R.snap = lambda cls, q, r=0: q  # the points are moved to their lines' middles here
    inside = {c: costs(R, c) for c in INK}

    def here(p):
        return p and ([here(q) for q in p] if isinstance(p, list) else (p[0] - x0, p[1] - y0))
    lines, labels = [], []
    for seq, row in enumerate(names.READING):
        nm, rating, labs, runs = row[:4]
        cls = row[4] if len(row) > 4 else CLS[rating]
        for ln in runs:
            pts = smoothed(traced(R, inside[cls], cls, here(ln)))
            off = [p for p in ln if isinstance(p, tuple) and not inside[cls][snap(inside[cls], here(p))[::-1]]]
            if off and os.environ.get('VERBOSE'):
                print('    off any line:', nm, off)
            lines.append({'id': len(lines), 'cls': CLS[rating], 'name': nm,
                          'lengthPx': round(resort.SHRINK * sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                          'points': [[round(100 * x / (x1 - x0), 3), round(100 * y / (y1 - y0), 3)] for x, y in pts]})
        for j, lab in enumerate(here(labs)):
            pts = [[round(resort.SHRINK * x, 1), round(resort.SHRINK * y, 1)]
                   for x, y in (spread(lab, 24) if len(lab) > 1 else lab)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                           'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
    json.dump({'_source': "Great Divide map: names.py's lines routed along the drawn ones (prepare.py)",
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(names.READING)} names, {len(lines)} lines, {len(labels)} labels')


if __name__ == '__main__':
    main()
