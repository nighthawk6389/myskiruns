"""Lake Louise: check the reading and the routed lines, after prepare.py.

    python3 tools/trailmap/resorts/lake-louise/check_lines.py

OFF   a routed stretch (not a name's, not across a None) with no ink of the run's colour within 3 px: under a lift or
      another run's name, or a wrong route.
LIST  the resort's run list (runs.json) against names.py by number: runs only there, other names, other ratings.
OSM   the names OpenStreetMap has (work/lake-louise/osm.json: osm_check.py fetch lake-louise --bbox
      51.42,-116.19,51.49,-116.05) and the map doesn't, and the other way round.
Places in px of the resort's whole images, as in names.py. Look at each on a crop.
"""
import json
import os
import re
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import names  # noqa: E402
import prepare as P  # noqa: E402
import resort  # noqa: E402

INKED = 75  # colour distance from the ink up to which a pixel counts as its line
for panel, (x0, y0, x1, y1) in resort.BOX.items():
    w, h = x1 - x0, y1 - y0
    W = os.path.join(P.ROOT, panel)
    R = P.Router(os.path.join(W, 'map.png'), 'vail')
    far = {c: cv2.distanceTransform((P.distance(R, c) > INKED).astype(np.uint8), cv2.DIST_L2, 5) for c in P.INK}
    lines = iter(json.load(open(os.path.join(W, 'pieces.json')))['polylines'])
    for _n, nm, rating, runs in names.READING[panel]:
        for ln in runs:
            if names.is_marker(ln):
                continue
            line = next(lines)
            assert line['name'] == nm, (line['name'], nm)
            pts = np.array([(x * w / 100, y * h / 100) for x, y in line['points']])
            straight = np.zeros((h, w), np.uint8)  # the names and gaps, joined straight
            for i, p in enumerate(ln):
                if p is None or isinstance(p, list):
                    ends = [ln[j] for j in (i - 1, i + 1) if 0 <= j < len(ln)]
                    ends = [q if isinstance(q, tuple) else q[-1 if k == 0 else 0] for k, q in enumerate(ends) if q]
                    q = np.array(ends[:1] * (i > 0) + list(p or ()) + ends[-1:]) - (x0, y0)
                    cv2.polylines(straight, [q.astype(np.int32)], False, 1, 13)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
            t = np.arange(0, s[-1], 2)
            q = [(min(w - 1, round(x)), round(y)) for x, y in zip(np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1]))]
            bad = [(x + x0, y + y0) for x, y in q if far[P.CLS[rating]][y, x] > 3 and not straight[y, x]]
            if bad:
                print('OFF', panel, nm, f'{2 * len(bad)} px:', bad[0], bad[-1])
read = {n: (nm, r) for rows in names.READING.values() for n, nm, r, _l in rows if n}
for n, nm, r, _a in resort._ROWS:
    r = {'doubleblack': 'expert'}.get(r, r)
    if n not in read:
        print('LIST only there:', n, nm, r)
    elif read[n] != (nm, r):
        print('LIST', n, nm, r, '- on the map:', *read[n])
osm = os.path.join(P.ROOT, 'osm.json')
if os.path.exists(osm):
    def key(t):
        return re.sub(r'[^a-z0-9]', '', t.lower())
    there = {key(e['tags']['name']): e['tags']['name'] for e in json.load(open(osm))['elements']
             if e['tags'].get('name') and 'aerialway' not in e['tags']}
    here = {key(nm): nm for nm, _r in read.values()}
    print('OSM  only there:', ', '.join(sorted(there[k] for k in there.keys() - here.keys())))
    print('     only here:', ', '.join(sorted(here[k] for k in here.keys() - there.keys())))
