"""Wolf Creek's drawn lines, from its January 2026 trail map PDF: [(colour, [(x, y) in pt, ...])] in the order they are drawn.
Each is one stroke 1 pt wide, solid or dashed (the legend's Beginner and Less Difficult are the dashed green and blue), drawn
whole under its symbols and its names.

    python3 tools/trailmap/resorts/wolf-creek/lines.py work/wolf-creek    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': [(0, 0.5, 0.26), (0.22, 0.71, 0.29)], 'blue': [(0.11, 0.46, 0.74), (0, 0.34, 0.55)], 'black': [(0.14, 0.12, 0.13)]}
WIDTH = (0.9, 1.4)  # pt
CUTS = [  # one stroke under two runs, cut where the second begins (names.py says why there)
    ('blue', (1301.2, 393.1)),  # Pitch's Gate, Orion's Beltway
    ('blue', (1540.0, 350.9)),  # Park Avenue, Navajo Trail
    ('blue', (1922.6, 481.7)),  # Quick Silver, Kaa
    ('green', (1836.0, 566.5)),  # Susan's, Nova
]


def colour(c):
    return next((k for k, w in INK.items() for v in w if c and max(abs(a - b) for a, b in zip(c, v)) < 0.015), None)


def strokes(d):
    """A path's strokes, each its points some 2 pt apart."""
    out = []
    for it in d['items']:
        q = np.array([(p.x, p.y) for p in it[1:]])
        if it[0] == 'c':
            t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / 2)))[:, None]
            q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
        q = [tuple(p) for p in q.tolist()]
        if out and math.dist(out[-1][-1], q[0]) < 0.1:
            out[-1] += q[1:]
        else:
            out.append(q)
    return out


def lines(pdf):
    out = []
    for d in pymupdf.open(pdf)[0].get_drawings():
        c = colour(d['color']) if d['type'] == 's' and WIDTH[0] < d['width'] < WIDTH[1] else None
        if c and max(d['rect'].width, d['rect'].height) > 12:
            assert all(it[0] in 'lc' for it in d['items'])
            out += [(c, p) for p in strokes(d)]
    for ink, at in CUTS:
        i, j = min(((i, j) for i, (c, p) in enumerate(out) if c == ink for j in range(1, len(p) - 1)
                    if min(math.dist(p[j], p[0]), math.dist(p[j], p[-1])) > 3), key=lambda v: math.dist(at, out[v[0]][1][v[1]]))
        c, p = out[i]
        assert math.dist(at, p[j]) < 1.5, f'no {ink} line through {at}'
        out[i:i + 1] = [(c, p[:j + 1]), (c, p[j:])]
    return out


if __name__ == '__main__':
    L = lines(os.path.join(sys.argv[1], 'map.pdf'))
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK})
