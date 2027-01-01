"""Windham's drawn lines, from its 2024-25 trail map PDF, whose lines are live strokes: [(colour, [(x, y) in pt, ...])] in the order they
are drawn. Each is a 1.25 pt stroke in its rating's colour, or a dashed 1.5 pt one (the easier way down), broken at the names. A blue line
with black dashes on it (more difficult, advanced) is its blue stroke: the dashes are strokes of their own, left out. The names are
outlined letters, black whatever the run's colour.

    python3 tools/trailmap/resorts/windham/lines.py work/windham    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0, 0.65, 0.32), 'blue': (0, 0.61, 0.86), 'black': (0.14, 0.12, 0.12)}
WIDTH = (1.2, 1.55)  # pt
BOTTOM = 955  # pt: the key is below


def colour(c):
    return next((k for k, v in INK.items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.02), None)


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
    return [(colour(d['color']), stroke(d)) for d in pymupdf.open(pdf)[0].get_drawings()
            if d['type'] == 's' and WIDTH[0] < d['width'] < WIDTH[1] and colour(d['color']) and d['rect'].y1 < BOTTOM]


def letters(pdf):
    """The middles of the names' letters, whatever the run's colour."""
    return [((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2) for d in pymupdf.open(pdf)[0].get_drawings() for r in (d['rect'],)
            if d['type'] == 'fs' and colour(d['fill']) == 'black' and max(r.width, r.height) < 12 and r.y1 < BOTTOM]


if __name__ == '__main__':
    L = lines(os.path.join(sys.argv[1], 'map.pdf'))
    with open(os.path.join(sys.argv[1], 'lines.json'), 'w') as f:
        json.dump([(c, [(round(x, 2), round(y, 2)) for x, y in p]) for c, p in L], f)
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK}, len(letters(os.path.join(sys.argv[1], 'map.pdf'))), 'letters')
