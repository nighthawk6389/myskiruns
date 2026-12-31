"""Bogus Basin's drawn lines, from its trail map PDF: [(colour, [(x, y), ...])] in the order they are drawn, in quarters of a
page's points (the page is 5040 pt wide: UNIT), which join_names.py's reaches are made for.

- The runs: 4.7 pt strokes in the rating's colour, whole under their names and symbols.
- The cat tracks: white bands with an arrowhead every 36 pt, each band a row of tiles, a shape apiece, that ends at the run's name
  and goes on after it. Two tiles in a row share an edge, across the band: the line runs through the middles of those edges.
  Its colour is its arrowheads'.

    python3 tools/trailmap/resorts/bogus-basin/lines.py work/bogus-basin    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

UNIT = 4  # pt
INK = {'green': [(0.24, 0.61, 0.27)], 'blue': [(0.19, 0.42, 0.63), (0.28, 0.44, 0.64)], 'black': [(0.19, 0.18, 0.17), (0.18, 0.18, 0.17)]}
WHITE = (0.88, 0.87, 0.85)
WIDTH = (4.5, 4.9)  # pt, a run's stroke
BAND = (14.8, 16.1)  # pt, across a cat track
CUTS = [  # one stroke under two names, cut where the second run begins (names.py says why there)
    ('blue', (588.0, 591.0)), ('blue', (678.0, 677.0)),  # Bonanza, Lower Bonanza, Comeback
    ('black', (567.3, 635.0)),  # Majestic, Lower Majestic
    ('blue', (283.0, 608.0)),  # Paradise, Lower Paradise
    ('black', (702.0, 580.0)),  # Upper Triumph, Triumph
    ('blue', (981.0, 634.0)),  # Snoozer, Wake Up Jim
]


def near(c, v):
    return bool(c) and max(abs(a - b) for a, b in zip(c, v)) < 0.012


def colour(c):
    return next((k for k, w in INK.items() for v in w if near(c, v)), None)


def curve(it, step):
    q = np.array([(p.x, p.y) for p in it[1:]])
    if it[0] == 'c':
        t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / step)))[:, None]
        q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
    return [tuple(p) for p in q.tolist()]


def stroke(d):
    """A stroked path's points, some 6 pt apart."""
    out = []
    for it in d['items']:
        q = curve(it, 6)
        assert not out or math.dist(out[-1], q[0]) < 0.1, 'a stroke in parts'
        out += q[1:] if out else q
    return out


def tile(d):
    """A cat track's tile as its two edges across the band and the middle between its two sides, or None."""
    its = [it for it in d['items'] if it[0] in 'lc' and math.dist(it[1], it[-1]) > 0.05]
    if not 4 <= len(its) <= 40:
        return None
    n, best = len(its), None
    L = [math.dist(it[1], it[-1]) for it in its]
    ends = [i for i in range(n) if its[i][0] == 'l' and BAND[0] < L[i] < BAND[1]]
    for a in ends:
        for b in ends:
            if a < b:
                one, two = sum(L[a + 1:b]), sum(L[b + 1:] + L[:a])
                if min(one, two) > 12 and (best is None or abs(one - two) < best[0]):
                    best = (abs(one - two), a, b)
    if not best or best[0] > 25:
        return None
    _d, a, b = best
    side = lambda ks: [p for k in ks for p in curve(its[k], 2)]  # noqa: E731
    halves = [side(range(a + 1, b)), side([*range(b + 1, n), *range(a)])]
    mid = [np.array(h)[int(np.argmin([abs(u - v) for u, v in ((sum(math.dist(p, q) for p, q in zip(h[:i + 1], h[1:i + 1])),
           sum(math.dist(p, q) for p, q in zip(h, h[1:])) / 2) for i in range(len(h)))]))] for h in halves]
    edge = lambda k: ((its[k][1].x + its[k][-1].x) / 2, (its[k][1].y + its[k][-1].y) / 2)  # noqa: E731
    return edge(a), tuple(((mid[0] + mid[1]) / 2).tolist()), edge(b)


def tracks(drawings):
    tiles = [(d['rect'], tile(d)) for d in drawings if d['type'] == 'f' and near(d['fill'], WHITE)]
    tiles = [(r, t) for r, t in tiles if t]
    heads = [((d['rect'].x0 + d['rect'].x1) / 2, (d['rect'].y0 + d['rect'].y1) / 2, colour(d['fill'])) for d in drawings
             if d['type'] == 'f' and colour(d['fill']) and len(d['items']) <= 6 and 9 < max(d['rect'].width, d['rect'].height) < 26]
    rows = []
    for r, (a, m, b) in tiles:
        ink = [c for x, y, c in heads if r.x0 <= x <= r.x1 and r.y0 <= y <= r.y1]
        rows.append(([a, m, b], ink))
    going = True
    while going:  # join the rows whose ends touch
        going = False
        for i in range(len(rows)):
            for j in range(i + 1, len(rows)):
                p, q = rows[i][0], rows[j][0]
                hit = next(((s, t) for s in (0, -1) for t in (0, -1) if math.dist(p[s], q[t]) < 1), None)
                if hit:
                    p, q = p[::-1] if hit[0] == 0 else p, q[::-1] if hit[1] == -1 else q
                    rows[i] = (p + q[1:], rows[i][1] + rows[j][1])
                    del rows[j]
                    going = True
                    break
            if going:
                break
    return [(max(sorted(set(ink)), key=ink.count), p) for p, ink in rows if ink]  # a row with no arrowhead is a letter of the legend's


def lines(pdf):
    D = pymupdf.open(pdf)[0].get_drawings()
    out = [(colour(d['color']), stroke(d)) for d in D if d['type'] == 's' and WIDTH[0] < d['width'] < WIDTH[1] and colour(d['color'])]
    out = [(c, [(x / UNIT, y / UNIT) for x, y in p]) for c, p in out + tracks(D)]
    for ink, at in CUTS:
        i, j = min(((i, j) for i, (c, p) in enumerate(out) if c == ink for j in range(1, len(p) - 1)
                    if min(math.dist(p[j], p[0]), math.dist(p[j], p[-1])) > 3),
                   key=lambda v: math.dist(at, out[v[0]][1][v[1]]))
        c, p = out[i]
        assert math.dist(at, p[j]) < 1.5, f'no {ink} line through {at}'
        out[i:i + 1] = [(c, p[:j + 1]), (c, p[j:])]
    return out


def letters(pdf):
    """The middles of the names' letters."""
    out = []
    for d in pymupdf.open(pdf)[0].get_drawings():
        r = d['rect']
        if d['type'] == 'f' and near(d['fill'], (0.18, 0.18, 0.17)) and 5 < max(r.width, r.height) < 32:
            out.append(((r.x0 + r.x1) / 2 / UNIT, (r.y0 + r.y1) / 2 / UNIT))
    return out


if __name__ == '__main__':
    pdf = os.path.join(sys.argv[1], 'map.pdf')
    L = lines(pdf)
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK}, len(letters(pdf)), 'letters')
    for i, (c, p) in enumerate(L[81:]):
        print(81 + i, c, len(p), [round(v) for v in p[0] + p[-1]])
