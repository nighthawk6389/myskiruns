"""Lookout Pass's drawn lines, from the second page of its trail map brochure's PDF, whose lines are live strokes: per panel
[(colour, [(x, y) in pt, ...])] in the order they are drawn. They are 0.70 to 0.75 pt wide, in their rating's colour; one stroke holds
many lines, each a part of its path. The names are outlined letters, black whatever the run's colour. The page's two paintings don't overlap:
the front side fills it, and the Northstar side is laid over its sky (BOX).

    python3 tools/trailmap/resorts/lookout-pass/lines.py work/lookout-pass front   # front/lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0, 0.65, 0.32), 'blue': (0, 0.61, 0.86), 'black': (0.14, 0.12, 0.13)}
WIDTH = (0.69, 0.76)  # pt
BOX = {'front': (40, 125, 1250, 840), 'north': (696.5, 4.5, 1264.5, 330.5)}  # pt: what is shown, without the sky, and inside the inset's frame


def colour(c):
    return next((k for k, v in INK.items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.02), None)


def strokes(d):
    """A stroked path's parts, each its points some 2 pt apart."""
    out = []
    for it in d['items']:
        q = np.array([(p.x, p.y) for p in it[1:]])
        if it[0] == 'c':
            t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / 2)))[:, None]
            q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
        q = [tuple(p) for p in q.tolist()]
        if out and math.dist(out[-1][-1], q[0]) < 0.01:
            out[-1] += q[1:]
        else:
            out.append(q)
    return out


def read(pdf, panel):
    """A panel's (lines, middles of its names' letters)."""
    L, letters = [], []
    x0, y0, x1, y1 = BOX[panel]
    nx0, ny0, nx1, ny1 = BOX['north']

    def here(x, y):
        return x0 <= x <= x1 and y0 <= y <= y1 and (panel == 'north' or not (nx0 - 3 <= x <= nx1 + 3 and y <= ny1 + 3))
    for d in pymupdf.open(pdf)[1].get_drawings():
        r = d['rect']
        if d['type'] == 's' and WIDTH[0] < d['width'] < WIDTH[1] and colour(d['color']):
            for p in strokes(d):
                if here(*p[len(p) // 2]):
                    L.append((colour(d['color']), [(x, y) for x, y in p if here(x, y)]))
        elif d['type'] == 'f' and colour(d['fill']) == 'black' and max(r.width, r.height) < 9 and here((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2):
            letters.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return L, letters


if __name__ == '__main__':
    W, panel = sys.argv[1:3]
    L, letters = read(os.path.join(W, 'brochure.pdf'), panel)
    os.makedirs(os.path.join(W, panel), exist_ok=True)
    with open(os.path.join(W, panel, 'lines.json'), 'w') as f:
        json.dump([(c, [(round(x, 2), round(y, 2)) for x, y in p]) for c, p in L], f)
    print(panel, len(L), {k: sum(c == k for c, _p in L) for k in INK}, len(letters), 'letters')
