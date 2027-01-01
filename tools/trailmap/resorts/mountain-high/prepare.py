"""Mountain High: the two pictures of its trail map, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

Each map is one web PNG, about 1260 px wide, with every line, symbol and name drawn in, the lines 2 to 4 px wide. So a line is
routed between points read on it (names.py, in px of the picture) on a copy enlarged ZOOM times, where a route can keep to
the middle of so thin a line, over a cost that rises with a pixel's distance from the line's ink (INK), and never more than
CORRIDOR px from the straight way between two points. The printed symbols and names, which stand in a gap of the line, and
the marks on it (orange terrain features, yellow lamps) are joined straight. (Ski Cooper's way.)

Writes, per panel, in $MOUNTAIN_HIGH_WORK/<panel> (default work/mountain-high/<panel>): map.png (the picture without the rim
at its left edge), large.png (the enlarged copy), pieces.json (one line per line of names.py, with its run's name),
printed.json ({labels, symbols}, map px).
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

ROOT = os.path.abspath(os.environ.get('MOUNTAIN_HIGH_WORK', os.path.join(REPO, 'work/mountain-high')))
INK = {'green': (26, 158, 90), 'blue': (20, 129, 196), 'black': (3, 4, 5)}
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}
ZOOM = 3  # the copy the lines are routed on
SOFT = 45  # colour distance from the ink that doubles a pixel's cost
SNAP = 9  # px of the copy: how far a point read on a crop is moved onto its line
CORRIDOR = 13  # px of the copy, round the straight way between two points


def distance(R, ink):
    """Each pixel's distance from the ink's colour: 0 to about 200, lowest along the middle of a line."""
    d = np.abs(R.A.astype(np.int16) - ink).max(axis=2).astype(np.float32)
    return cv2.GaussianBlur(d, (5, 5), 1.2)


def snap(d, q, r):
    """The point moved to the pixel nearest the ink within r px, a far one having to be the clearer line."""
    x, y = q
    x0, y0 = max(0, x - r), max(0, y - r)
    win = d[y0:y + r + 1, x0:x + r + 1]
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
    return cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), 0.6, False).reshape(-1, 2).tolist()


def traced(R, dist, cls, line):
    """names.py's line as points: routed between single points in its colour's ink, straight along a list of them."""
    out, run = [], []

    def flush():
        if len(run) > 1:
            near = np.zeros(dist[cls].shape, np.uint8)
            cv2.polylines(near, [np.array(run, np.int32)], False, 1, 2 * CORRIDOR + 1)
            R.costs[(cls, False)] = np.where(near > 0, np.minimum(1 + (dist[cls] / SOFT) ** 2, OFF), 10 * OFF)
            out.extend(R.route(cls, run))
        else:
            out.extend(list(q) for q in run)
        run.clear()
    for p in line:
        if isinstance(p, tuple):
            run.append(snap(dist[cls], p, SNAP))
            continue
        flush()
        if isinstance(p, str):
            cls = p  # the line goes on in this colour
        else:
            out.extend(list(q) for q in p)
    flush()
    return out


def panel(name, image):
    W = os.path.join(ROOT, name)
    os.makedirs(W, exist_ok=True)
    small = Image.open(os.path.join(ROOT, image)).convert('RGB')
    small = small.crop((resort.LEFT, 0, small.width, small.height))
    small.save(os.path.join(W, 'map.png'))
    large = os.path.join(W, 'large.png')
    small.resize((small.width * ZOOM, small.height * ZOOM), Image.LANCZOS).save(large)
    R = Router(large, 'vail')
    R.snap = lambda cls, q, r=0: q  # the points are moved onto their lines here
    dist = {c: distance(R, ink) for c, ink in INK.items()}

    def enlarged(p):  # a pixel's middle in the copy; names.py counts from the picture's own edge
        if isinstance(p, str):
            return p
        if isinstance(p, list):
            return [enlarged(q) for q in p]
        return round((p[0] - resort.LEFT + 0.5) * ZOOM - 0.5), round((p[1] + 0.5) * ZOOM - 0.5)
    lines, labels = [], []
    for seq, (nm, rating, runs) in enumerate(names.READING[name]):
        cls = CLS[rating]
        at = [[(x - resort.LEFT, y) for x, y in p] for ln in runs for p in ln if isinstance(p, list)]
        for j, lab in enumerate(at):
            pts = [[round(x, 1), round(y, 1)] for x, y in (spread(lab, 12) if len(lab) > 1 else lab)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                           'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
        for ln in runs:
            way = smoothed(traced(R, dist, cls, [enlarged(p) for p in ln]))
            pts = [((x + 0.5) / ZOOM - 0.5, (y + 0.5) / ZOOM - 0.5) for x, y in way]
            lines.append({'id': len(lines), 'cls': cls, 'name': nm,
                          'lengthPx': round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                          'points': [[round(100 * x / small.width, 3), round(100 * y / small.height, 3)] for x, y in pts]})
    json.dump({'_source': f"Mountain High {name}: names.py's lines routed along the drawn ones (prepare.py)",
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {name}: {len(names.READING[name])} names, {len(lines)} lines, {len(labels)} labels')


if __name__ == '__main__':
    for p, im in resort.IMAGE.items():
        panel(p, im)
