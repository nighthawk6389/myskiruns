"""Mont Orford's drawn lines, from its 2021-22 trail map PDF: [(colour, [(x, y) in pt, ...])] in the order they are drawn.
Each is a 1.52 pt stroke in green, blue or black, broken for its run's name and in two where the colour changes; the names are
live text. The lifts are red, the leader lines and the learning area's hatching thinner.

    python3 tools/trailmap/resorts/mont-orford/lines.py work/mont-orford    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0.18, 0.59, 0.24), 'blue': (0, 0.33, 0.5), 'black': (0, 0, 0)}
WIDTH = 1.52  # pt
CAPITAL = 0.69  # em: a capital's height
MAP = (0, 0, 1330, 570)  # the page's points, above the road (a curve's box reaches past the page)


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
            if d['type'] == 's' and abs(d['width'] - WIDTH) < 0.02 and colour(d['color']) and inside(d['rect'], MAP)]


def letters(pdf):
    """The middles of the capitals of the names printed along the lines (those on leader lines stand level, beside them)."""
    out = []
    for b in pymupdf.open(pdf)[0].get_text('rawdict')['blocks']:
        for ln in b.get('lines', []):
            (dx, dy) = ln['dir']
            for s in ln['spans']:
                if not s['font'].endswith('FiraSansCondensed-Bold') or s['color'] or abs(dy) < 0.01:
                    continue
                for c in (c for c in s['chars'] if c['c'].strip()):
                    (x0, y0, x1, y1), (ox, oy) = c['bbox'], c['origin']
                    half = ((x0 + x1) / 2 - ox) * dx + ((y0 + y1) / 2 - oy) * dy  # of the letter's width
                    up = CAPITAL / 2 * s['size']
                    out.append((ox + half * dx + up * dy, oy + half * dy - up * dx))
    return out


if __name__ == '__main__':
    pdf = os.path.join(sys.argv[1], 'map_2021-22.pdf')
    L = lines(pdf)
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK}, len(letters(pdf)), 'letters')
