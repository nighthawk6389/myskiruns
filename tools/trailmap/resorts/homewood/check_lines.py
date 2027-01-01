"""Homewood: check the built overlays (trailPaths.json) against the map's ink, after regen.sh.

    python3 tools/trailmap/resorts/homewood/check_lines.py

OFF   a stretch of an overlay, 4 units or more, with no ink of its run's colour and no letter within 1.5 units: a name or a symbol crossed
      beside its letters, or a wrong line.
LEFT  a drawn line longer than 8 units that no overlay covers: a line the reading misses, or none of a run (names.py lists those).
"""
import json
import os
import re

import cv2
import numpy as np
from PIL import Image

import prepare as P  # first: it puts tools/trailmap on the path
import ink_lines
import lines
import names

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '../../../../src/data/resorts/homewood')
K = 2  # px per unit of the copy looked at


def dense(q, step=0.5):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(q, float), axis=0).T))]
    t = np.arange(0, s[-1] + step / 2, step)
    return np.c_[np.interp(t, s, [p[0] for p in q]), np.interp(t, s, [p[1] for p in q])]


A = np.asarray(Image.open(os.path.join(P.W, 'map_2026-27.jpg')).convert('RGB')).astype(int)
h, w = A.shape[:2]
size = (w * K // lines.UNIT, h * K // lines.UNIT)
ink = {c: (np.abs(A - np.array(v[0])).max(axis=2) < 60).astype(np.uint8) * 255 for c, v in lines.ON_PICTURE.items()}
far = {c: cv2.distanceTransform((cv2.resize(m, size, interpolation=cv2.INTER_AREA) < 100).astype(np.uint8), cv2.DIST_L2, 5) / K for c, m in ink.items()}
paths = json.load(open(os.path.join(DATA, 'trailPaths.json')))['trails']
cover = np.zeros(size[::-1], np.uint8)


def at(p):
    return min(size[1] - 1, int(p[1] * K)), min(size[0] - 1, int(p[0] * K))


looked = 0
for nm, rating, _l in (row for rows in names.READING.values() for row in rows):
    one = paths[re.sub(r'[^a-z0-9]+', '-', nm.lower().replace("'", '')).strip('-')]
    own = far[{'expert': 'black'}.get(rating, rating)]
    for s in one['segments']:
        q = dense([(x * w / 100 / lines.UNIT, y * h / 100 / lines.UNIT) for x, y in s])
        cv2.polylines(cover, [(q * K).round().astype(np.int32)], False, 1, 5 * K)
        looked += len(q) / 2
        off = [own[at(p)] > 1.5 and far['black'][at(p)] > 1.5 for p in q] + [False]
        start = None
        for i, bad in enumerate(off):
            if bad and start is None:
                start = i
            elif not bad and start is not None:
                if i - start >= 8:
                    print(f'OFF {nm}: {(i - start) / 2:.0f} units, {q[start].round().tolist()} to {q[i - 1].round().tolist()}')
                start = None
for c, found in ink_lines.marks(A.astype(np.uint8), lines.ON_PICTURE, lines.UNIT, ())[0].items():
    for p in found:
        q = dense(p)
        out = np.mean([not cover[at(a)] for a in q])
        if len(q) > 16 and out > 0.3:
            print(f'LEFT {c} {len(q) / 2:.0f} units, {tuple(map(round, p[0]))} to {tuple(map(round, p[-1]))}')
print(f'{looked:.0f} units of overlay looked at')
