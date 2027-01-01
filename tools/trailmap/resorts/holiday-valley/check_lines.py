"""Holiday Valley: check the reading and the routed lines, after regen.sh.

    python3 tools/trailmap/resorts/holiday-valley/check_lines.py

OFF     a routed stretch (not a name's, not across a None) with no ink of the run's colour within 3 px of the resort's own
        2000 x 1000 picture: under a lift or another run's name, or a wrong route.
KINK    a line turning back on itself within a few px: two points read out of order, or one moved onto a neighbour.
EMPTY   a run of the built data (trailPaths.json) without a line.
REPORT  the snow report's trails (report.json) against names.py: names only there or only here, other ratings.
OSM     the same for OpenStreetMap's runs (work/holiday-valley/osm.json: osm_check.py fetch holiday-valley).
Places in px of names.py. Look at each on a crop.
"""
import json
import os
import re
import sys

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import names  # noqa: E402
import prepare as P  # noqa: E402
import resort  # noqa: E402

Z = P.Z
INKED = 75  # colour distance from the ink up to which a pixel counts as its line
A = np.asarray(Image.open(P.image()).convert('RGB')).astype(np.float32)
h, w = A.shape[:2]
far = {c: cv2.distanceTransform((np.abs(A - ink).max(2) > INKED).astype(np.uint8), cv2.DIST_L2, 5) for c, ink in P.INK.items()}
lines = iter(json.load(open(os.path.join(P.W, 'pieces.json')))['polylines'])
for nm, rating, runs, *_where in (r for rows in names.READING.values() for r in rows):
    for ln in runs:
        line = next(lines)
        assert line['name'] == nm, (line['name'], nm)
        pts = np.array([(x * w / 100, y * h / 100) for x, y in line['points']])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        m = np.array([(np.interp(v, s, pts[:, 0]), np.interp(v, s, pts[:, 1])) for v in np.arange(0, s[-1], 2 * Z)])
        for i in range(3, len(m) - 3):
            a, b = m[i] - m[i - 3], m[i + 3] - m[i]
            if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                print('KINK', nm, tuple(int(v / Z) for v in m[i]))
        if isinstance(ln, dict):
            continue
        straight = np.zeros((h, w), np.uint8)  # the names and gaps, joined straight
        for i, p in enumerate(ln):
            if p is None or isinstance(p, list):
                ends = [ln[j] for j in (i - 1, i + 1) if 0 <= j < len(ln)]
                ends = [q if isinstance(q, tuple) else q[-1 if e == 0 else 0] for e, q in enumerate(ends) if q]
                q = np.array(ends[:1] * (i > 0) + list(p or ()) + ends[-1:]) * Z
                cv2.polylines(straight, [q.astype(np.int32)], False, 1, 9 * Z)
        q = [(min(w - 1, round(x)), min(h - 1, round(y))) for x, y in m]
        ink = 'black' if rating == 'expert' else rating
        bad = [(x // Z, y // Z) for x, y in q if far[ink][y, x] > 3 * Z and not straight[y, x]]
        if bad:
            print('OFF', nm, f'{2 * len(bad)} px:', bad[0], bad[-1])
built = os.path.join(HERE, '../../../../src/data/resorts/holiday-valley/trailPaths.json')
for k, v in json.load(open(built))['trails'].items():
    if not any(len(seg) > 1 for seg in v['segments']):
        print('EMPTY', k)


def key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


def compare(title, there, spelt):
    """there: {name: rating}. spelt: {a name of the map: the name there}."""
    here = {key(spelt.get(r[0], r[0])): (r[0], r[1]) for rows in names.READING.values() for r in rows}
    there = {key(n): (n, r) for n, r in there.items()}
    print(title, 'only there:', ', '.join(sorted(there[k][0] for k in there.keys() - here.keys())))
    print(' ' * len(title), 'only here:', ', '.join(sorted(here[k][0] for k in here.keys() - there.keys())))
    for k in sorted(there.keys() & here.keys()):
        if there[k][1] != here[k][1]:
            print(title, here[k][0], f'{there[k][1]} there, {here[k][1]} on the map')


report = json.load(open(os.path.join(HERE, 'report.json')))['trails']
REPORTED = {'Easiest': 'green', 'More Difficult': 'blue', 'Most Difficult': 'black', 'Expert': 'expert', 'Gladed': 'black'}
compare('REPORT', {n: REPORTED.get(c, c) for n, c in report if c != 'Uphill Routes'}, resort.SPELT)
LEVEL = {'novice': 'green', 'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert', 'freeride': 'expert'}
osm = os.path.join(P.W, 'osm.json')
if os.path.exists(osm):
    runs = [e['tags'] for e in json.load(open(osm))['elements'] if e['tags'].get('name') and 'aerialway' not in e['tags']]
    compare('OSM', {t['name']: LEVEL.get(t.get('piste:difficulty'), t.get('piste:difficulty')) for t in runs}, resort.SPELT_OSM)
