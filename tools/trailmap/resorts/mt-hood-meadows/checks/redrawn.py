"""Mt. Hood Meadows: where the 2026-27 image draws a line or a name elsewhere than the data has it.

    python3 -I tools/trailmap/resorts/mt-hood-meadows/checks/redrawn.py      # after regen.sh (it reads the work folder)

- Lines: every 2 px of each piece (pieces.json) should lie on the image's pixels of its colour (raster_lines.py's
  masks): the pieces with more than 5% of their length over 2 px off are listed. What is left is hidden under
  something printed on the line (a name, a symbol, a lift, the uphill route's dots, a park's S/M/L sign).
- Names: each name's print on the 2025-26 page, matched on the image within 26 px of its place in that edition: the
  names that moved or no longer match are listed, with the match and the shift (resort.MOVED and GONE have them).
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
REPO = os.path.abspath(os.path.join(HERE, '../../../../..'))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(1, os.path.join(REPO, 'tools/trailmap'))
from raster_lines import masks  # noqa: E402
from resort import CLIP, SCALE, SIZE  # noqa: E402

W = os.path.abspath(os.environ.get('MT_HOOD_MEADOWS_WORK', os.path.join(REPO, 'work/mt-hood-meadows')))
new = np.asarray(Image.open(os.path.join(W, 'map.png')).convert('RGB'))
w, h = SIZE

far = {c: cv2.distanceTransform(1 - m.astype(np.uint8), cv2.DIST_L2, 5) for c, m in masks(new, 'vail').items()}
pieces = json.load(open(os.path.join(W, 'pieces.json')))['polylines']
print(f'{len(pieces)} lines; off the image\'s:')
for p in pieces:
    q = [(x * w / 100, y * h / 100) for x, y in p['points']]
    pts = [(u[0] + (v[0] - u[0]) * k / n, u[1] + (v[1] - u[1]) * k / n) for u, v in zip(q, q[1:])
           for n in [max(1, int(math.dist(u, v) / 2))] for k in range(n)]
    d = [far[p['cls']][min(h - 1, max(0, round(y))), min(w - 1, max(0, round(x)))] for x, y in pts]
    off = sum(v > 2 for v in d) / len(d)
    if off > 0.05:
        print(f'  {p["id"]} {p["cls"]} {p["lengthPx"]} px: {off:.0%} off, at most {max(d):.0f} px,',
              [tuple(round(v) for v in e) for e in (q[0], q[len(q) // 2], q[-1])])

page = pymupdf.open(os.path.join(W, 'hood_2025-26.pdf'))[1]
pix = page.get_pixmap(clip=pymupdf.Rect(CLIP[0], 0, CLIP[2], CLIP[3]), matrix=pymupdf.Matrix(SCALE, SCALE), alpha=False)
old = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, 3)
top = round(-CLIP[1] * SCALE)  # the image goes on above the 2025-26 page
labels = json.load(open(os.path.join(W, 'glyph_labels.json')))['labels']
print(f'{len(labels)} names; moved or changed:')
for lab in labels:
    q = [((p[0] - CLIP[0]) * SCALE, (p[1] - CLIP[1]) * SCALE) for p in lab['pts']]
    x0, y0 = (max(0, int(min(p[i] for p in q)) - 10) for i in (0, 1))
    x1, y1 = (int(max(p[i] for p in q)) + 10 for i in (0, 1))
    patch = old[max(0, y0 - top):y1 - top, x0:x1]
    X, Y = max(0, x0 - 26), max(0, y0 - 26)
    if min(patch.shape[:2]) < 8:
        continue
    res = cv2.matchTemplate(new[Y:y1 + 26, X:x1 + 26], patch, cv2.TM_CCOEFF_NORMED)
    _, best, _, at = cv2.minMaxLoc(res)
    dx, dy = at[0] + X - x0, at[1] + Y - y0
    if best < 0.75 or math.hypot(dx, dy) > 1.5:
        print(f'  {lab["text"]}: match {best:.2f}, {dx:+d},{dy:+d}')
