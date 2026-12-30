"""Lake Louise: the two map images, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

The resort publishes its map as two JPEGs, 1911 x 1912 px, of which the painting is the upper 1876 x 1136 (resort.BOX)
over a block of texts; the black lines are about 3 px wide, the green and blue ones 1.5 to 2, all blurred by the JPEG
and in colours the painting has too. So a line is routed between points read on it (names.py, in px of the whole
image) over a cost that rises with a pixel's distance from the line's ink (INK), and never more than CORRIDOR px from
the straight way between them. The printed symbol and name, which stand in a gap of the line, are joined straight.

Writes, per panel, in $LAKE_LOUISE_WORK/<panel> (default work/lake-louise/<panel>): map.png (the painting at its own
size), pieces.json (one line per line of names.py, with its run's name), printed.json ({labels, symbols}, map px).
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

ROOT = os.path.abspath(os.environ.get('LAKE_LOUISE_WORK', os.path.join(REPO, 'work/lake-louise')))
INK = {'green': (72, 163, 72), 'blue': (72, 130, 196), 'black': (20, 20, 22)}
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black', 'park': 'blue'}
SOFT = 45  # colour distance from the ink that doubles a pixel's cost
SNAP = 4  # px: how far a point read on a crop is moved onto its line
CORRIDOR = 7  # px round the straight way between two points


def distance(R, cls):
    """Each pixel's distance from the ink's colour: 0 to about 200, lowest along the middle of a line."""
    d = np.abs(R.A.astype(np.int16) - INK[cls]).max(axis=2).astype(np.float32)
    return cv2.GaussianBlur(d, (3, 3), 0.6)


def snap(d, q):
    """The point moved to the pixel nearest the ink within SNAP px, a far one having to be the clearer line."""
    x, y = q
    x0, y0 = max(0, x - SNAP), max(0, y - SNAP)
    win = d[y0:y + SNAP + 1, x0:x + SNAP + 1]
    ys, xs = np.mgrid[y0:y0 + win.shape[0], x0:x0 + win.shape[1]]
    i = np.unravel_index(int(np.argmin(win + 9 * np.hypot(xs - x, ys - y))), win.shape)
    return int(xs[i]), int(ys[i])


def spread(pts, pitch):
    """Points along the polyline through pts, about pitch px apart."""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / pitch))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def smoothed(pts):
    """The routed line without its pixel steps, its ends where they are."""
    p = np.array(spread(pts, 1.5), float)
    if len(p) > 9:
        w = np.exp(-0.5 * (np.arange(-4, 5) / 2) ** 2)
        for ax in (0, 1):
            q = np.r_[2 * p[0, ax] - p[4:0:-1, ax], p[:, ax], 2 * p[-1, ax] - p[-2:-6:-1, ax]]
            p[:, ax] = np.convolve(q, w / w.sum(), mode='valid')
    return cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), 0.3, False).reshape(-1, 2).tolist()


def traced(R, d, cls, line):
    """names.py's line as points: routed between single points, straight along a list of them and across a None."""
    out, run = [], []

    def flush():
        if len(run) > 1:
            near = np.zeros(d.shape, np.uint8)
            cv2.polylines(near, [np.array(run, np.int32)], False, 1, 2 * CORRIDOR + 1)
            R.costs[(cls, False)] = np.where(near > 0, np.minimum(1 + (d / SOFT) ** 2, OFF), 10 * OFF)
            out.extend(R.route(cls, run))
        else:
            out.extend(list(q) for q in run)
        run.clear()
    for p in line:
        if p is None or isinstance(p, list):
            flush()
            out.extend(list(q) for q in p or ())
        else:
            run.append(snap(d, p))
    flush()
    return out


def panel(name, box):
    W = os.path.join(ROOT, name)
    os.makedirs(W, exist_ok=True)
    png = os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        Image.open(os.path.join(ROOT, resort.JPEG[name])).convert('RGB').crop(box).save(png)
    R = Router(png, 'vail')
    R.snap = lambda cls, q, r=0: q  # the points are moved onto their lines here
    dist = {c: distance(R, c) for c in INK}
    (x0, y0, x1, y1) = box

    def here(p):
        return p and ([here(q) for q in p] if isinstance(p, list) else (p[0] - x0, p[1] - y0))
    lines, labels = [], []
    for seq, (_number, nm, rating, runs) in enumerate(names.READING[name]):
        cls, j = CLS[rating], 0
        for ln in map(here, runs):
            for lab in (p for p in ln if isinstance(p, list) and (len(p) > 1 or ln == [p])):
                pts = [[round(x, 1), round(y, 1)] for x, y in (spread(lab, 12) if len(lab) > 1 else lab)]
                labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                               'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
                j += 1
            if names.is_marker(ln):
                continue
            pts = smoothed(traced(R, dist[cls], cls, ln))
            lines.append({'id': len(lines), 'cls': cls, 'name': nm,
                          'lengthPx': round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                          'points': [[round(100 * x / (x1 - x0), 3), round(100 * y / (y1 - y0), 3)] for x, y in pts]})
    json.dump({'_source': f"Lake Louise {name}: names.py's lines routed along the drawn ones (prepare.py)",
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {name}: {len(names.READING[name])} names, {len(lines)} lines, {len(labels)} labels')


if __name__ == '__main__':
    for p, b in resort.BOX.items():
        panel(p, b)
