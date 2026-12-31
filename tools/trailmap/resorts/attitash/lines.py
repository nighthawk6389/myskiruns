"""Attitash's drawn lines: the strokes of its 2023-24 map's web export, moved onto this season's image, and the few that are new.

This season's PDF and image are flat, their lines painted in; the 2023-24 export of the same drawing has them as strokes. FIT
lays that export's page on the image: found by moving the strokes until they lie on the painted lines (tools/trailmap/ink_check.py's
measure), with a median of 0.22 px of the image between them. Points are in units of this season's PDF, whose page is the
image's frame: IMAGE_UNIT px of the image each.
"""
import math
import os
import sys

import fitz

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import join_names  # noqa: E402

IMAGE_UNIT = 3.385  # px of the image (4990 across) to a point of the PDF's page (1474 across)
FIT = ((1.78723125, 5.396e-06, 32.6036), (-5.803e-06, 1.78953004, 293.4965))  # the 2023-24 page's points -> px of the image
WIDTH = 2.0  # a run's line, points of that page
INKS = {'blue': [(0, .61, .86)], 'green': [(0, .65, .32)], 'black': [(.14, .12, .13), (0, 0, 0)], 'orange': [(.98, .67, .3)]}

# drawn since: Hunky Dory, and the top of Arcade (traced by the middle of their ink); two short blue strokes stood at Arcade's top
NEW = [
    ('blue', [(336.8, 494.0), (337.3, 496.3), (338.1, 498.7), (339.4, 501.0), (340.8, 503.4), (341.4, 505.7), (341.6, 508.1)]),
    ('blue', [(322.8, 543.6), (321.3, 546.0), (320.1, 548.3), (319.0, 550.7), (318.4, 553.0), (317.8, 555.4), (317.4, 558.9)]),
    ('orange', [(883.0, 496.9), (881.0, 498.8)]),
    ('orange', [(860.6, 518.5), (857.3, 521.1), (853.7, 523.4), (850.2, 525.2), (848.2, 526.0)]),
]
GONE = [(880.9, 498.7), (849.3, 525.4)]


def move(x, y):
    return tuple(round((a * x + b * y + c) / IMAGE_UNIT, 2) for a, b, c in FIT)


def curve(a, b, c, d, n=12):
    out = []
    for i in range(1, n + 1):
        t = i / n
        w = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
        out.append(tuple(sum(k * p[j] for k, p in zip(w, (a, b, c, d))) for j in (0, 1)))
    return out


def strokes(pdf):
    """[(colour, [(x, y), ...])] of the 2023-24 export's page."""
    out = []
    for d in fitz.open(pdf)[0].get_drawings():
        ink = d['type'] == 's' and abs((d['width'] or 0) - WIDTH) < 0.05 and next(
            (k for k, tints in INKS.items() for t in tints if max(abs(a - b) for a, b in zip(d['color'], t)) < 0.03), None)
        if not ink:
            continue
        line = []
        for it in d['items']:
            if it[0] not in 'lc':
                continue
            pts = [(p.x, p.y) for p in it[1:]]
            if not line or math.dist(line[-1], pts[0]) > 0.1:
                if len(line) > 1:
                    out.append((ink, line))
                line = [pts[0]]
            line += curve(*pts) if it[0] == 'c' else [pts[1]]
        if len(line) > 1:
            out.append((ink, line))
    return out


def lines(pdf):
    """Every run's line in units of this season's PDF: the export's moved, less the ones gone and a copy drawn twice, and the new ones."""
    out = []
    for ink, p in strokes(pdf):
        p = [move(*q) for q in p]
        twice = any(k == ink and all(join_names.away(r, q)[0] < 1 for r in p) for k, q in out)
        if not twice and not any(math.dist(g, p[len(p) // 2]) < 3 for g in GONE):
            out.append((ink, p))
    return out + NEW


def letters(pdf):
    """The middles of the printed names' letters (outlined, near black) in the same units."""
    out = []
    for d in fitz.open(pdf)[0].get_drawings():
        if d['type'] == 'f' and d['fill'] and max(abs(a - b) for a, b in zip(d['fill'], (.14, .12, .13))) < 0.02:
            r = d['rect']
            if 3 < max(r.width, r.height) < 14:
                out.append(move((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return out


if __name__ == '__main__':  # for tools/trailmap/line_tiles.py: lines.py old.pdf lines.json
    import json
    import sys
    with open(sys.argv[2], 'w') as f:
        json.dump([[ink, p] for ink, p in lines(sys.argv[1])], f)
