"""Powder Mountain: check the routed lines (pieces.json) against the paint, after prepare.py.

    python3 tools/trailmap/resorts/powder-mountain/check_lines.py [--turn 45]

OFF   a stretch of a run's line more than 6 px from its ink: under a lift, a sign or an area's name, or a wrong route.
LEFT  a line's ink with no overlay near it: a run not read, or paint in the same colour (trees, lifts, signs).
TURN  a turn sharper than --turn degrees within 36 px: a hairpin, or a spur of the route.
Each with its place in px of the whole PDF image, as in names.py. Look at each on a crop.
"""
import argparse
import json
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names  # noqa: E402
import prepare as P  # noqa: E402
import resort  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('--turn', type=float, default=45)
a = ap.parse_args()
for panel, (_size, (x0, y0, x1, y1), _scale) in resort.SHEETS.items():
    R = P.Router(os.path.join(P.ROOT, panel, 'native.png'), 'vail')
    w, h = x1 - x0, y1 - y0
    ink = {c: P.centred(R, c) for c in P.INK}
    far = {c: cv2.distanceTransform((m == 0).astype(np.uint8), cv2.DIST_L2, 5) for c, m in ink.items()}
    lines = iter(json.load(open(os.path.join(P.ROOT, panel, 'pieces.json')))['polylines'])
    covered = np.zeros((h, w), np.uint8)
    for row in names.READING[panel]:
        cls = row[4] if len(row) > 4 else P.CLS[row[1]]
        for _ in row[3]:
            line = next(lines)
            assert line['name'] == row[0], (line['name'], row[0])
            pts = np.array([(x * w / 100, y * h / 100) for x, y in line['points']])
            cv2.polylines(covered, [pts.astype(np.int32)], False, 1, 17)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
            t = np.arange(0, s[-1], 3)
            q = np.c_[np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1])]
            at = [(round(x + x0), round(y + y0)) for x, y in q]
            d = [far[cls][min(h - 1, max(0, round(y))), min(w - 1, max(0, round(x)))] for x, y in q]
            start = None
            for k, v in enumerate(d + [0]):
                if v > 6 and start is None:
                    start = k
                elif v <= 6 and start is not None:
                    if k - start >= 4:
                        print('OFF', panel, row[0], f'{3 * (k - start)} px, up to {max(d[start:k]):.0f} away:',
                              at[start], at[min(k, len(at) - 1)])
                    start = None
            turns = []
            for i in range(6, len(q) - 6):
                u, v = q[i] - q[i - 6], q[i + 6] - q[i]
                turns.append((abs(math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u @ v))), i))
            seen = []
            for ang, i in sorted(turns, reverse=True):
                if ang >= a.turn and all(abs(i - j) > 12 for j in seen):
                    seen.append(i)
                    print('TURN', panel, row[0], f'{ang:.0f} degrees at', at[i])
    for cls, m in ink.items():
        left = ((m > 0) & (covered == 0)).astype(np.uint8)
        n, lab, st, _c = cv2.connectedComponentsWithStats(cv2.dilate(left, np.ones((13, 13), np.uint8)))
        size = np.bincount(lab[left > 0], minlength=n)
        for k in range(1, n):
            x, y, bw, bh = st[k, :4]
            if math.hypot(bw, bh) > 70 and size[k] > 150:
                print('LEFT', panel, cls, f'{size[k]} px of ink in {bw}x{bh} at', (int(x + x0), int(y + y0)))
