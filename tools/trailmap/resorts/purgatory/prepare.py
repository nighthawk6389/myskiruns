"""Purgatory: the images of its two 2026-27 maps, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Images: each PDF's page, cut to resort.PAGE's box and drawn at its scale; from the main map the legend's tab is left
  out (the painting goes on under it).
- Lines: lines.py's, picked and joined as names.py says. A line is drawn on through its printed name: along a curve that
  leaves the one part and meets the other in their own directions, moved onto the middles of the name's letters.

Writes, per panel, in $PURGATORY_WORK/<panel> (default work/purgatory/<panel>): map.png, pieces.json (one line per line of
names.py, with its run's name), printed.json (a label where each name is printed, in the page's points).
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
import lines as drawn  # noqa: E402
import names  # noqa: E402
import resort  # noqa: E402

ROOT = os.path.abspath(os.environ.get('PURGATORY_WORK', os.path.join(REPO, 'work/purgatory')))
INK = {'expert': 'black'}  # the ratings drawn in another's colour
REACH = {'main': 5, 'couloir': 14}  # pt: how far a name's letters stand from the curve through it
STEP = {'main': 1, 'couloir': 4}  # pt between a line's points before they are thinned


def along(p):
    p = np.array(p, float)
    return p, np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]


def away(q, line):
    """The point's distance from the line, and how far along it the nearest place is."""
    best, s = (9e9, 0), 0
    for a, b in zip(line, line[1:]):
        n = math.dist(a, b) or 1e-9
        t = max(0, min(1, ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / n / n))
        best = min(best, (math.dist(q, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))), s + t * n))
        s += n
    return best


def cut(p, v0, v1):
    """The stretch of the line from v0 to v1 along it."""
    p, s = along(p)
    ends = [np.array([np.interp(v, s, p[:, i]) for i in (0, 1)]) for v in (v0, v1)]
    return [tuple(q) for q in np.vstack([ends[0], p[(s > v0 + 0.01) & (s < v1 - 0.01)], ends[1]]).tolist()]


def part(L, colour, item):
    """The drawn line names.py means by a point, or by a point and the place where that line is cut."""
    at, knife = item if isinstance(item[0], tuple) else (item, None)
    shaded = [p for k, p in L if k == 'shaded']
    own = [p for k, p in L if k == colour]
    far, _s, p = min(((*away(at, p), p) for p in own), key=lambda v: v[0])
    if knife and far > 0.6:
        far, _s, p = min(((*away(at, p), p) for p in shaded), key=lambda v: v[0])
    assert far < 0.6, f'no {colour} line at {at}'
    assert knife or sum(away(at, q)[0] < 1.5 for q in own) == 1, f'more than one {colour} line at {at}'
    if knife:
        here, there, end = away(at, p)[1], away(knife, p)[1], along(p)[1][-1]
        p = cut(p, 0, there) if here < there else cut(p, there, end)
    return p


def through(a, b, letters, reach):
    """The way from line a's end to line b's start, along the letters that stand between them."""
    (p, s), (q, t) = along(a), along(b)
    back = lambda r, u, v: np.array([np.interp(v, u, r[:, i]) for i in (0, 1)])  # noqa: E731
    far = np.hypot(*(q[0] - p[-1]))
    d0 = p[-1] - back(p, s, s[-1] - min(6, s[-1] / 2))
    d1 = back(q, t, min(6, t[-1] / 2)) - q[0]
    d0, d1 = (d / (np.hypot(*d) or 1) * far for d in (d0, d1))
    u = np.linspace(0, 1, max(3, round(far / 1.5)))[:, None]
    w = (2 * u ** 3 - 3 * u ** 2 + 1) * p[-1] + (u ** 3 - 2 * u ** 2 + u) * d0 + (3 * u ** 2 - 2 * u ** 3) * q[0] + (u ** 3 - u ** 2) * d1
    for _ in range(3):  # letter by letter nearer: the offsets' smooth part, none at the two ends
        line, length = [tuple(v) for v in w.tolist()], along(w)[1]
        tangent = np.gradient(w, axis=0)
        normal = np.c_[-tangent[:, 1], tangent[:, 0]] / np.maximum(np.hypot(*tangent.T), 1e-9)[:, None]
        at = []
        for c in letters:
            (off, v), i = away(c, line), 0
            if off < reach and 0.03 < v / length[-1] < 0.97:
                i = int(np.argmin(np.abs(length - v)))
                at.append((v / length[-1], float(np.dot(np.array(c) - w[i], normal[i]))))
        if len(at) < 3:
            break
        x, y = np.array(at).T
        n = min(4, len(at) - 1)
        base = lambda z: np.stack([z * (1 - z) * z ** k for k in range(n)], axis=1)  # noqa: E731
        c = np.linalg.lstsq(np.vstack([base(x), 0.02 * np.eye(n)]), np.r_[y, np.zeros(n)], rcond=None)[0]
        w = w + (base(length / length[-1]) @ c)[:, None] * normal
    return [tuple(v) for v in w[1:-1].tolist()]


def rounded(p, step):
    """Points a step apart, without the corners between points read on a name."""
    p, s = along(p)
    t = np.linspace(0, s[-1], max(5, round(s[-1] / step)))
    p = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
    if len(p) > 7:
        w = np.array([1, 4, 6, 4, 1]) / 16
        for ax in (0, 1):
            v = np.r_[2 * p[0, ax] - p[2:0:-1, ax], p[:, ax], 2 * p[-1, ax] - p[-2:-4:-1, ax]]
            p[:, ax] = np.convolve(v, w, mode='valid')
    return p.tolist()


def joined(L, glyphs, colour, line, panel):
    """names.py's line as points, and the middles of the names it runs through."""
    got = [(isinstance(it, list), it if isinstance(it, list) else part(L, colour, it)) for it in line]
    for i, (read, p) in enumerate(got):  # each drawn part from the end nearer the one before
        if read:
            continue
        if i:
            prev = got[i - 1][1][-1]
            turn = math.dist(prev, p[-1]) < math.dist(prev, p[0])
        else:
            nxt = got[1][1] if len(got) > 1 else None
            ends = [nxt[0]] if nxt and got[1][0] else [nxt[0], nxt[-1]] if nxt else None
            turn = ends and min(math.dist(p[0], e) for e in ends) < min(math.dist(p[-1], e) for e in ends)
        if turn:
            got[i] = (read, p[::-1])
    out, names_at = [], []
    for i, (read, p) in enumerate(got):
        if i and not read and not got[i - 1][0] and math.dist(out[-1], p[0]) > 3:
            gap = through(got[i - 1][1], p, [c for k, c in glyphs if k == colour], REACH[panel])
            names_at.append(gap[len(gap) // 2])
            out += gap
        if read:
            names_at.append(p[len(p) // 2])
        out += [tuple(q) for q in p]
    keep = [out[0]] + [b for a, b in zip(out, out[1:]) if a != b]
    return rounded(keep, STEP[panel]), names_at


def image(panel, source, box, scale, png):
    doc = pymupdf.open(os.path.join(ROOT, source))
    page = doc[0]
    px = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=pymupdf.Rect(*box), alpha=False)
    im = Image.frombytes('RGB', (px.width, px.height), px.samples)
    for tab in resort.OVER.get(panel, ()):  # the painting under a box of the page
        xref = max(page.get_images(full=True), key=lambda v: v[2])[0]
        x0, y0, x1, y1 = page.get_image_rects(xref)[0]
        pm = pymupdf.Pixmap(doc, xref)
        under = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
        k = pm.width / (x1 - x0)
        spot = [round((v - o) * scale) for v, o in zip(tab, (box[0], box[1]) * 2)]
        src = [(v / scale + o - q) * k for v, o, q in zip(spot, (box[0], box[1]) * 2, (x0, y0) * 2)]
        im.paste(under.resize((spot[2] - spot[0], spot[3] - spot[1]), Image.LANCZOS, src), spot[:2])
    im.save(png)


def panel_data(panel, source, box, scale):
    W = os.path.join(ROOT, panel)
    os.makedirs(W, exist_ok=True)
    png, pdf = os.path.join(W, 'map.png'), os.path.join(ROOT, source)
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(panel, source, box, scale, png)
    L, glyphs = drawn.lines(pdf, panel), drawn.glyphs(pdf, panel)
    x0, y0, x1, y1 = box
    pieces, labels = [], []
    runs = [(nm, *v) for area in names.READING[panel].values() for nm, v in area.items()]
    for seq, (nm, rating, parts) in enumerate(runs):
        at = []
        for line in parts:
            if names.is_marker(line):
                at.append(line[0][0])
                continue
            p, spots = joined(L, glyphs, INK.get(rating, rating), line, panel)
            at += spots or [p[len(p) // 2]]
            q = cv2.approxPolyDP(np.array(p, np.float32).reshape(-1, 1, 2), 0.1, False).reshape(-1, 2).tolist()
            pieces.append({'id': len(pieces), 'cls': INK.get(rating, rating), 'name': nm,
                           'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:])) * scale),
                           'points': [[round(100 * (x - x0) / (x1 - x0), 3), round(100 * (y - y0) / (y1 - y0), 3)] for x, y in q]})
        for j, (x, y) in enumerate(at):
            c = [round(x, 1), round(y, 1)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': [c], 'c': c})
    json.dump({'_source': f"Purgatory {panel}: the PDF's drawn lines, joined through their printed names (prepare.py)",
               'polylines': pieces}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {panel}: {len(runs)} names, {len(pieces)} lines, {len(labels)} labels')


if __name__ == '__main__':
    for p, v in resort.PAGE.items():
        panel_data(p, *v)
