"""Cranmore's painted lines and letters, found by their ink (tools/trailmap/ink_lines.py) on a doubled copy of the map's image: its lines
are 3 px wide, flat in one of three inks. Points are in units of UNIT px of that copy, 1.5 px of the image.

Its 2023-24 PDF (https://skimap.org/skimaps/view/25334) has the same lines as strokes, but this season's were drawn again, up to 4 px
from them and not all alike (no one affine lays more than two thirds of them on the ink): only where a line passes under one of the
yellow suns does names.py take its end from there.

    python3 tools/trailmap/resorts/cranmore/lines.py map.png lines.json     # for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402
import join_names  # noqa: E402

UNIT = 3
INKS = {'blue': ((0, 110, 175),), 'green': ((0, 140, 73),), 'black': ((0, 0, 0),)}
BLANK = [(0, 1030, 1368, 1296)]  # px of the image: the village and the adventure park, where nothing is a run's
END = 3  # units at a line's end where its skeleton leans into a corner of the stroke
REACH = 14  # units a line is followed on, straight, where trees' shadows or a sign's ink broke it off

# drawn lines too short, or too close to a sign, for the finder: roughly where (centred() puts them on the ink)
SHORT_LINES = [
    ('blue', [(344.9, 225.9), (339.6, 233.5)]), ('blue', [(576.9, 199.4), (586.8, 206.2)]), ('blue', [(598.9, 213.8), (606, 218.2)]),
    ('blue', [(835.4, 392.1), (846.7, 399.2)]), ('blue', [(842.9, 351.7), (849.5, 359.2), (853.3, 365.5)]),
    ('blue', [(707.4, 371.9), (705.6, 376)]), ('blue', [(711.9, 550.7), (711.9, 558.3)]),
    ('green', [(824.8, 484.8), (830.9, 487)]), ('green', [(619.4, 464.3), (623.9, 466.9)]),
    ('black', [(328.2, 261.2), (337, 257.2)]), ('black', [(478.9, 265.3), (480.6, 268.4)]),
]
PARKS = [[(423, 434.8), (365.5, 566.6)], [(686, 415), (737.4, 447.7)], [(491.2, 570.2), (458.6, 647.4)], [(549.5, 657.6), (504, 677)]]
ORANGE = ((245, 125, 32), (248, 152, 44))


def mask(A, shades):
    return np.min([np.abs(A.astype(int) - c).max(2) for c in shades], axis=0) < 45


def centred(p, on, reach=2.2, step=1.5):
    """A line given roughly, moved onto the middle of its ink."""
    length = join_names.along(p)[1][-1]
    out = []
    for v in np.linspace(0, length, max(2, round(length / step)) + 1):
        a, b = (join_names.cut(p, *w)[i] for w, i in (((max(0, v - 1), min(length, v + 1)), 0), ((max(0, v - 1), min(length, v + 1)), -1)))
        q, n = join_names.cut(p, 0, max(v, 1e-6))[-1], (-(b[1] - a[1]), b[0] - a[0])
        k = math.hypot(*n)
        s = [t for t in np.arange(-reach, reach + 0.1, 0.2)
             if on[round((q[1] + n[1] / k * t) * UNIT), round((q[0] + n[0] / k * t) * UNIT)]]
        t = float(np.mean(s)) if s else 0
        out.append((round(q[0] + n[0] / k * t, 2), round(q[1] + n[1] / k * t, 2)))
    return out


def straightened(p, on, others):
    """The line with its two ends straight, and followed on straight as far as the ink goes, or to another line."""
    for _ in range(2):
        p = p[::-1]
        length = join_names.along(p)[1][-1]
        if length < 4 * END:
            continue
        p = join_names.cut(p, END, length)
        back = join_names.cut(p, 0, min(7, length - END))
        d = np.subtract(back[0], back[-1]) / math.dist(back[0], back[-1])
        far = 0
        for t in np.arange(0.5, REACH, 0.5):
            x, y = np.round(np.add(p[0], d * t) * UNIT).astype(int)
            if not on[y, x] or any(join_names.away(np.add(p[0], d * t), o)[0] < 1 for o in others):
                break
            far = t
        if far:
            p = [tuple(np.round(np.add(p[0], d * (far - 0.3)), 2).tolist())] + p
    return [tuple(round(v, 2) for v in q) for q in p]


def marks(png):
    """[(colour, line)], {colour: [a letter's middle]}."""
    im = Image.open(png).convert('RGB')
    A = np.asarray(im.resize((2 * im.width, 2 * im.height), Image.LANCZOS))
    found, letters, _symbols = ink_lines.marks(A, INKS, UNIT, [[2 * v for v in b] for b in BLANK])
    on = {c: mask(A, s) for c, s in {**INKS, 'orange': ORANGE}.items()}
    L = [(c, centred(p, on[c])) for c, p in SHORT_LINES]
    for c, drawn in found.items():
        for i, p in enumerate(drawn):
            drawn[i] = straightened(p, on[c], drawn[:i] + drawn[i + 1:] + [q for k, q in L if k == c])
    L += [(c, p) for c in found for p in found[c]] + [('orange', centred(p, on['orange'], 3, 6)) for p in PARKS]
    return L, letters


if __name__ == '__main__':
    lines, _letters = marks(sys.argv[1])
    with open(sys.argv[2], 'w') as f:
        json.dump(lines, f)
    print({c: sum(k == c for k, _p in lines) for c in (*INKS, 'orange')})
