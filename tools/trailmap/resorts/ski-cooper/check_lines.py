"""Ski Cooper: check the reading and the routed lines, after prepare.py.

    python3 tools/trailmap/resorts/ski-cooper/check_lines.py

OFF     a routed stretch (not a name's, not across a None) with no ink of the run's colour within 3 px: under a lift
        or another run's name, or a wrong route.
EMPTY   a run of the built data (trailPaths.json) with neither a line nor a marker.
REPORT  the resort's trail list (report.json) against names.py: runs only there, other ratings.
OSM     the names OpenStreetMap has (work/ski-cooper/osm.json: osm_check.py fetch ski-cooper --bbox
        39.335,-106.325,39.380,-106.280) and the map doesn't, the other way round, and its ratings where they differ.
Places in px of the panel's image, as in names.py. Look at each on a crop.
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

Z = P.ZOOM
INKED = 75  # colour distance from the ink up to which a pixel counts as its line
for panel in resort.IMAGE:
    W = os.path.join(P.ROOT, panel)
    R = P.Router(os.path.join(W, 'large.png'), 'vail')
    h, w = R.A.shape[:2]
    far = {c: cv2.distanceTransform((P.distance(R, ink) > INKED).astype(np.uint8), cv2.DIST_L2, 5) for c, ink in P.INK.items()}
    lines = iter(json.load(open(os.path.join(W, 'pieces.json')))['polylines'])
    for nm, rating, runs in names.READING[panel]:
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
                    q = np.array(ends[:1] * (i > 0) + list(p or ()) + ends[-1:]) * Z
                    cv2.polylines(straight, [q.astype(np.int32)], False, 1, 9 * Z)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
            t = np.arange(0, s[-1], 2 * Z)
            q = [(min(w - 1, round(x)), round(y)) for x, y in zip(np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1]))]
            bad = [(x // Z, y // Z) for x, y in q if far[P.CLS[rating]][min(h - 1, y), x] > 3 * Z and not straight[min(h - 1, y), x]]
            if bad:
                print('OFF', panel, nm, f'{2 * len(bad)} px:', bad[0], bad[-1])
data = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../src/data/resorts/ski-cooper/panels')
for panel in resort.IMAGE:
    for k, v in json.load(open(os.path.join(data, panel, 'trailPaths.json')))['trails'].items():
        if 'label' not in v and not any(len(s) > 1 for s in v['segments']):
            print('EMPTY', panel, k)
rated = {}
for rows in names.READING.values():
    for nm, r, _l in rows:
        if rated.setdefault(nm, r) != r:
            print('RATING differs between panels:', nm, r, rated[nm])
row = {n: r for n, _a, r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']}
for n in sorted(row.keys() - {resort.ELSEWHERE.get(nm, nm) for nm in rated}):
    print('REPORT only there:', n, row[n])
for nm, r in rated.items():
    if row[resort.ELSEWHERE.get(nm, nm)] != r:
        print('REPORT', nm, f'{row[resort.ELSEWHERE.get(nm, nm)]} there, {r} on the map')
osm = os.path.join(P.ROOT, 'osm.json')
if os.path.exists(osm):
    def key(t):
        return re.sub(r'[^a-z0-9]', '', t.lower())
    LEVEL = {'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert'}
    there = {key(e['tags']['name']): e['tags'] for e in json.load(open(osm))['elements'] if e['tags'].get('name') and 'aerialway' not in e['tags']}
    here = {key({'Kamikazee': 'Kamikaze', 'Timberbash': 'Timberbrash'}.get(nm, nm)): nm for nm in rated}
    print('OSM  only there:', ', '.join(sorted(there[k]['name'] for k in there.keys() - here.keys())))
    print('     only here:', ', '.join(sorted(here[k] for k in here.keys() - there.keys())))
    for k in sorted(there.keys() & here.keys()):
        if LEVEL.get(there[k].get('piste:difficulty')) != rated[here[k]]:
            print('OSM ', here[k], there[k].get('piste:difficulty'), 'there,', rated[here[k]], 'on the map')
