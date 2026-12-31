"""Whitewater: check the built overlays (trailPaths.json) against the map's ink, and the ratings, after regen.sh.

    python3 tools/trailmap/resorts/whitewater/check_lines.py

OFF     a stretch of an overlay with no ink of its run's colour within 3 px (of the shown image): a gap bridged under a line, a lift or
        beside a symbol, or a wrong line.
LEFT    a drawn line longer than 8 units that no overlay covers: a line the reading misses. Black ones under 32 units are left out: trees
        as black as the ink (each looked at on the numbered tiles).
RATING  a run rated apart on two photographs, or otherwise in the resort's grooming list (report.json).
Then how many runs there are of each rating; the resort counts 10 green, 34 blue, 56 black and 19 double black
(whitewatermountainresort.com/faq/).
"""
import collections
import json
import math
import os
import re

import cv2
import numpy as np

import lines
import names
import prepare as P
import resort

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '../../../../src/data/resorts/whitewater')


def dense(q, step):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(q, float), axis=0).T))]
    t = np.arange(0, s[-1] + step / 2, step)
    return np.c_[np.interp(t, s, [p[0] for p in q]), np.interp(t, s, [p[1] for p in q])]


def slug(nm):
    return re.sub(r'[^a-z0-9]+', '-', nm.lower().replace("'", '')).strip('-')


rated = {}
for panel, (w, h, scale) in resort.SHOWN.items():
    im = np.asarray(lines.picture(P.ROOT, panel)).astype(int)
    k = im.shape[1] / w  # px of the picture per unit
    far = {c: cv2.distanceTransform((~(abs(im - rgb) <= tol).all(2)).astype(np.uint8), cv2.DIST_L2, 5)
           for c, (rgb, tol) in lines.INKS.items()}
    paths = json.load(open(os.path.join(DATA, 'panels', panel, 'trailPaths.json')))['trails']
    cover = np.zeros(im.shape[:2], np.uint8)
    n = 0
    for nm, rating, _l in names.READING[panel]:
        if rated.setdefault(nm, rating) != rating:
            print('RATING differs between photographs:', nm, rating, rated[nm])
        one = paths[slug(nm)]
        for s in one.get('segments', []) if 'label' not in one else []:
            q = [(x * w * k / 100, y * h * k / 100) for x, y in s]
            cv2.polylines(cover, [np.array(q).round().astype(np.int32)], False, 1, round(6 * k))
            pts = dense(q, k)
            f = far['black' if rating == 'expert' else rating]
            bad = [tuple((p / k).round().astype(int).tolist()) for p in pts
                   if f[min(im.shape[0] - 1, int(p[1])), min(im.shape[1] - 1, int(p[0]))] > 3 * k / scale]
            n += len(pts)
            if bad:
                print(f'OFF {panel} {nm}: {len(bad)} units, {bad[0]} to {bad[-1]}')
    for c, q in lines.read(P.ROOT, panel)[0]:
        pts = (dense(q, 0.5) * k).round().astype(int)
        out = sum(not cover[min(im.shape[0] - 1, y), min(im.shape[1] - 1, x)] for x, y in pts) / len(pts)
        size = sum(math.dist(a, b) for a, b in zip(q, q[1:]))
        if size > 8 and out > 0.3 and not (c == 'black' and size < 32):
            print(f'LEFT {panel} {c} {size:.0f} units, {tuple(map(round, q[0]))} to {tuple(map(round, q[-1]))}')
    print(f'{panel}: {n} units of overlay looked at')
have = set(rated)
for n, _a, r in json.load(open(os.path.join(HERE, 'report.json')))['trails']:
    nm = n if n in have else re.sub(r'^(Upper|Lower) ', '', n)
    if nm not in have or rated[nm] != r:
        print('RATING', n, r, '- on the map:', rated.get(nm))
print(collections.Counter(rated.values()))
