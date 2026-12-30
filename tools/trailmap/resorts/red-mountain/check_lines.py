"""RED Mountain Resort: check the reading and the routed lines, after prepare.py.

    python3 tools/trailmap/resorts/red-mountain/check_lines.py

OFF     a routed stretch (not a name's, not across a None) with no ink of the run's colour within 3 px: under a lift
        or another run's name, or a wrong route.
KINK    a line turning back on itself within a few px: two points read out of order, or one moved onto a neighbour.
        The front's Southside Road is right: the hairpin where Shortcuts leaves it is drawn so.
EMPTY   a run of the built data (trailPaths.json) with neither a line nor a marker.
OSM     OpenStreetMap's runs (work/red-mountain/osm.json: osm_check.py fetch red-mountain --bbox
        49.09,-117.87,49.13,-117.79) against names.py: names only there or only here, other ratings.
Places in px of the panel's painting, as in names.py. Look at each on a crop.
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
for panel in resort.XREF:
    W = os.path.join(P.ROOT, panel)
    R = P.Router(os.path.join(W, 'large.png'), 'vail')
    h, w = R.A.shape[:2]
    far = {c: cv2.distanceTransform((P.distance(R, ink) > INKED).astype(np.uint8), cv2.DIST_L2, 5) for c, ink in P.INK.items()}
    lines = iter(json.load(open(os.path.join(W, 'pieces.json')))['polylines'])
    for nm, rating, runs in names.READING[panel]:
        for k, ln in enumerate(runs):
            if names.is_marker(ln):
                continue
            line = next(lines)
            assert line['name'] == nm, (line['name'], nm)
            pts = np.array([(x * w / 100, y * h / 100) for x, y in line['points']])
            straight = np.zeros((h, w), np.uint8)  # the names and gaps, joined straight
            for i, p in enumerate(ln):
                if p is None or isinstance(p, list):
                    ends = [ln[j] for j in (i - 1, i + 1) if 0 <= j < len(ln)]
                    ends = [q if isinstance(q, tuple) else q[-1 if e == 0 else 0] for e, q in enumerate(ends) if q]
                    q = np.array(ends[:1] * (i > 0) + list(p or ()) + ends[-1:]) * Z
                    cv2.polylines(straight, [q.astype(np.int32)], False, 1, 9 * Z)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
            t = np.arange(0, s[-1], 2 * Z)
            q = [(min(w - 1, round(x)), round(y)) for x, y in zip(np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1]))]
            m = np.array([(np.interp(v, s, pts[:, 0]), np.interp(v, s, pts[:, 1])) for v in np.arange(0, s[-1], 2 * Z)])
            for i in range(3, len(m) - 3):
                a, b = m[i] - m[i - 3], m[i + 3] - m[i]
                if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                    print('KINK', panel, nm, tuple(int(v / Z) for v in m[i]))
            bad = [(x // Z, y // Z) for x, y in q if far[names.INK.get((panel, nm), {}).get(k, P.CLS[rating])][min(h - 1, y), x] > 3 * Z and not straight[min(h - 1, y), x]]
            if bad:
                print('OFF', panel, nm, f'{2 * len(bad)} px:', bad[0], bad[-1])
data = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../src/data/resorts/red-mountain/panels')
for panel in resort.XREF:
    for k, v in json.load(open(os.path.join(data, panel, 'trailPaths.json')))['trails'].items():
        if 'label' not in v and not any(len(s) > 1 for s in v['segments']):
            print('EMPTY', panel, k)
rated = {}
for rows in names.READING.values():
    for nm, r, _l in rows:
        if rated.setdefault(nm, r) != r:
            print('RATING differs between panels:', nm, r, rated[nm])
osm = os.path.join(P.ROOT, 'osm.json')
if os.path.exists(osm):
    def key(t):
        return re.sub(r'[^a-z0-9]', '', t.lower())
    LEVEL = {'novice': 'green', 'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert', 'freeride': 'expert'}
    there = {key(resort.ELSEWHERE.get(e['tags']['name'], e['tags']['name'])): e['tags'] for e in json.load(open(osm))['elements']
             if e['tags'].get('name') and 'aerialway' not in e['tags']}
    here = {key(nm): nm for nm in rated}
    print('OSM  only there:', ', '.join(sorted(there[k]['name'] for k in there.keys() - here.keys())))
    print('     only here:', ', '.join(sorted(here[k] for k in here.keys() - there.keys())))
    for k in sorted(there.keys() & here.keys()):
        level = there[k].get('piste:difficulty')
        if LEVEL.get(level) != rated[here[k]]:
            print('OSM ', here[k], f'{level} there, {rated[here[k]]} on the map')
