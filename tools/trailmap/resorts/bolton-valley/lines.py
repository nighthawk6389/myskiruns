"""What Bolton Valley's trail map PDF draws of its runs, in points of its page:

- lines(): its strokes, [(colour, [(x, y), ...])]: thin green, blue and orange lines down the middle of the easier runs and
  the parks, broken for the names and symbols. Black runs, and the last stretches of many others, have none.
- slope(): one run's painted slope, a white shape of its own (or yellow, lit at night), as an image at ZOOM px per pt, white on
  black: what tools/trailmap/slope_trace.py follows where no line is drawn.
- letters(): the middles of the names' letters, by their colour: outlines, each a fill of its own.

    python3 tools/trailmap/resorts/bolton-valley/lines.py work/bolton-valley    # lines.json, for tools/trailmap/line_tiles.py;
                                                                                # slopes.png: the slopes, each with its drawing step
"""
import io
import json
import math
import os
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont

INK = {'green': (0.0, 0.65, 0.32), 'blue': (0.18, 0.19, 0.57), 'black': (0.14, 0.12, 0.12), 'park': (0.96, 0.52, 0.12)}
BOX = (20, 50, 1140, 725)  # pt: the mountain, above the notices and the legend
SLOPES = range(1, 79)  # the slopes' drawing steps
ZOOM = 2


def near(a, b):
    return a is not None and max(abs(u - v) for u, v in zip(a, b)) < 0.015


def colour(c):
    return next((k for k, v in INK.items() if near(c, v)), None)


def inside(r):
    return BOX[0] < r.x0 and r.x1 < BOX[2] and BOX[1] < r.y0 and r.y1 < BOX[3]


def flat(it):
    """A path item's points, about a pt apart."""
    q = [(p.x, p.y) for p in it[1:]]
    if it[0] != 'c':
        return q
    n = max(3, round(sum(math.dist(a, b) for a, b in zip(q, q[1:]))))
    return [tuple((1 - t) ** 3 * q[0][k] + 3 * (1 - t) ** 2 * t * q[1][k] + 3 * (1 - t) * t * t * q[2][k] + t ** 3 * q[3][k]
                  for k in (0, 1)) for t in (i / n for i in range(n + 1))]


def path(d):
    """A path's points; one in parts gives several."""
    parts = []
    for it in d['items']:
        q = flat(it)
        if parts and math.dist(parts[-1][-1], q[0]) < 0.1:
            parts[-1] += q[1:]
        else:
            parts.append(q)
    return parts


def drawings(pdf):
    return pymupdf.open(pdf)[0].get_drawings()


def lines(D):
    return [(colour(d['color']), [(round(x, 2), round(y, 2)) for x, y in p]) for d in D
            if d['type'] == 's' and 0.9 < (d['width'] or 0) < 1.7 and colour(d['color']) and inside(d['rect']) for p in path(d)]


def letters(D):
    out = {k: [] for k in INK}
    for d in D:
        r, k = d['rect'], colour(d['fill']) if d['type'] == 'f' else None
        if k and inside(r) and max(r.width, r.height) < 12 and abs(r.width - 7.75) + abs(r.height - 7.75) > 0.3:  # (a blue square's size)
            out[k].append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return out


def slope(D, steps):
    """The slopes drawn at these steps, as a PNG in memory."""
    im = np.zeros((round(864 * ZOOM), round(1170 * ZOOM)), np.uint8)
    for i in steps:
        assert i in SLOPES and D[i]['type'] == 'f' and min(D[i]['fill'][:2]) > 0.9, i
        cv2.fillPoly(im, [np.round(np.array(p) * ZOOM * 16).astype(np.int32) for p in path(D[i])], 255, shift=4)
    out = io.BytesIO()
    Image.fromarray(im).save(out, 'PNG')
    out.seek(0)
    return out


if __name__ == '__main__':
    W = sys.argv[1]
    D = drawings(os.path.join(W, 'map.pdf'))
    L = lines(D)
    json.dump(L, open(os.path.join(W, 'lines.json'), 'w'))
    im = Image.new('RGB', (1170 * ZOOM, 760 * ZOOM))
    d, f = ImageDraw.Draw(im, 'RGBA'), ImageFont.load_default(18)
    for i in SLOPES:
        if D[i]['type'] == 'f' and min(D[i]['fill'][:2]) > 0.9:
            c = ('#ff5555', '#55ff55', '#5599ff', '#ffff55', '#ff55ff', '#55ffff', '#ffaa55')[i % 7]
            p = [(x * ZOOM, y * ZOOM) for x, y in path(D[i])[0]]
            d.polygon(p, outline=c, fill=c + '30')
            d.text(p[len(p) // 3], str(i), fill=c, font=f, stroke_width=2, stroke_fill='black')
    im.save(os.path.join(W, 'slopes.png'))
    print({k: len(v) for k, v in letters(D).items()})
    for i, (c, p) in enumerate(L):
        print(i, c, [round(v) for v in p[0]], '->', [round(v) for v in p[-1]], round(sum(math.dist(a, b) for a, b in zip(p, p[1:]))))
