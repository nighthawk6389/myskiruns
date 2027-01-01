"""Mountain High: check the reading and the routed lines, after prepare.py.

    python3 tools/trailmap/resorts/mountain-high/check_lines.py

OFF     a routed stretch (not a name's or a mark's) with no ink of the run's colour within 2 px: under a lift or another
        run's name, or a wrong route.
EMPTY   a run of the built data (trailPaths.json) with no line.
OSM     the names OpenStreetMap has (work/mountain-high/osm.json: osm_check.py fetch mountain-high --bbox
        34.36,-117.72,34.40,-117.63) and the map doesn't, the other way round, and its ratings where they differ.
Places in px of the picture, as in names.py. Look at each on a crop.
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
HERE = os.path.dirname(os.path.abspath(__file__))
for panel in resort.IMAGE:
    W = os.path.join(P.ROOT, panel)
    R = P.Router(os.path.join(W, 'large.png'), 'vail')
    h, w = R.A.shape[:2]
    far = {c: cv2.distanceTransform((P.distance(R, ink) > INKED).astype(np.uint8), cv2.DIST_L2, 5) for c, ink in P.INK.items()}
    lines = iter(json.load(open(os.path.join(W, 'pieces.json')))['polylines'])
    for nm, rating, runs in names.READING[panel]:
        for ln in runs:
            line = next(lines)
            assert line['name'] == nm, (line['name'], nm)
            inks = {P.CLS[rating]} | {p for p in ln if isinstance(p, str)}
            off = np.min([far[c] for c in inks], axis=0)
            pts = np.array([(x * w / 100, y * h / 100) for x, y in line['points']])
            straight = np.zeros((h, w), np.uint8)  # the names and marks, joined straight, with the way to the next point
            solid = [p for p in ln if not isinstance(p, str)]
            for i, p in enumerate(solid):
                if isinstance(p, list):
                    near = [solid[j] for j in (i - 1, i + 1) if 0 <= j < len(solid)]
                    q = near[:1] * (i > 0) + p + near[-1:] * (i + 1 < len(solid))
                    q = [v if isinstance(v, tuple) else v[0] for v in q]
                    q = (np.array(q) - (resort.LEFT, 0) + 0.5) * Z
                    cv2.polylines(straight, [q.astype(np.int32)], False, 1, 9 * Z)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
            t = np.arange(0, s[-1], Z)
            q = [(min(w - 1, round(x)), min(h - 1, round(y))) for x, y in zip(np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1]))]
            bad = [(x // Z + resort.LEFT, y // Z) for x, y in q if off[y, x] > 2 * Z and not straight[y, x]]
            if bad:
                print('OFF', panel, nm, f'{len(bad)} px:', bad[0], bad[-1])
    trails = json.load(open(os.path.join(HERE, '../../../../src/data/resorts/mountain-high/panels', panel, 'trailPaths.json')))['trails']
    drawn = sum(any(len(s) > 1 for s in v['segments']) for v in trails.values())
    print(f'{panel}: {drawn} runs with a line, {len(names.READING[panel])} read')
    for k, v in trails.items():
        if not any(len(s) > 1 for s in v['segments']):
            print('EMPTY', panel, k)
rated = {nm: r for rows in names.READING.values() for nm, r, _l in rows}
osm = os.path.join(P.ROOT, 'osm.json')
if os.path.exists(osm):
    def key(t):
        return re.sub(r'[^a-z0-9]', '', t.lower())
    LEVEL = {'novice': 'green', 'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert'}
    there = {key(e['tags']['name']): e['tags'] for e in json.load(open(osm))['elements']
             if e.get('tags', {}).get('name') and e['tags'].get('piste:type')}
    here = {key(nm): nm for nm in rated}
    print('OSM  only there:', ', '.join(sorted(there[k]['name'] for k in there.keys() - here.keys())))
    print('     only here:', ', '.join(sorted(here[k] for k in here.keys() - there.keys())))
    for k in sorted(there.keys() & here.keys()):
        if LEVEL.get(there[k].get('piste:difficulty')) != rated[here[k]]:
            print('OSM ', here[k], there[k].get('piste:difficulty'), 'there,', rated[here[k]], 'on the map')
