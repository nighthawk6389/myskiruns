"""Marmot Basin: the map image, its runs' lines and their numbers, for tools/trailmap/pdf_resort.py.

- Image: the resort's 2025-26 map, a flattened 3825 x 3404 px JPEG, from under its title (resort.BOX).
- Lines: the 2017-18 PDF's, the same artwork: 3 pt strokes in the runs' green, blue and black, whole, on under their
  symbols and names, laid on the image by resort.REG (register_pages.py: 700 of its features agree, half of them within
  0.45 px). The seven runs drawn anew since, and Knob Traverse's upper end (names.REDRAWN, NEW_TOP), are routed along
  the image's own ink. checks/redrawn.py measures every line against it.
- Names: a run's number is printed on its line (white live text in the PDF); names.RUNS has each number's name.

Writes, in $MARMOT_BASIN_WORK (default work/marmot-basin): map.png, pieces.json (one line per stroke, with its run's
name), printed.json (a label at every number, map px).
"""
import json
import math
import os
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import names  # noqa: E402
from resort import BOX, REG  # noqa: E402
from route_trace import Router  # noqa: E402

W = os.path.abspath(os.environ.get('MARMOT_BASIN_WORK', os.path.join(REPO, 'work/marmot-basin')))
JPG, PDF = os.path.join(W, 'marmot_2025-26.jpg'), os.path.join(W, 'marmot_2017-18.pdf')
INK = {'green': (0.07, 0.56, 0.41), 'blue': (0.12, 0.26, 0.58), 'black': (0, 0, 0), 'white': (1, 1, 1)}  # the PDF's strokes
ON_IMAGE = {'green': (22, 147, 108), 'blue': (30, 66, 150), 'black': (4, 4, 4)}  # the same on the JPEG
NEAR = 13  # px: a number's middle from its line


def to_image(x, y):
    a, b, c, d, e, f = REG
    return a * x + b * y + c, d * x + e * y + f


def strokes(page):
    """The PDF's 3 pt strokes as (colour, points on the image)."""
    out = []
    for g in page.get_drawings():
        if g['type'] != 's' or abs(g['width'] - 3) > 0.1:
            continue
        cls = next((k for k, c in INK.items() if max(abs(u - v) for u, v in zip(c, g['color'])) < 0.02), None)
        if not cls or cls == 'white' and g['rect'].width < 400:  # the small white ones are letters' halos
            continue
        pts = []
        for it in g['items']:
            p = [to_image(*q) for q in it[1:]]
            if pts and math.dist(pts[-1], p[0]) > 0.5:
                raise ValueError('a stroke in parts')
            if it[0] == 'l':
                seg = p
            else:
                n = max(2, round(sum(math.dist(u, v) for u, v in zip(p, p[1:])) / 4))
                t = np.linspace(0, 1, n + 1)[:, None]
                q = np.array(p)
                seg = ((1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]).tolist()
            pts += seg if not pts else seg[1:]
        out.append((cls, [tuple(p) for p in pts]))
    return out


def numbers(page):
    """The runs' numbers (white, 19.5 pt), each with its middle on the image."""
    out = set()
    for block in page.get_text('dict')['blocks']:
        for s in (s for ln in block.get('lines', []) for s in ln['spans']):
            if s['text'].strip().isdigit() and s['color'] == 0xffffff and abs(s['size'] - 19.5) < 0.1:
                x0, y0, x1, y1 = s['bbox']
                x, y = to_image((x0 + x1) / 2, (y0 + y1) / 2)
                out.add((int(s['text']), round(x, 1), round(y, 1)))
    return sorted(out)


def away(q, line):
    """The point's distance from the line, and how far along it the nearest place is."""
    best, s = (9e9, 0), 0
    for a, b in zip(line, line[1:]):
        n = math.dist(a, b)
        t = max(0, min(1, ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / max(n * n, 1e-9)))
        best = min(best, (math.dist(q, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))), s + t * n))
        s += n
    return best


class Ink:
    """The image's own lines, for the ones redrawn."""

    def __init__(self, im):
        self.R = Router(im, 'vail')
        self.R.snap = lambda cls, q, r=0: q
        A = self.R.A.astype(np.int16)
        self.d = {k: cv2.GaussianBlur(np.abs(A - c).max(axis=2).astype(np.float32), (11, 11), 3) for k, c in ON_IMAGE.items()}

    def trace(self, cls, pts):
        """Points read on the line, joined along the middle of its ink, a list of them straight."""
        d = self.d[cls]
        self.R.costs[(cls, False)] = np.minimum(1 + (d / 45) ** 2, 5)
        out, at = [], None
        for item in pts:
            for j, (x, y) in enumerate(item if isinstance(item, list) else [item]):
                win = d[y - 5:y + 6, x - 5:x + 6]
                ys, xs = np.mgrid[-5:6, -5:6]
                i = np.unravel_index(int(np.argmin(win + 5 * np.hypot(xs, ys))), win.shape)
                q = (x, y) if isinstance(item, list) else (x + int(xs[i]), y + int(ys[i]))
                out += [q] if j or at is None else self.R.route(cls, [at, q])
                at = q
        p = np.array(out, float)
        p = p[np.r_[True, np.hypot(*np.diff(p, axis=0).T) > 0]]
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        t = np.linspace(0, s[-1], max(9, round(s[-1] / 3)))
        p = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
        w = np.exp(-0.5 * (np.arange(-6, 7) / 3) ** 2)
        for ax in (0, 1) if len(p) > 13 else ():  # without its pixel steps, reflected about its ends
            v = np.r_[2 * p[0, ax] - p[6:0:-1, ax], p[:, ax], 2 * p[-1, ax] - p[-2:-8:-1, ax]]
            p[:, ax] = np.convolve(v, w / w.sum(), mode='valid')
        return [tuple(v) for v in (p + 0.5).tolist()]


def lines():
    """[(run's name, colour, points on the image, its numbers' middles)]."""
    page = pymupdf.open(PDF)[0]
    every = strokes(page)
    drawn = [(cls, p) for cls, p in every if cls != 'white']
    on = [[] for _ in drawn]
    for n, x, y in numbers(page):
        (far, i) = min((away((x, y), p)[0], i) for i, (_c, p) in enumerate(drawn))
        if far < NEAR:
            on[i].append((n, x, y))  # the others are the lifts', in red circles
    ink, out = Ink(JPG), []
    for (cls, p), at in zip(drawn, on):
        n, = {n for n, _x, _y in at}
        nm = names.RUNS[n]
        if n in names.TWO:
            nm = f"{'Upper' if cls == names.TWO[n][0] else 'Lower'} {nm}"
        if n in names.REDRAWN:
            p = ink.trace(cls, names.REDRAWN[n])
        elif n in names.NEW_TOP:
            top = ink.trace(cls, names.NEW_TOP[n])
            if math.dist(top[-1], p[-1]) < math.dist(top[-1], p[0]):
                p = p[::-1]  # drawn from its foot: the joint is nearer the upper end
            s = away(top[-1], p)[1]
            p = top + [q for q in p if away(q, p)[1] > s + 4]
        out.append((nm, 'expert' if n in names.DOUBLE else cls, p, [(x, y) for _n, x, y in at]))
    assert {n for at in on for n, _x, _y in at} == set(names.RUNS)
    white, = [p for cls, p in every if cls == 'white']
    out.append((names.WHITE, 'black', white, [white[len(white) // 2]]))
    for nm, p in names.PARKS.items():
        out.append((nm, 'blue', p, [p[len(p) // 2]]))
    return out


def main():
    x0, y0, x1, y1 = BOX
    png = os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        Image.open(JPG).convert('RGB').crop(BOX).save(png)
    pieces, labels = [], []
    for seq, (nm, rating, p, at) in enumerate(lines()):
        q = cv2.approxPolyDP(np.array(p, np.float32).reshape(-1, 1, 2), 0.3, False).reshape(-1, 2).tolist()
        pieces.append({'id': len(pieces), 'cls': 'black' if rating == 'expert' else rating, 'name': nm,
                       'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:]))),
                       'points': [[round(100 * (x - x0) / (x1 - x0), 3), round(100 * (y - y0) / (y1 - y0), 3)] for x, y in q]})
        for j, (x, y) in enumerate(at):
            c = [round(x - x0, 1), round(y - y0, 1)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': [c], 'c': c})
    json.dump({'_source': "Marmot Basin: the 2017-18 PDF's lines on the 2025-26 image, the redrawn ones along its own (prepare.py)",
               'polylines': pieces}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len({p["name"] for p in pieces})} names, {len(pieces)} lines, {len(labels)} numbers')


if __name__ == '__main__':
    main()
