"""Great Divide: check the routed lines (pieces.json) against the paint, after prepare.py.

    python3 tools/trailmap/resorts/great-divide/check_lines.py

OFF   a routed stretch (not a name's) more than 5 px from its ink: under a lift or another run's name, or a wrong route.
LEFT  a thin line in a run's ink, 60 px or longer, with no overlay on it: a run not read, or paint in the same colour.
OSM   the names OpenStreetMap has (work/great-divide/osm.json: osm_check.py fetch great-divide --bbox
      46.72,-112.36,46.79,-112.26) and the map doesn't, and the other way round.
Places in px of the resort's whole image, as in names.py. Look at each on a crop.
"""
import json
import math
import os
import re
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names  # noqa: E402
import prepare as P  # noqa: E402
import resort  # noqa: E402

x0, y0, x1, y1 = resort.BOX
w, h = x1 - x0, y1 - y0
R = P.Router(os.path.join(P.W, 'native.png'), 'vail')
ink = {c: P.costs(R, c) for c in P.INK}
far = {c: cv2.distanceTransform((d == 0).astype(np.uint8), cv2.DIST_L2, 5) for c, d in ink.items()}
lines = iter(json.load(open(os.path.join(P.W, 'pieces.json')))['polylines'])
covered = np.zeros((h, w), np.uint8)
for row in names.READING:
    cls = row[4] if len(row) > 4 else P.CLS[row[1]]
    for ln in row[3]:
        line = next(lines)
        assert line['name'] == row[0], (line['name'], row[0])
        pts = np.array([(x * w / 100, y * h / 100) for x, y in line['points']])
        cv2.polylines(covered, [pts.astype(np.int32)], False, 1, 21)
        straight = np.zeros((h, w), np.uint8)  # the names and gaps, joined straight
        for i, p in enumerate(ln):
            if p is None or isinstance(p, list):
                a = [ln[i - 1]] if i and isinstance(ln[i - 1], tuple) else []
                b = [ln[i + 1]] if i + 1 < len(ln) and isinstance(ln[i + 1], tuple) else []
                q = np.array(a + list(p or ()) + b) - (x0, y0)
                cv2.polylines(straight, [q.astype(np.int32)], False, 1, 25)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        t = np.arange(0, s[-1], 3)
        q = [(round(x), round(y)) for x, y in zip(np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1]))]
        bad = [(x + x0, y + y0) for x, y in q if far[cls][y, x] > 5 and not straight[y, x]]
        if bad:
            print('OFF', row[0], f'{3 * len(bad)} px:', bad[0], bad[-1])
for cls, d in ink.items():
    if cls == 'thin':
        continue
    n, lab, st, _c = cv2.connectedComponentsWithStats((d > 0).astype(np.uint8), connectivity=8)
    for k in range(1, n):
        x, y, bw, bh, area = st[k]
        if math.hypot(bw, bh) < 60 or area > 9 * math.hypot(bw, bh):
            continue
        part = lab[y:y + bh, x:x + bw] == k
        if d[y:y + bh, x:x + bw][part].max() < 2.5 and (covered[y:y + bh, x:x + bw][part] == 0).mean() > 0.4:
            print('LEFT', cls, f'{area} px of ink in {bw}x{bh} at', (int(x + x0), int(y + y0)))
osm = os.path.join(P.W, 'osm.json')
if os.path.exists(osm):
    def key(t):
        return re.sub(r'[^a-z0-9]', '', t.lower())
    there = {key(e['tags']['name']): e['tags']['name'] for e in json.load(open(osm))['elements']
             if e['tags'].get('name') and 'aerialway' not in e['tags']}
    here = {key(r[0]): r[0] for r in names.READING}
    print('OSM  only there:', ', '.join(sorted(there[k] for k in there.keys() - here.keys())))
    print('     only here:', ', '.join(sorted(here[k] for k in here.keys() - there.keys())))
