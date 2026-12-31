"""Powderhorn's drawn lines, from its 2022-23 trail map PDF: [(colour, [(x, y) in pt, ...])] in the order they are drawn.
Each is one 2 pt stroke in its rating's colour, whole, broken only for the names, which are outlined letters in the same
colour, each on a white halo.

    python3 tools/trailmap/resorts/powderhorn/lines.py work/powderhorn    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0, 0.65, 0.4), 'blue': (0.11, 0.46, 0.74), 'black': (0.14, 0.12, 0.13)}
WIDTH = 2  # pt
MAP = (0, 330, 1000, 860)  # the page's points: above it the title and the key, below it the village
HATCH = (385, 685, 455, 815)  # the learning area's hatching: straight black strokes, all one slope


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


def inside(r, box):
    return box[0] <= r.x0 and box[1] <= r.y0 and r.x1 <= box[2] and r.y1 <= box[3]


def lines(pdf):
    return [(colour(d['color']), stroke(d)) for d in pymupdf.open(pdf)[0].get_drawings()
            if d['type'] == 's' and abs(d['width'] - WIDTH) < 0.05 and colour(d['color']) and inside(d['rect'], MAP)]


def letters(pdf):
    """The middles of the printed letters, per colour."""
    out = {k: [] for k in INK}
    for d in pymupdf.open(pdf)[0].get_drawings():
        r = d['rect']
        if d['type'] == 'f' and colour(d['fill']) and inside(r, MAP) and max(r.width, r.height) < 12:
            out[colour(d['fill'])].append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return out


if __name__ == '__main__':
    pdf = os.path.join(sys.argv[1], 'map_2022-23.pdf')
    L = lines(pdf)
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK}, {k: len(v) for k, v in letters(pdf).items()}, 'letters')
