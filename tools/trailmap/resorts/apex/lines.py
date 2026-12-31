"""Apex's drawn lines, from its December 2022 trail map PDF (skimap.org 24376), whose lines are live strokes: [(colour, [(x, y)
in pt, ...])] in the order they are drawn. Each is one 1 pt stroke, whole under its symbols, broken only for the names. The names
are outlined letters in their run's colour, each on a white halo.

    python3 tools/trailmap/resorts/apex/lines.py work/apex    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': [(0, 0.55, 0.28), (0, 0.67, 0.45)], 'blue': [(0, 0.68, 0.94), (0, 0.61, 0.87), (0.15, 0.67, 0.88)], 'black': [(0, 0, 0)], 'orange': [(0.97, 0.58, 0.11)]}
WIDTH = (0.95, 1.15)  # pt: the main map's, the Wildside inset's
TURN = (596.6, 202)  # Golden Eagle and The Great Wall are one stroke, up the one and down the other: cut at its top


def colour(c):
    return next((k for k, w in INK.items() for v in w if c and max(abs(a - b) for a, b in zip(c, v)) < 0.015), None)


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
    out = []
    for d in pymupdf.open(pdf)[0].get_drawings():
        if d['type'] == 's' and WIDTH[0] < d['width'] < WIDTH[1] and colour(d['color']):
            out.append((colour(d['color']), stroke(d)))
    i, j = min(((i, j) for i, (_c, p) in enumerate(out) for j in range(len(p))), key=lambda v: math.dist(TURN, out[v[0]][1][v[1]]))
    c, p = out[i]
    assert math.dist(TURN, p[j]) < 2 and 0 < j < len(p) - 1, 'no stroke that turns at TURN'
    out[i] = (c, p[:j + 1])
    return out + [(c, p[j:])]


def letters(pdf):
    """{colour: the middles of the letters of the runs' names}."""
    out = {k: [] for k in INK}
    for d in pymupdf.open(pdf)[0].get_drawings():
        r = d['rect']
        if d['type'] in ('f', 'fs') and colour(d['fill']) and max(r.width, r.height) < 12:
            out[colour(d['fill'])].append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return out


if __name__ == '__main__':
    pdf = os.path.join(sys.argv[1], 'map_2022.pdf')
    L = lines(pdf)
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK}, {k: len(v) for k, v in letters(pdf).items()}, 'letters')
