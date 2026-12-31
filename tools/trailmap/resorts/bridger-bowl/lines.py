"""Bridger Bowl's drawn lines and printed names, from its November 2025 trail map PDF: [(colour, [(x, y) in pt, ...])] in the order they
are drawn. Each run is one stroke, whole under its name; a road is purple. The base area's inset draws its own again. The names are
live text, each in its line's colour behind its symbol, a glyph of the ZapfDingbats font.

    python3 tools/trailmap/resorts/bridger-bowl/lines.py work/bridger-bowl    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0.22, 0.66, 0.3), 'blue': (0.01, 0.44, 0.7), 'black': (0.14, 0.12, 0.13), 'road': (0.64, 0.2, 0.58)}
MAP = 1080  # pt: the legend and the notices begin here


def colour(c):
    return next((k for k, v in INK.items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.02), None)


def stroke(d):
    """A stroked path's points, some 2 pt apart; a path in parts gives several."""
    parts = []
    for it in d['items']:
        q = np.array([(p.x, p.y) for p in it[1:]]) if it[0] in 'lc' else None
        if q is None:
            continue
        if it[0] == 'c':
            t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / 2)))[:, None]
            q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
        q = [tuple(p) for p in q.tolist()]
        if parts and math.dist(parts[-1][-1], q[0]) < 0.1:
            parts[-1] += q[1:]
        else:
            parts.append(q)
    return parts


def lines(pdf):
    out = []
    for d in pymupdf.open(pdf)[0].get_drawings():
        if d['type'] == 's' and 0.9 < d['width'] < 2.1 and colour(d['color']) and d['rect'].x0 < MAP:
            out += [(colour(d['color']), p) for p in stroke(d)]
    return out


if __name__ == '__main__':
    pdf = os.path.join(sys.argv[1], 'map.pdf')
    L = lines(pdf)
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK})
    for i, (c, p) in enumerate(L):
        print(i, c, [round(v) for v in p[0]], '->', [round(v) for v in p[-1]], round(sum(math.dist(a, b) for a, b in zip(p, p[1:]))))
