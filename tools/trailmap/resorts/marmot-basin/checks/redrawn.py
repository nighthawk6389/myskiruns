"""Marmot Basin: how far each line of pieces.json is from the 2025-26 image's own ink, after prepare.py.

    python3 tools/trailmap/resorts/marmot-basin/checks/redrawn.py [work/marmot-basin/osm.json]

A line per run with less than 90% of its length within 3 px of its ink, away from its number and its name; and the
runs OpenStreetMap rates or names otherwise, given its file (osm_check.py fetch marmot-basin
--bbox=52.77,-118.13,52.83,-118.05).
"""
import json
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import names  # noqa: E402
import prepare as P  # noqa: E402

A = np.asarray(Image.open(os.path.join(P.W, 'map.png')).convert('RGB')).astype(int)
h, w = A.shape[:2]
# a letter's halo or a symbol's rim is white: the line runs on under it
halo = cv2.dilate((A.min(axis=2) > 246).astype(np.uint8), np.ones((9, 9), np.uint8))
ink = {k: cv2.distanceTransform((np.abs(A - c).max(axis=2) > 60).astype(np.uint8), cv2.DIST_L2, 5)
       for k, c in {**P.ON_IMAGE, 'white': (255, 255, 255)}.items()}
pieces = json.load(open(os.path.join(P.W, 'pieces.json')))['polylines']
low = 0
for p in pieces:
    if p['name'] in names.PARKS:
        continue
    q = np.array(p['points']) * (w / 100, h / 100)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    t = np.arange(0, s[-1], 2)
    x, y = (np.clip(np.interp(t, s, q[:, i]).round().astype(int), 0, m - 1) for i, m in ((0, w), (1, h)))
    white = p['name'] == names.WHITE
    d, hid = ink['white' if white else p['cls']][y, x], (halo[y, x] > 0) & (not white)
    share = (d[~hid] <= 3).mean() if (~hid).any() else 1
    if share < 0.9:
        low += 1
        off = np.nonzero(~hid & (d > 3))[0]
        print(f"{p['name']}: {share:.0%} of {round(2 * (~hid).sum())} px on its ink; off from",
              (int(x[off[0]]), int(y[off[0]])), 'to', (int(x[off[-1]]), int(y[off[-1]])))
print(f'{len(pieces)} lines, {low} less than 90% on their ink')

if len(sys.argv) > 1:
    RATE = {'easy': 'green', 'novice': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert', 'freeride': 'expert'}

    def key(t):
        return re.sub(r'[^a-z0-9]', '', t.lower())
    there = {}
    for e in json.load(open(sys.argv[1]))['elements']:
        if e['tags'].get('name') and 'piste:type' in e['tags']:
            there.setdefault(key(e['tags']['name']), [e['tags']['name'], set()])[1].add(RATE.get(e['tags'].get('piste:difficulty')))
    printed = {}
    for nm, rating, _p, _at in P.lines():
        printed.setdefault(key(nm.removeprefix('Upper ').removeprefix('Lower ') if nm[6:] in {names.RUNS[n] for n in names.TWO} else nm), [nm, set()])[1].add(rating)
    print('rated otherwise there:', [(printed[k][0], sorted(printed[k][1]), sorted(map(str, there[k][1])))
                                     for k in sorted(printed.keys() & there.keys()) if printed[k][1] != there[k][1]])
    print('rated alike:', sum(printed[k][1] == there[k][1] for k in printed.keys() & there.keys()))
    print('only there:', sorted(there[k][0] for k in there.keys() - printed.keys()))
    print('only here:', sorted(printed[k][0] for k in printed.keys() - there.keys()))
