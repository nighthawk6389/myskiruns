"""Belleayre's drawn lines and letters, found by their inks on its trail map, one flat picture 4,757 px wide (painting.py).

Each rating has two inks a shade apart: one for its lines, one for its names and symbols (INK). Told apart at full size, they leave the lines
alone, without the names that run on from them: those are then found on a copy half the size, where they are 4 to 5 px wide
(tools/trailmap/ink_lines.py).

    python3 tools/trailmap/resorts/belleayre/lines.py work/belleayre   # lines.json, letters.json, for tools/trailmap/line_tiles.py

Coordinates are in units of UNIT px of the picture, which join_names.py and line_tiles.py expect to be about a PDF's points.
"""
import json
import os
import sys

import cv2
import numpy as np

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')]
import ink_lines  # noqa: E402
import painting  # noqa: E402

UNIT = 4  # px of the picture
INK = {'blue': ((16, 148, 212), (30, 144, 207)), 'green': ((56, 180, 78), (2, 174, 80)), 'black': ((56, 56, 56), (0, 0, 0))}  # lines, names
BLANK = [(0, 1650, 1070, 2880), (0, 2230, 4757, 3165)]  # px of the picture: the legend, and below the mountain's foot
SCALE = 4757 / 2283  # of the picture to this season's, in whose px painting.CHANGED is
ink_lines.SHORT = 9  # px of the half-size copy


def split(A, line, name, patched):
    """(the pixels of a rating's lines, those of its names and symbols)."""
    far = [np.abs(A - np.int16(c)).max(2) for c in (line, name)]
    on = (np.minimum(*far) < 40).astype(np.uint8)
    d = [cv2.blur(np.abs(A - np.int16(c)).sum(2).astype(np.float32) * on, (9, 9)) for c in (line, name)]
    drawn = on * (d[0] <= d[1])
    # where this season's picture was laid on, the two are less sure: a mark is whichever most of it is
    n, lab = cv2.connectedComponents(on * patched, connectivity=8)
    most = np.bincount(lab.ravel(), weights=drawn.ravel(), minlength=n) > 0.5 * np.bincount(lab.ravel(), minlength=n)
    drawn = np.where(lab > 0, most[lab], drawn).astype(np.uint8)
    return drawn, on - drawn


def whole(m, least):
    """A mask without its specks."""
    n, lab, st, _c = cv2.connectedComponentsWithStats(m, connectivity=8)
    return (st[:, cv2.CC_STAT_AREA] >= least)[lab] & (m > 0)


def smooth(p, step=1.0, reach=3):
    """A line without the steps of the small copy's pixels: points a unit apart, each the mean of its neighbours."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(p, float), axis=0).T))]
    t = np.linspace(0, s[-1], max(2, round(s[-1] / step) + 1))
    q = np.c_[np.interp(t, s, [a[0] for a in p]), np.interp(t, s, [a[1] for a in p])]
    out = [q[max(0, i - k):i + k + 1].mean(0) for i, k in ((i, min(i, len(q) - 1 - i, reach)) for i in range(len(q)))]
    return [tuple(np.round(a, 2).tolist()) for a in out]


def read(folder):
    """([(colour, [(x, y), ...])], {colour: [a letter's middle, ...]}), in units."""
    A = cv2.imread(os.path.join(folder, 'whole.png'))[..., ::-1].astype(np.int16)
    for x0, y0, x1, y1 in BLANK:
        A[y0:y1, x0:x1] = 255
    patched = np.zeros(A.shape[:2], np.uint8)
    for b in painting.CHANGED:
        x0, y0, x1, y1 = (round(v * SCALE) for v in b)
        patched[y0:y1, x0:x1] = 1
    L, letters = [], {}
    for colour, (line, name) in INK.items():
        drawn, named = split(A, line, name, patched)
        drawn = whole(cv2.morphologyEx(drawn, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), 90)
        clean = np.full(A.shape, 255, np.uint8)
        clean[drawn] = line
        half = cv2.resize(clean, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        found, _letters, _symbols = ink_lines.marks(half, {colour: (line,)}, UNIT / 2)
        L += [(colour, smooth(p)) for p in found[colour]]
        n, _lab, st, mid = cv2.connectedComponentsWithStats(whole(named, 60).astype(np.uint8), connectivity=8)
        letters[colour] = [tuple((mid[i] / UNIT).round(1).tolist()) for i in range(1, n) if 20 < st[i, 2:4].max() < 62]
    return L, letters


if __name__ == '__main__':
    L, T = read(sys.argv[1])
    print(len(L), {c: (sum(k == c for k, _p in L), len(T[c])) for c in INK})
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    json.dump(T, open(os.path.join(sys.argv[1], 'letters.json'), 'w'))
