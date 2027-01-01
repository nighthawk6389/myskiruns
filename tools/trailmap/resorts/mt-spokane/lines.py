"""Mt. Spokane's drawn lines, from its front and back trail map PDFs, whose lines are live strokes: per panel [(colour, [(x, y) in pt, ...])]
in the order they are drawn. Each is a 1.5 pt (front) or 1.35 pt (back) stroke in its rating's colour, broken at its run's names, which are
outlined letters, black whatever the run's colour. Two lines of the back map run off its left side: they are cut there.

Trail to Ridge Run's second half on the front map is not a stroke but a filled ribbon with its arrow: names.py reads it by points.

    python3 tools/trailmap/resorts/mt-spokane/lines.py work/mt-spokane front   # front/lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': ((0, 0.65, 0.32),), 'blue': ((0, 0.61, 0.86),), 'black': ((0.14, 0.12, 0.13), (0, 0, 0))}
WIDTH = {'front': 1.5, 'back': 1.35}  # pt
BOX = {'front': (70, 165, 2150, 795), 'back': (0, 66, 1179, 580)}  # pt: what is shown, without the sky, the front map's key and the back one's road


def colour(c):
    return next((k for k, inks in INK.items() for v in inks if c and max(abs(a - b) for a, b in zip(c, v)) < 0.02), None)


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


def read(folder, panel):
    """A panel's (lines, middles of its names' letters)."""
    L, letters = [], []
    x0, y0, x1, y1 = BOX[panel]
    for d in pymupdf.open(os.path.join(folder, f'{panel}.pdf'))[0].get_drawings():
        r = d['rect']
        if r.y0 > y1:
            continue
        if d['type'] == 's' and abs(d['width'] - WIDTH[panel]) < 0.02 and colour(d['color']):
            L.append((colour(d['color']), [(x, y) for x, y in stroke(d) if x0 <= x <= x1 and y0 <= y <= y1]))
        elif d['type'] == 'fs' and colour(d['fill']) == 'black' and max(r.width, r.height) < 12:
            letters.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return L, letters


if __name__ == '__main__':
    W, panel = sys.argv[1:3]
    L, letters = read(W, panel)
    os.makedirs(os.path.join(W, panel), exist_ok=True)
    with open(os.path.join(W, panel, 'lines.json'), 'w') as f:
        json.dump([(c, [(round(x, 2), round(y, 2)) for x, y in p]) for c, p in L], f)
    print(panel, len(L), {k: sum(c == k for c, _p in L) for k in INK}, len(letters), 'letters')
