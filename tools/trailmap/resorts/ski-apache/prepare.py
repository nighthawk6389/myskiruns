"""Ski Apache: the map image, its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/ski-apache/prepare.py      # regen.sh runs it

The image is the PDF's own picture of the map, taken out of the page whole (1178 x 903, its transparent white filled in): the page lays an
inset of the base over its left. The 2024 edition (a JPEG of 1053 x 745, skimap.org 30554) is the same drawing (editions_diff.py).

The map is one flat picture. A line it draws is routed between the points read on it (names.py) over a cost that rises with a pixel's
distance from the line's ink (INK), and never more than CORRIDOR px from the straight way between two points; what stands in a gap of the line
(its name, its symbol, a lift) is joined straight. As Holiday Valley's.

Writes in $SKI_APACHE_WORK (default work/ski-apache): map.png, pieces.json (one line per line of names.py, with its run's name),
printed.json ({labels, symbols}, in names.py's px).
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

W = os.path.abspath(os.environ.get('SKI_APACHE_WORK', os.path.join(REPO, 'work/ski-apache')))
PICTURE = (189, 188)  # the map's picture in the PDF, and its transparency: xrefs
INK = {'green': (20, 176, 70), 'blue': (7, 146, 212), 'black': (32, 30, 32)}
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}  # a run's rating -> its line's colour
SOFT = 45  # colour distance from the ink that doubles a pixel's cost
SNAP = 4  # px: how far a point read on a crop is moved onto its line
CORRIDOR = 7  # px, round the straight way between two points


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
            run.append(snap(d, (round(p[0]), round(p[1])), SNAP))
    flush()
    return out


def image():
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return out
    doc = pymupdf.open(os.path.join(W, 'skimap-24613.pdf'))
    im, clear = (pymupdf.Pixmap(doc, x) for x in PICTURE)
    assert (im.width, im.height) == (clear.width, clear.height) == resort.IMAGE, (im.width, im.height)
    rgb = np.frombuffer(im.samples, np.uint8).reshape(im.height, im.width, im.n)[:, :, :3].astype(float)
    a = np.frombuffer(clear.samples, np.uint8).reshape(im.height, im.width, 1) / 255
    Image.fromarray((rgb * a + 255 * (1 - a)).round().astype(np.uint8)).save(out)
    return out


if __name__ == '__main__':
    png = image()
    R = Router(png, 'vail')
    R.snap = lambda cls, q, r=0: q  # the points are moved onto their lines here
    dist = {c: distance(R, ink) for c, ink in INK.items()}
    h, w = R.A.shape[:2]
    lines, labels, seq = [], [], 0
    for rows in names.READING.values():
        for nm, rating, runs, *where in rows:
            cls = CLS[rating]
            at = [[p] for p in where[0]] if where else []
            for ln in runs:
                if isinstance(ln, dict):
                    ln = [ln['line']]
                at += [p for p in ln if isinstance(p, list) and len(p) > 1][:1] or [[p for p in ln if isinstance(p, tuple)]]
            for j, lab in enumerate(at):
                pts = [[round(x, 1), round(y, 1)] for x, y in spread(lab, 6)]
                labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                               'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
            seq += 1
            for ln in runs:
                if isinstance(ln, dict):
                    pts = smoothed(ln['line'])
                else:
                    pts = smoothed(traced(R, dist[cls], cls, ln))
                lines.append({'id': len(lines), 'cls': cls, 'name': nm, 'lengthPx': round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                              'points': [[round(100 * (x + 0.5) / w, 3), round(100 * (y + 0.5) / h, 3)] for x, y in pts]})  # a pixel's middle
    json.dump({'_source': "Ski Apache: its map's drawn lines (prepare.py)", 'polylines': lines},
              open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {seq} names, {len(lines)} lines, {len(labels)} labels')
