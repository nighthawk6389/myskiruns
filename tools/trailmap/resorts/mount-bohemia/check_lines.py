"""Mount Bohemia: check the reading and its lines, after regen.sh.

    python3 tools/trailmap/resorts/mount-bohemia/check_lines.py

OFF     a stretch of a line with no snow, nor any of its shade, within NEAR px: in the trees, or on a road's asphalt.
        The areas' titles, the logos and the lifts lie over some runs: those show here too, and are right.
KINK    a line turning back on itself within a few px: two points read out of order.
EMPTY   a run of the built data (trailPaths.json) with neither a line nor a marker.
RATING  a run on two panels under two ratings.
OSM     OpenStreetMap's runs (osm_check.py fetch mount-bohemia --bbox 47.380,-88.030,47.400,-87.990) against names.py:
        names only there or only here, other ratings. Voodoo's are there without names.
Places in px of the downloaded images, as in names.py. Look at each on a crop.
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

NEAR = 9  # app px
LONG = 24  # app px: shorter stretches are single trees
for panel, _title in resort.PANELS:
    im = cv2.imread(os.path.join(P.ROOT, panel, 'map.png')).astype(np.int16)
    h, w = im.shape[:2]
    k = P.Image.open(os.path.join(P.ROOT, f'2026-{resort.IMAGE[panel]}.jpg')).width / w
    b, g, r = im[..., 0], im[..., 1], im[..., 2]
    snow = (b > 165) & (g > 140) & (r > 100) | (r > 200) & (g > 190)  # or the Outback's yellow bands
    snow = cv2.morphologyEx(snow.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    far = cv2.distanceTransform(1 - snow, cv2.DIST_L2, 5)
    for line in json.load(open(os.path.join(P.ROOT, panel, 'pieces.json')))['polylines']:
        pts = np.array([(x * w / 100, y * h / 100) for x, y in line['points']])
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
        m = np.array([(np.interp(v, s, pts[:, 0]), np.interp(v, s, pts[:, 1])) for v in np.arange(0, s[-1], 4)])
        for i in range(4, len(m) - 4):
            a, c = m[i] - m[i - 4], m[i + 4] - m[i]
            if a @ c < 0.2 * np.hypot(*a) * np.hypot(*c):
                print('KINK', panel, line['name'], tuple(int(v * k) for v in m[i]))
        off = [far[min(h - 1, int(y)), min(w - 1, int(x))] > NEAR for x, y in m]
        i = 0
        while i < len(off):
            j = i
            while j < len(off) and off[j]:
                j += 1
            if 4 * (j - i) >= LONG:
                print('OFF ', panel, line['name'], f'{4 * (j - i)} px:', *(tuple(int(v * k) for v in m[q]) for q in (i, j - 1)))
            i = max(j, i + 1)
data = os.path.join(P.REPO, 'src/data/resorts/mount-bohemia/panels')
for panel, _title in resort.PANELS:
    for t, v in json.load(open(os.path.join(data, panel, 'trailPaths.json')))['trails'].items():
        if 'label' not in v and not any(len(s) > 1 for s in v['segments']):
            print('EMPTY', panel, t)
rated = {}
for rows in names.READING.values():
    for nm, r, _l in rows:
        if rated.setdefault(nm, r) != r:
            print('RATING differs between panels:', nm, r, rated[nm])
osm = os.path.join(P.ROOT, 'osm.json')
if os.path.exists(osm):
    def key(t):
        return re.sub(r'[^a-z0-9]', '', t.lower())
    LEVEL = {'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert', 'freeride': 'expert'}
    there = {}
    for e in json.load(open(osm))['elements']:
        if e['tags'].get('name') and 'aerialway' not in e['tags']:
            nm = e['tags']['name']
            there.setdefault(key(resort.ELSEWHERE.get(nm, nm)), (nm, set()))[1].add(LEVEL.get(e['tags'].get('piste:difficulty')))
    here = {key(nm): nm for nm in rated}
    print('OSM  only there:', ', '.join(sorted(there[x][0] for x in there.keys() - here.keys())))
    print('     only here:', ', '.join(sorted(here[x] for x in here.keys() - there.keys())))
    for x in sorted(there.keys() & here.keys()):
        mine = rated[here[x]].replace('extreme', 'expert')
        if there[x][1] != {mine}:
            print('OSM ', here[x], f'{"/".join(sorted(map(str, there[x][1])))} there, {rated[here[x]]} on the map')
