"""Monarch Mountain: check the built overlays (trailPaths.json) against the maps' ink, and the ratings, after regen.sh.

    python3 tools/trailmap/resorts/monarch/check_lines.py

OFF     a stretch of an overlay with no ink of its run's colour within 4 px, nor a name's black: a gap bridged under a lift or beside a
        symbol, or a wrong line. Green arrows are 16 px apart: allowed 12.
LEFT    a drawn line longer than 8 units that no overlay covers: a line the reading misses. Black ones under 40 units are left out:
        letters and trees (each looked at on the numbered tiles).
RATING  a run rated apart on two maps, or otherwise in the resort's snow report (report.json).
"""
import collections
import json
import math
import os
import re

import cv2
import numpy as np
from PIL import Image

import lines
import names
import prepare as P
import resort

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '../../../../src/data/resorts/monarch')
K = resort.SCALE
BY_ARROWS = ('Skywalker', 'Sleepy Hollow', 'Glade')


def dense(q, step):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(q, float), axis=0).T))]
    t = np.arange(0, s[-1] + step / 2, step)
    return np.c_[np.interp(t, s, [p[0] for p in q]), np.interp(t, s, [p[1] for p in q])]


def slug(nm):
    return re.sub(r'[^a-z0-9]+', '-', nm.lower().replace("'", '')).strip('-')


rated = {}
for panel, (w, h) in resort.SHOWN.items():
    im = np.asarray(Image.open(os.path.join(P.W, panel + '.jpg')).convert('RGB')).astype(int)
    far = {c: cv2.distanceTransform((~(abs(im - rgb[0]).max(2) <= 60)).astype(np.uint8), cv2.DIST_L2, 5) for c, rgb in lines.INK.items()}
    paths = json.load(open(os.path.join(DATA, 'panels', panel, 'trailPaths.json')))['trails']
    cover = np.zeros(im.shape[:2], np.uint8)
    n = 0
    for nm, rating, _l in names.READING[panel]:
        if rated.setdefault(nm, rating) != rating:
            print('RATING differs between maps:', nm, rating, rated[nm])
        one = paths[slug(nm)]
        for s in one.get('segments', []) if 'label' not in one else []:
            q = [(x * w / 100, y * h / 100) for x, y in s]
            cv2.polylines(cover, [np.array(q).round().astype(np.int32)], False, 1, 15)
            if rating == 'park':
                continue  # an orange band, read by hand
            pts = dense(q, K)
            own, name = far['black' if rating == 'expert' else rating], far['black']
            at = [(min(h - 1, int(y)), min(w - 1, int(x))) for x, y in pts]
            bad = [tuple((p / K).round().astype(int).tolist()) for p, i in zip(pts, at)
                   if own[i] > (12 if nm in BY_ARROWS else 4) and name[i] > 4]
            n += len(pts)
            if len(bad) > 3:
                print(f'OFF {panel} {nm}: {len(bad)} units, {bad[0]} to {bad[-1]}')
    for c, q in lines.read(P.W, panel)[0]:
        pts = (dense(q, 0.5) * K).round().astype(int)
        out = sum(not cover[min(h - 1, y), min(w - 1, x)] for x, y in pts) / len(pts)
        size = sum(math.dist(a, b) for a, b in zip(q, q[1:]))
        if size > 8 and out > 0.3 and not (c == 'black' and size < 40):
            print(f'LEFT {panel} {c} {size:.0f} units, {tuple(map(round, q[0]))} to {tuple(map(round, q[-1]))}')
    print(f'{panel}: {n} units of overlay looked at')
there = {a: n for n, a in resort.ELSEWHERE.items()}
plain = {resort._plain(n): n for n in rated}
for n, _a, r in json.load(open(os.path.join(HERE, 'report.json')))['trails']:
    nm = there.get(n) or plain.get(resort._plain(n))
    if nm is None or rated[nm] != r:
        print('RATING', n, r, '- on the maps:', rated.get(nm))
print(collections.Counter(rated.values()))
