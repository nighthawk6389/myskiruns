"""Ski Santa Fe's drawn lines, from the 2019-20 trail map PDF (skimap.org 16467), the last with vectors: [(colour, [(x, y)
in pt, ...])] in the order they are drawn. Each is one 1.8 pt stroke, whole, broken only for the names; the legend to the left has
none. The names are outlined black letters, each on a white halo. One line has another colour on this season's map (RECOLOURED).

    python3 tools/trailmap/resorts/ski-santa-fe/lines.py work/ski-santa-fe    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0, 0.66, 0.31), 'blue': (0.16, 0.23, 0.59), 'black': (0, 0, 0)}
WIDTH = 1.8  # pt
LEGEND = 288  # pt: the page's left part
RECOLOURED = [((1070.2, 459.9), 'green')]  # from Midland's name to Thruway's circle: blue in 2019-20


def colour(c):
    return next((k for k, v in INK.items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.015), None)


def stroke(d):
    """A stroked path's points, some 2 pt apart."""
    out = []
    for it in d['items']:
        q = np.array([(p.x, p.y) for p in it[1:]])
        if it[0] == 'c':
            t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / 2)))[:, None]
            q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
        q = [tuple(p) for p in q.tolist()]
        assert not out or math.dist(out[-1], q[0]) < 0.1, 'a stroke in parts'
        out += q[1:] if out else q
    return out


def lines(pdf):
    out = [(colour(d['color']), stroke(d)) for d in pymupdf.open(pdf)[0].get_drawings()
           if d['type'] == 's' and abs(d['width'] - WIDTH) < 0.05 and colour(d['color']) and d['rect'].x0 > LEGEND]
    for at, now in RECOLOURED:
        i = min(range(len(out)), key=lambda i: min(math.dist(at, out[i][1][j]) for j in (0, -1)))
        assert min(math.dist(at, out[i][1][j]) for j in (0, -1)) < 1 and out[i][0] != now, 'no such line to recolour'
        out[i] = (now, out[i][1])
    return out


def letters(pdf):
    """The middles of the black letters."""
    out = []
    for d in pymupdf.open(pdf)[0].get_drawings():
        r = d['rect']
        if d['type'] == 'f' and d['fill'] and max(d['fill']) < 0.02 and r.x0 > LEGEND and max(r.width, r.height) < 12:
            out.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return out


if __name__ == '__main__':
    pdf = os.path.join(sys.argv[1], 'ski-santa-fe_2019-20.pdf')
    L = lines(pdf)
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK}, len(letters(pdf)), 'letters')
