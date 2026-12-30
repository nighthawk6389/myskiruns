"""Powder Mountain: the two map images, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

The PDF's one page carries two flattened images, the upper map (8983 x 4014 px) and the lower one (6535 x 2908 px),
with the lines and names baked in. Each is taken out as it is (nothing lies over them on the page), cropped to its part
with runs on it (SHEETS, resort.py) and written at that sheet's scale; the runs read on it (names.py, in px of the
whole image) are routed along the painted lines. The groomed runs' lines are solid, the off-piste ones' dashed, all
about 5 px wide, in the map's green, blue and black (the terrain park's orange): INK. A mask of the pixels near the ink
keeps the lines, and the cost falls towards a line's middle and rises with the way from it, so a route takes the short
gap to the next dash rather than the way to another line. The names are printed over their line, which shows between
the words: a name's points are moved to the middle of its letters.

Writes, in $POWDER_MOUNTAIN_WORK/<panel> (default work/powder-mountain/<panel>): native.png, map.png, pieces.json (one
line per entry of names.py, with its name), printed.json ({labels, symbols}, map px). VERBOSE=1 lists the points off
any line.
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

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.abspath(os.environ.get('POWDER_MOUNTAIN_WORK', os.path.join(REPO, 'work/powder-mountain')))
PDF = os.path.join(ROOT, 'pm_2026-27.pdf')
INK = {'blue': (3, 85, 160), 'green': (16, 152, 86), 'black': (0, 0, 0), 'orange': (245, 130, 32)}
NEAR = {'black': 36}  # how far each channel may be from the ink's (the areas' names are dark grey), else 48
THICK, PLATE = 8, 900  # a part this wide (px) and large (px of area) is a lift or a sign, not a line or a square
SPECK = 24  # px: smaller blobs are no line, nor a dash of one (about 14 x 5 px)
EDGE, AWAY = 3.0, 1.5  # cost per px at a line's edge, and what each px away from it adds: a gap between two dashes (8 to
# 10 px) is cheaper than the way to a parallel line (14 px or more)
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}
HALF = 2.5  # px: half a line's width
SNAP = 12  # px: how far a point read on a crop is moved onto its line
LETTER = 15  # px: how far a name's letters reach from their middle


def image(panel, size, box, scale):
    W = os.path.join(ROOT, panel)
    os.makedirs(W, exist_ok=True)
    native, png = os.path.join(W, 'native.png'), os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        doc = fitz.open(PDF)
        xref = [i[0] for i in doc[0].get_images() if (i[2], i[3]) == size]
        pix = fitz.Pixmap(doc, xref[0])
        im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples).crop(box)
        im.save(native)
        im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS).save(png)
    return native


def centred(R, cls):
    """The router's cost for an ink: 1 along the middle of its lines, EDGE at their edges, AWAY more per px from them,
    up to OFF. Returns how far inside a line each pixel is."""
    m = (np.abs(R.A.astype(np.int16) - INK[cls]).max(axis=2) <= NEAR.get(cls, 48)).astype(np.uint8)
    thick = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (THICK, THICK)))
    _n, blob, stats, _c = cv2.connectedComponentsWithStats(thick, connectivity=8)
    thick[(stats[blob, cv2.CC_STAT_AREA] < PLATE)] = 0
    m[cv2.dilate(thick, np.ones((5, 5), np.uint8)) > 0] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    _n, blob, stats, _c = cv2.connectedComponentsWithStats(m, connectivity=8)
    m[stats[blob, cv2.CC_STAT_AREA] < SPECK] = 0
    d = np.minimum(cv2.distanceTransform(m, cv2.DIST_L2, 5), HALF)
    c = np.minimum(EDGE + AWAY * cv2.distanceTransform(1 - m, cv2.DIST_L2, 5), OFF)
    c[m > 0] = 1 + (EDGE - 1) * (HALF - d[m > 0]) / HALF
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


def spread(pts, pitch):
    """Points along the polyline through pts, about pitch px apart: a point per letter."""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / pitch))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def lettered(d, pts):
    """A name's points moved across it to the middle of its letters: each to the mean of the ink within 26 px along
    the name and LETTER px across it, smoothed over its neighbours, three times over."""
    p = np.array(spread(pts, 14), float)
    for _ in range(3):
        t = np.gradient(p, axis=0)
        t /= np.hypot(*t.T)[:, None] + 1e-9
        off = np.zeros(len(p))
        for i, ((x, y), (tx, ty)) in enumerate(zip(p, t)):
            x0, y0 = max(0, int(x) - 32), max(0, int(y) - 32)
            win = d[y0:int(y) + 33, x0:int(x) + 33]
            ys, xs = np.nonzero(win > 0)
            along = (xs + x0 - x) * tx + (ys + y0 - y) * ty
            across = (ys + y0 - y) * tx - (xs + x0 - x) * ty
            near = (np.abs(along) <= 26) & (np.abs(across) <= LETTER)
            off[i] = across[near].mean() if near.sum() > 60 else 0
        e = np.pad(off, 2, mode='edge')
        off = np.convolve(e, np.ones(5) / 5, mode='valid')
        p += np.stack([-t[:, 1] * off, t[:, 0] * off], axis=1)
    return [(round(x), round(y)) for x, y in p]


def smoothed(pts):
    """The line without the short spurs (out and back within 5 px) and the steps a route makes between dashes."""
    p = np.array(spread(pts, 3), float)
    i, keep = 0, []
    while i < len(p):
        keep.append(p[i])
        back = [j for j in range(i + 5, min(i + 40, len(p))) if math.dist(p[i], p[j]) < 5]
        i = back[-1] if back else i + 1
    p = np.array(keep)
    if len(p) > 9:
        w = np.exp(-0.5 * (np.arange(-4, 5) / 2) ** 2)
        for ax in (0, 1):  # reflected about its ends, which stay where they are
            q = np.r_[2 * p[0, ax] - p[4:0:-1, ax], p[:, ax], 2 * p[-1, ax] - p[-2:-6:-1, ax]]
            p[:, ax] = np.convolve(q, w / w.sum(), mode='valid')
    return cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), 0.5, False).reshape(-1, 2).tolist()


def traced(R, d, cls, line, labs):
    """names.py's line as points: routed between single points, straight along a list of them (a gap, or a name)."""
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
            out.extend(list(q) for q in (lettered(d, p) if p in labs else [snap(d, q) for q in p]))
            continue
        run.append(snap(d, p))
    flush()
    return out


def panel(name, size, box, scale):
    native = image(name, size, box, scale)
    R = Router(native, 'vail')
    R.snap = lambda cls, q, r=0: q  # the points are moved to their lines' middles here
    H, Wd = R.A.shape[:2]
    inside = {c: centred(R, c) for c in INK}

    def here(p):
        return [here(q) for q in p] if isinstance(p, list) else (p[0] - box[0], p[1] - box[1])
    lines, labels, off = [], [], []
    for seq, row in enumerate(names.READING[name]):
        nm, rating, labs, runs = row[:4]
        cls = row[4] if len(row) > 4 else CLS[rating]
        labs, runs = here(labs), here(runs)
        for ln in runs:
            pts = smoothed(traced(R, inside[cls], cls, ln, labs))
            bad = [(p[0] + box[0], p[1] + box[1]) for p in ln
                   if isinstance(p, tuple) and not inside[cls][snap(inside[cls], p)[::-1]]]
            if bad:
                off.append((nm, bad))
            lines.append({'id': len(lines), 'cls': CLS[rating], 'name': nm,
                          'lengthPx': round(scale * sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                          'points': [[round(100 * x / Wd, 3), round(100 * y / H, 3)] for x, y in pts]})
        for j, lab in enumerate(labs):
            pts = [[round(scale * x, 1), round(scale * y, 1)] for x, y in (spread(lab, 24) if len(lab) > 1 else lab)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                           'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
    W = os.path.join(ROOT, name)
    json.dump({'_source': f'Powder Mountain {name} map: names.py lines routed along the painted ones (prepare.py)',
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {name}: {len(names.READING[name])} names, {len(lines)} lines, {len(labels)} labels')
    if os.environ.get('VERBOSE'):
        for nm, bad in off:
            print('    off any line:', nm, bad)


if __name__ == '__main__':
    for p, (size, box, scale) in resort.SHEETS.items():
        panel(p, size, box, scale)
