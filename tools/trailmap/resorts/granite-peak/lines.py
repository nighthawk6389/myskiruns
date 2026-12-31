"""Granite Peak's drawn lines, from its September 2025 trail map PDF: [(colour, [(x, y) in pt, ...])] in the order they are drawn.
Each is one stroke, whole under its symbols, broken for its name: 1.5 pt, or 2.2 pt dashes on a road or a catwalk ('ROAD or
CATWALK' in the key). Orange is a run with a terrain park ('FREESTYLE TERRAIN'), teal one with the key's Fun Slope
shield. The names are outlined black letters.

    python3 tools/trailmap/resorts/granite-peak/lines.py work/granite-peak    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0, 0.65, 0.32), 'blue': (0, 0.61, 0.86), 'black': (0.14, 0.12, 0.13), 'orange': (0.97, 0.58, 0.13), 'teal': (0, 0.32, 0.36)}
WIDTH = (1.5, 2.2)  # pt: a trail's, a road's
KEY = (2200, 1125)  # pt: the key's box begins here


def colour(c):
    return next((k for k, v in INK.items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.015), None)


def stroke(d):
    """A stroked path's points, some 2 pt apart; a path in parts gives several."""
    parts = []
    for it in d['items']:
        q = np.array([(p.x, p.y) for p in it[1:]])
        if it[0] == 'c':
            t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / 2)))[:, None]
            q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
        q = [tuple(p) for p in q.tolist()]
        if parts and math.dist(parts[-1][-1], q[0]) < 0.1:
            parts[-1] += q[1:]
        else:
            parts.append(q)
    return parts


def in_key(r):
    return r.x0 > KEY[0] and r.y0 > KEY[1]


def lines(pdf):
    out = []
    for d in pymupdf.open(pdf)[0].get_drawings():
        if d['type'] == 's' and min(abs(d['width'] - w) for w in WIDTH) < 0.05 and colour(d['color']) and not in_key(d['rect']):
            out += [(colour(d['color']), p) for p in stroke(d)]
    return out


def letters(pdf):
    """The middles of the black letters."""
    out = []
    for d in pymupdf.open(pdf)[0].get_drawings():
        r = d['rect']
        if d['type'] in ('f', 'fs') and d['fill'] and colour(d['fill']) == 'black' and max(r.width, r.height) < 15 and not in_key(r):
            out.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return out


if __name__ == '__main__':
    pdf = os.path.join(sys.argv[1], 'map.pdf')
    L = lines(pdf)
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK}, len(letters(pdf)), 'letters')
