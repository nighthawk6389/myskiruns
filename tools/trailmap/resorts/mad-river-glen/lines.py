"""Mad River Glen's drawn lines and letters, found by their inks on its trail map, one flat picture 14,758 px wide
(tools/trailmap/ink_lines.py). Its lines and names are each in one of three flat inks, by rating.

    python3 tools/trailmap/resorts/mad-river-glen/lines.py work/mad-river-glen   # lines.json, for tools/trailmap/line_tiles.py

The lines are 14 px wide, where ink_lines.py expects 3 to 6: they are looked for on a copy a third of the size. First, at full size, the
inks are taken off the painting, and the dashed lines ("easiest way down"): their bars, strung together by dashes(). Coordinates are in
units of UNIT px of the picture, which join_names.py and line_tiles.py expect to be about a PDF's points.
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
UNIT = 9  # px of the picture
THIN = 1 / 3
ink_lines.SHORT = 28  # px of the small copy: a letter's straight stroke is some 27; lines shorter than that are names.py's points
INK = {'green': (35, 172, 86), 'blue': (29, 138, 205), 'black': (35, 31, 32)}
# what some lines fade to towards an end, where the map's maker let the snow through; and Donkey's ink
FAINT = {'green': ((84, 180, 102),), 'blue': ((70, 150, 210),), 'black': ((62, 60, 59), (88, 86, 86), (3, 4, 4))}
PALEST = {'green': (106, 186, 122), 'blue': (98, 158, 212)}  # taken only where it runs on from a line: the painting's shadows have it too
TOP, FOOT = 1422, 12420  # px: the mountain, without the title over it and the notices below
# px: the emblem, the key, the notices
BLANK = [(11700, 1420, 14758, 4400), (0, 11350, 2400, 12420), (12100, 9250, 14758, 12420), (0, 12290, 14758, 12420)]


def off(A, rgb):
    """How far each pixel is from an ink, by its worst channel."""
    return cv2.absdiff(A, np.full_like(A, rgb)).max(2)


def inked(A, colour):
    """The pixels of an ink, without what is thinner than a line: the painting's own strokes of that colour."""
    m = (off(A, INK[colour]) < 34).astype(np.uint8)
    for shade in FAINT[colour]:
        m |= off(A, shade) < 24
    sure = m
    if colour in PALEST:
        m = m | (off(A, PALEST[colour]) < 24)
    core = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    m = cv2.dilate(core, np.ones((3, 3), np.uint8)) & m
    n, lab, st, _c = cv2.connectedComponentsWithStats(m, connectivity=8)
    part = np.bincount(lab[sure > 0], minlength=n) / np.maximum(st[:, cv2.CC_STAT_AREA], 1)
    part[0] = 0
    return (part > 0.3).astype(np.uint8)[lab]


def dashes(m):
    """The dashed lines, as lists of points in px, their bars rubbed out of m. A bar is 14 px wide and some 25 long, as far from the next."""
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
    bars = {}
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if 120 < area < 560 and max(w, h) < 46:
            ys, xs = np.nonzero(lab[y:y + h, x:x + w] == i)
            (_c, (a, b), _t) = cv2.minAreaRect(np.c_[xs, ys].astype(np.float32))
            if area > 0.68 * (a + 1) * (b + 1) and 9 < min(a, b) < 17 and max(a, b) < 42:
                bars[i] = cen[i] + 0.5
    near = {i: sorted((math.dist(p, q), j) for j, q in bars.items() if j != i and math.dist(p, q) < 72)[:2] for i, p in bars.items()}
    links = {i: [j for _d, j in near[i] if i in [k for _e, k in near[j]]] for i in bars}
    out, seen, gone = [], set(), np.zeros(n, bool)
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
        ends = [a + (a - b) / math.dist(a, b) * 12 for a, b in ((p[0], p[1]), (p[-1], p[-2]))]
        out.append([ends[0], *p, ends[1]])
        gone[chain[:-1]] = True
    m[gone[lab]] = 0
    return out


def smooth(p, step=1.0, reach=3):
    """A line without the steps of the small copy's pixels: points a unit apart, each the mean of its neighbours."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(p, float), axis=0).T))]
    t = np.linspace(0, s[-1], max(2, round(s[-1] / step) + 1))
    q = np.c_[np.interp(t, s, [a[0] for a in p]), np.interp(t, s, [a[1] for a in p])]
    out = [q[max(0, i - k):i + k + 1].mean(0) for i, k in ((i, min(i, len(q) - 1 - i, reach)) for i in range(len(q)))]
    return [tuple(np.round(a, 2).tolist()) for a in out]


def read(folder):
    """([(colour, [(x, y), ...])], {colour: [a letter's middle, ...]}), in units."""
    A = np.asarray(Image.open(os.path.join(folder, 'map.jpg')).convert('RGB'))[TOP:FOOT].copy()
    for x0, y0, x1, y1 in BLANK:
        A[max(0, y0 - TOP):y1 - TOP, x0:x1] = 255
    L, letters = [], {}
    for colour, rgb in INK.items():
        m = inked(A, colour)
        dashed = dashes(m)
        small = np.full((*m.shape, 3), 255, np.uint8)
        small[m > 0] = rgb
        small = cv2.resize(small, None, fx=THIN, fy=THIN, interpolation=cv2.INTER_AREA)
        lines, text, _s = ink_lines.marks(small, {colour: (rgb,)}, UNIT * THIN)
        down = TOP / UNIT
        L += [(colour, [(x, round(y + down, 2)) for x, y in smooth(p)]) for p in lines[colour]]
        L += [(colour, [(round(x / UNIT, 2), round(y / UNIT + down, 2)) for x, y in p]) for p in dashed]
        letters[colour] = [(x, round(y + down, 1)) for x, y in text[colour]]
    return L, letters


if __name__ == '__main__':
    L, T = read(sys.argv[1])
    print(len(L), {c: (sum(k == c for k, _p in L), len(T[c])) for c in INK})
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    json.dump(T, open(os.path.join(sys.argv[1], 'letters.json'), 'w'))
