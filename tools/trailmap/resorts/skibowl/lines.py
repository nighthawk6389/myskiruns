"""Mt. Hood Skibowl's drawn lines, letters and symbols, found by their inks on its trail map, one flat picture (tools/trailmap/ink_lines.py).
The key, the notices and the signs are left out.

    python3 tools/trailmap/resorts/skibowl/lines.py work/skibowl/full.png --json work/skibowl/lines.json

The lines are 20 px wide, where ink_lines.py expects 3 to 6: they are looked for on a copy a third of the size. First, at full size, the
symbols are taken out, and the dashed lines: their black bars, strung together by dashes(). What is left and thinner than a line, a letter
or the shadow of a tree, is dropped. Coordinates are in units of UNIT px of the 6691 px picture, about a PDF's points, which join_names.py
and line_tiles.py expect.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
UNIT = 6  # px of the picture
THIN = 1 / 3
ink_lines.SHORT = 12  # px of the small copy: the stub of a line between a symbol and a name is down to 9 units long, a letter less than 6
INK = {'green': ((20, 165, 74),), 'blue': ((7, 118, 188),), 'black': ((34, 31, 31), (4, 7, 7)), 'orange': ((239, 119, 36),)}
BLANK = [(400, 120, 1390, 1420), (4683, 0, 6691, 265), (5166, 2599, 6691, 4138), (2225, 908, 3145, 1100), (5676, 2341, 6585, 2543),
         (100, 2482, 280, 3152), (2764, 3785, 3916, 3916), (3860, 1870, 4080, 1955)]  # px: the code, the notices, the key, the signs, the hut


def ink(A, colour):
    return (np.min([np.abs(A.astype(np.int16) - c).max(2) for c in INK[colour]], axis=0) < 60).astype(np.uint8)


def smooth(p, step=1.0, reach=3):
    """A line without the steps of the small copy's pixels: points a unit apart, each the mean of its neighbours."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(p, float), axis=0).T))]
    t = np.linspace(0, s[-1], max(2, round(s[-1] / step) + 1))
    q = np.c_[np.interp(t, s, [a[0] for a in p]), np.interp(t, s, [a[1] for a in p])]
    out = [q[max(0, i - k):i + k + 1].mean(0) for i, k in ((i, min(i, len(q) - 1 - i, reach)) for i in range(len(q)))]
    return [tuple(np.round(a, 2).tolist()) for a in out]


def dashes(A):
    """The dashed lines, as lists of points in px, their bars rubbed out of A. A bar is 15 to 17 px square, 7 from the next."""
    n, lab, st, cen = cv2.connectedComponentsWithStats(ink(A, 'black'), connectivity=4)
    bars = {}
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if 160 < area < 320 and max(w, h) < 34:
            ys, xs = np.nonzero(lab[y:y + h, x:x + w] == i)
            (_c, (a, b), _t) = cv2.minAreaRect(np.c_[xs, ys].astype(np.float32))
            if area > 0.7 * (a + 1) * (b + 1) and 12 < min(a, b) and max(a, b) < 18:
                bars[i] = cen[i] + 0.5
    near = {i: sorted((math.dist(p, q), j) for j, q in bars.items() if j != i and math.dist(p, q) < 36)[:2] for i, p in bars.items()}
    links = {i: [j for _d, j in near[i] if i in [k for _e, k in near[j]]] for i in bars}
    out, seen = [], set()
    for i in sorted(bars, key=lambda i: len(links[i])):
        if i in seen or not links[i]:
            continue
        chain = [i]
        while chain[-1] is not None:
            seen.add(chain[-1])
            chain.append(next((j for j in links[chain[-1]] if j not in seen), None))
        p = [bars[j] for j in chain[:-1]]
        if len(p) < 2:
            continue
        ends = [a + (a - b) / math.dist(a, b) * 8 for a, b in ((p[0], p[1]), (p[-1], p[-2]))]
        out.append([ends[0], *p, ends[1]])
        A[np.isin(lab, chain[:-1])] = 255
    return out


def letters(A):
    """The middles of the names' letters: black marks of a letter's size with the white of a name's band around them, as a tree has not."""
    m, white = ink(A, 'black'), A.min(2) > 200
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    out = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if 70 < area < 1200 and 14 < max(w, h) < 80:
            box = np.s_[max(0, y - 2):y + h + 2, max(0, x - 2):x + w + 2]
            near = cv2.dilate((lab[box] == i).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & (lab[box] != i)
            if white[box][near].mean() > 0.55:
                out.append(tuple(np.round((cen[i] + 0.5) / UNIT, 1).tolist()))
    return out


def marks(png):
    """{colour: [line, ...]}, [a letter's middle, ...], {colour: [a symbol's middle, ...]}"""
    A = np.asarray(Image.open(png).convert('RGB')).copy()
    for x0, y0, x1, y1 in BLANK:
        A[y0:y1, x0:x1] = 255
    dashed = [[tuple(np.round(a / UNIT, 2).tolist()) for a in p] for p in dashes(A)]
    symbols = {}
    for colour in INK:
        n, lab, st, cen = cv2.connectedComponentsWithStats(ink(A, colour), connectivity=8)
        # a mark of its own, as big as a symbol and half its box or more: a diamond, a square, a circle
        own = [i for i in range(1, n) if 38 < min(st[i, 2:4]) and max(st[i, 2:4]) < 72 and st[i, 4] > 0.45 * st[i, 2] * st[i, 3]]
        symbols[colour] = [tuple(np.round((cen[i] + 0.5) / UNIT, 1).tolist()) for i in own]
        A[np.isin(lab, own)] = 255
    small = cv2.resize(A, None, fx=THIN, fy=THIN, interpolation=cv2.INTER_AREA)
    lines, _t, _s = ink_lines.marks(small, INK, UNIT * THIN)
    for colour in lines:
        deep = cv2.dilate(cv2.distanceTransform(ink(A, colour), cv2.DIST_L2, 5), np.ones((13, 13), np.uint8))  # half the ink's width, near by
        wide = [p for p in lines[colour] if np.median([deep[min(round(y * UNIT), len(deep) - 1), round(x * UNIT)] for x, y in smooth(p)]) > 7]
        lines[colour] = [smooth(p) for p in wide]
    lines['black'] += dashed
    return lines, letters(A), symbols


if __name__ == '__main__':
    L, T, Y = marks(sys.argv[1])
    print({k: (len(L[k]), len(Y[k])) for k in L}, len(T), 'letters')
    out = sys.argv[sys.argv.index('--json') + 1]
    json.dump([[k, p] for k in L for p in L[k]], open(out, 'w'))
    json.dump({'letters': T, 'symbols': Y}, open(out.replace('.json', '-marks.json'), 'w'))
