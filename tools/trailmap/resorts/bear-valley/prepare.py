"""Bear Valley: the two paintings of its trail map, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

The PDF is flattened: one JPEG with both paintings, every line, symbol and name painted in, the lines 3 to 5 px wide. So
a line is routed between points read on it (names.py, in the painting's px) on a copy enlarged ZOOM times, over a cost
that rises with a pixel's distance from the line's ink (INK: the blue has two, darker on yellow and lighter on the
painting's own blue), and never more than CORRIDOR px from the straight way between two points. The printed symbol and
name, which stand in a gap of the line, are joined straight, and so is what an area's name or a sign hides.

Writes, per panel, in $BEAR_VALLEY_WORK/<panel> (default work/bear-valley/<panel>): map.png (the painting), large.png (the
enlarged copy), pieces.json (one line per line of names.py, with its run's name), printed.json ({labels, symbols}, map
px).
"""
import io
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

ROOT = os.path.abspath(os.environ.get('BEAR_VALLEY_WORK', os.path.join(REPO, 'work/bear-valley')))
INK = {'mountain': {'green': [(40, 177, 116), (54, 182, 106)], 'blue': [(56, 119, 212), (71, 128, 196)], 'black': [(23, 17, 18)]},
       'village': {'green': [(40, 175, 62)], 'blue': [(28, 100, 180)], 'black': [(2, 2, 2)]}}
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}  # a run's rating -> its line's colour
ZOOM = 2  # the copy the lines are routed on
SOFT = 45  # colour distance from the ink that doubles a pixel's cost
SNAP = 9  # px of the copy: how far a point read on a crop is moved onto its line
CORRIDOR = 13  # px of the copy, round the straight way between two points


def distance(R, inks):
    """Each pixel's distance from the nearer of the inks: 0 to about 200, lowest along the middle of a line."""
    d = np.min([np.abs(R.A.astype(np.int16) - ink).max(axis=2) for ink in inks], axis=0).astype(np.float32)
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


def panel(painting, name, box):
    W = os.path.join(ROOT, name)
    os.makedirs(W, exist_ok=True)
    png = os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        painting.crop(box).save(png)
    small = Image.open(png).convert('RGB')
    large = os.path.join(W, 'large.png')
    small.resize((small.width * ZOOM, small.height * ZOOM), Image.LANCZOS).save(large)
    R = Router(large, 'vail')
    R.snap = lambda cls, q, r=0: q  # the points are moved onto their lines here
    dist = {c: distance(R, ink) for c, ink in INK[name].items()}

    def enlarged(p):  # a pixel's middle in the copy
        return p and ([enlarged(q) for q in p] if isinstance(p, list) else tuple(round((v + 0.5) * ZOOM - 0.5) for v in p))
    lines, labels = [], []
    for seq, (nm, rating, runs) in enumerate(names.READING[name]):
        beside = names.BESIDE[name].get(nm)
        at = [[beside]] if beside else [p for ln in runs for p in ln if isinstance(p, list) and (len(p) > 2 or ln == [p])]
        for j, lab in enumerate(at):
            pts = [[round(x, 1), round(y, 1)] for x, y in (spread(lab, 12) if len(lab) > 1 else lab)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                           'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
        for ln in runs:
            if names.is_marker(ln):
                continue
            cls = CLS[rating]
            way = smoothed(traced(R, dist[cls], cls, enlarged(ln)))
            pts = [((x + 0.5) / ZOOM - 0.5, (y + 0.5) / ZOOM - 0.5) for x, y in way]
            lines.append({'id': len(lines), 'cls': cls, 'name': nm,
                          'lengthPx': round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                          'points': [[round(100 * x / small.width, 3), round(100 * y / small.height, 3)] for x, y in pts]})
    json.dump({'_source': f"Bear Valley {name}: names.py's lines routed along the drawn ones (prepare.py)",
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {name}: {len(names.READING[name])} names, {len(lines)} lines, {len(labels)} labels')


if __name__ == '__main__':
    pdf = pymupdf.open(os.path.join(ROOT, 'map.pdf'))
    page = Image.open(io.BytesIO(pdf.extract_image(pdf[0].get_images()[0][0])['image'])).convert('RGB')
    assert page.size == (3600, 1440), page.size
    for p, b in resort.CUT.items():
        panel(page, p, b)
