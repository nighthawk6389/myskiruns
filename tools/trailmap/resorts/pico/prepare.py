"""Pico Mountain: the map image, its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/pico/prepare.py      # regen.sh runs it

The PDF is one flat picture, every line, symbol and name painted in, with a small one laid over it (the orange oval on Panhandler): it is
rendered at the picture's own size. A line is routed between the points read on it (names.py) over a cost that rises with a pixel's
distance from the line's ink (INK), and never more than CORRIDOR px from the straight way between two points; the printed symbol and name,
which stand in a gap of the line, are joined straight. A gladed run without a line has the points read down the middle of its woods, joined
and smoothed (tools/trailmap/slope_trace.py, straight). As Holiday Valley's.

Writes in $PICO_WORK (default work/pico): map.png, map.jpg (the app's image), pieces.json (one line per line of names.py, with its run's
name), printed.json ({labels, symbols}, in names.py's px).
"""
import json
import math
import os
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import names  # noqa: E402
import resort  # noqa: E402
from route_trace import OFF, Router  # noqa: E402
from slope_trace import Slopes  # noqa: E402

W = os.path.abspath(os.environ.get('PICO_WORK', os.path.join(REPO, 'work/pico')))
Z = resort.SCALE  # px of the image per px of names.py
INK = {'green': (0, 139, 76), 'blue': (0, 176, 223), 'black': (35, 31, 32)}
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}  # a run's rating -> its line's colour
SOFT = 45  # colour distance from the ink that doubles a pixel's cost
SNAP = 9  # px: how far a point read on a crop is moved onto its line
CORRIDOR = 13  # px, round the straight way between two points


def distance(R, ink):
    """Each pixel's distance from the ink: 0 to about 200, lowest along the middle of a line."""
    return cv2.GaussianBlur(np.abs(R.A.astype(np.int16) - ink).max(axis=2).astype(np.float32), (5, 5), 1.2)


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
            run.append(snap(d, p, SNAP))
    flush()
    return out


def enlarged(p):  # a pixel's middle in the image
    return p and ([enlarged(q) for q in p] if isinstance(p, list) else tuple(round((v + 0.5) * Z - 0.5) for v in p))


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        page = pymupdf.open(os.path.join(W, 'PicoWinterTrailMap2627.pdf'))[0]
        p = page.get_pixmap(matrix=pymupdf.Matrix(resort.IMAGE[0] / page.rect.width, resort.IMAGE[1] / page.rect.height), alpha=False)
        assert (p.width, p.height) == resort.IMAGE, (p.width, p.height)
        im = Image.frombytes('RGB', resort.IMAGE, p.samples)
        im.save(out)
        im.save(os.path.join(W, 'map.jpg'), quality=85, optimize=True, progressive=True)
    return out


if __name__ == '__main__':
    png = image()
    R, slopes = Router(png, 'vail'), Slopes(png)
    R.snap = lambda cls, q, r=0: q  # the points are moved onto their lines here
    dist = {c: distance(R, ink) for c, ink in INK.items()}
    h, w = R.A.shape[:2]
    lines, labels, seq = [], [], 0
    for rows in names.READING.values():
        for nm, rating, runs, *where in rows:
            at = where or [p for ln in runs for p in ln if isinstance(p, list) and len(p) > 1]
            for j, lab in enumerate(at):
                pts = [[round(x, 1), round(y, 1)] for x, y in spread(lab, 6)]
                labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                               'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
            seq += 1
            for ln in runs:
                if isinstance(ln, dict):
                    pts = slopes.trace(enlarged(ln['slope']), straight=True)
                else:
                    pts = smoothed(traced(R, dist[CLS[rating]], CLS[rating], enlarged(ln)))
                lines.append({'id': len(lines), 'cls': CLS[rating], 'name': nm, 'lengthPx': round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                              'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in pts]})
    json.dump({'_source': "Pico Mountain: its map's drawn lines and the middles of its gladed woods (prepare.py)", 'polylines': lines},
              open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {seq} names, {len(lines)} lines, {len(labels)} labels')
