"""Mt. Rose's drawn lines, from the PDFs of its three trail maps: per panel [(colour, [(x, y) in pt, ...])] in the order they are drawn.
Each is a thin stroke in green, blue, black or the parks' orange, broken for its run's name; the lifts are maroon and thicker, the
boundary yellow, the gates of The Chutes red. Most of the single-diamond and double-diamond runs have no line, only a symbol and a name.

    python3 tools/trailmap/resorts/mt-rose/lines.py work/mt-rose    # lines_<panel>.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf

INK = {'green': (0.005, 0.65, 0.31), 'blue': (0.03, 0.61, 0.855), 'black': (0.14, 0.12, 0.13), 'park': (0.98, 0.67, 0.3)}
PDF = {'main': 'main_2024-25.pdf', 'slide-bowl': 'slide_2020-21.pdf', 'beginner': 'beginner_2022-23.pdf'}
WIDTH = {'main': (2.0, 3.0), 'slide-bowl': (1.2, 2.0), 'beginner': (2.0,)}  # pt: the runs' lines, and Wild Card's
OUTLINED = {'main': (2340, 505, 2430, 545)}  # where the one stroke lies that is drawn as its outline: Lakeside's start
FIRST = {'main': 67940, 'slide-bowl': 12940, 'beginner': 33190}  # the page's drawings before these are its painting


def colour(c):
    return next((k for k, v in INK.items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.035), None)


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


def middle(d):
    """The middle line of a stroke drawn as its outline: its two sides, point by point, between its two ends."""
    p = np.array(stroke(d))
    i, j = np.unravel_index(np.argmax(np.hypot(*(p[:, None] - p[None]).transpose(2, 0, 1))), (len(p), len(p)))
    sides = []
    for q in (p[i:j + 1], np.vstack([p[j:], p[:i + 1]])[::-1]):
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        t = np.linspace(0, s[-1], 40)
        sides.append(np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])])
    return [tuple(v) for v in ((sides[0] + sides[1]) / 2).tolist()]


def lines(folder, panel):
    page = pymupdf.open(os.path.join(folder, PDF[panel]))[0]
    drawn = page.get_drawings()[FIRST[panel]:]
    return [(colour(d['color']), stroke(d)) for d in drawn
            if d['type'] == 's' and any(abs(d['width'] - w) < 0.02 for w in WIDTH[panel]) and colour(d['color'])] + \
           [(colour(d['fill']), middle(d)) for d in drawn if OUTLINED.get(panel) and d['type'] == 'f' and colour(d['fill'])
            and pymupdf.Rect(OUTLINED[panel]).contains(d['rect']) and d['rect'].width > 20]


if __name__ == '__main__':
    for name in PDF:
        L = lines(sys.argv[1], name)
        json.dump(L, open(os.path.join(sys.argv[1], f'lines_{name}.json'), 'w'))
        print(name, len(L), {k: sum(c == k for c, _p in L) for k in INK})
