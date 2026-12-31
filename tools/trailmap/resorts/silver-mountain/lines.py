"""Silver Mountain Resort's drawn lines, letters and symbols, found by their ink on its trail map, one small image
(tools/trailmap/ink_lines.py). The sky, the key and the notices are left out.

    python3 tools/trailmap/resorts/silver-mountain/lines.py work/silver-mountain/map.png --json work/silver-mountain/lines.json

Coordinates are in units of UNIT px of the 1920 px image, about a PDF's points, which join_names.py and line_tiles.py expect. Every
name is black, whatever its run's colour.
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

UNIT = 2  # px of the image
ZOOM = 2  # the lines are 2 to 3 px wide, ink_lines.py's 3 to 6: found on a copy this much larger
BLANK = [(0, 0, 1920, 230), (1400, 906, 1890, 1172), (46, 880, 342, 1132), (1276, 780, 1382, 822)]  # px: the sky, the key, a notice, a sign


def far(A):
    """{colour: how far each pixel is from the ink, 0 the ink itself}. A line 2 px wide never prints its ink's full colour, so it is told by
    what sets the ink apart: more green than red (blue lines; the trees, blue too, have little more), and than blue as well (green ones),
    dark and without a colour (black)."""
    r, g, b = (A[..., i].astype(np.float32) for i in range(3))
    top, low = A.max(axis=2).astype(np.float32), A.min(axis=2).astype(np.float32)
    pale = np.maximum(r - 85, 0)  # the sky's blue
    return {'green': 3 * (70 - np.minimum(g - r, 2 * (g - b))) + pale,
            'blue': 3 * (70 - (g - r)) + 4 * np.maximum(g - b + 5, 0) + pale,
            'black': top - 48 + 1.5 * np.maximum(top - low - 32, 0)}


def tree(p):
    """A tree of the painting taken for a black line: short and nearly upright."""
    (x0, y0), (x1, y1) = p[0], p[-1]
    return sum(math.dist(a, b) for a, b in zip(p, p[1:])) < 16 and abs(x1 - x0) < 0.7 * abs(y1 - y0)


def name_middles(A, white, box, share):
    """Points down the middle of every printed name, a letter apart. The letters touch each other at this size, so a name is taken whole:
    black on the white behind it (that share of a box around it as pale as white), cut across its length, the middle of each slice (one
    lower than the name is a line's end or a gap)."""
    top, low = A.max(axis=2).astype(int), A.min(axis=2).astype(int)
    near = cv2.boxFilter(((low > white) & (top - low < 22)).astype(np.float32), -1, (box, box))
    text = ((top < 120) & (near > share)).astype(np.uint8)
    n, lab = cv2.connectedComponents(cv2.dilate(text, np.ones((9, 9), np.uint8)), connectivity=8)
    ys, xs = np.nonzero(text)
    out = []
    for i in range(1, n):
        p = np.c_[xs, ys][lab[ys, xs] == i].astype(float)
        if len(p) < 200:
            continue
        c = p.mean(axis=0)
        way = np.linalg.eigh(np.cov((p - c).T))[1][:, 1]
        side = np.array([-way[1], way[0]])
        u, v = (p - c) @ way, (p - c) @ side
        cuts = np.floor(u / 12).astype(int)
        slices = [(k, v[cuts == k]) for k in np.unique(cuts)]
        tall = np.median([np.ptp(s) for _k, s in slices])
        out += [tuple(np.round((c + way * (k + 0.5) * 12 + side * (s.max() + s.min()) / 2 + 0.5) / (UNIT * ZOOM), 1).tolist())
                for k, s in slices if 0.8 * tall < np.ptp(s) < 1.25 * tall]
    return out


def marks(png):
    A = cv2.resize(np.asarray(Image.open(png).convert('RGB')), None, fx=ZOOM, fy=ZOOM, interpolation=cv2.INTER_CUBIC)
    found = [ink_lines.marks(np.repeat(np.clip(d, 0, 255).astype(np.uint8)[..., None], 3, axis=2), {c: ((0, 0, 0),)}, UNIT * ZOOM,
                             [tuple(v * ZOOM for v in box) for box in BLANK]) for c, d in far(A).items()]
    lines, symbols = ({c: v for f in found for c, v in f[i].items()} for i in (0, 2))
    return {c: [p for p in v if not tree(p)] for c, v in lines.items()}, {'black': name_middles(A, 235, 29, 0.22) + name_middles(A, 215, 21, 0.2)}, symbols


if __name__ == '__main__':
    L, T, Y = marks(sys.argv[1])
    print({k: (len(L[k]), len(Y[k])) for k in L}, len(T['black']))
    json.dump([[k, p] for k in L for p in L[k]], open(sys.argv[sys.argv.index('--json') + 1], 'w'))
