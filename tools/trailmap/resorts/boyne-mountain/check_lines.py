"""Boyne Mountain: check the built overlays (trailPaths.json) against the picture's ink, and the ratings, after regen.sh.

    python3 tools/trailmap/resorts/boyne-mountain/check_lines.py

OFF     a stretch of an overlay of more than 16 px with no ink of its run's colour within 2 px: shorter ones are a light's yellow disc on
        the line, or a lift over it. The terrain parks' are left out (hatched strips).
LEFT    a shape in a run's green or blue that no overlay comes within 12 px of: a line, name or symbol the reading misses.
RATING  a run rated otherwise by OpenStreetMap (work/boyne-mountain/osm.json: tools/trailmap/osm_check.py fetch), where it has the name.
"""
import collections
import json
import os
import re

import cv2
import numpy as np
from PIL import Image

import names
import prepare as P

DATA = os.path.join(P.REPO, 'src/data/resorts/boyne-mountain')
RATED = {'novice': 'green', 'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'double-black'}
OSM = {'Boyne Land': 'Boyneland', "Campbell's Alley Park": "Campbell's Alley Terrain Park", "Griece's Way": "Grice's Way",
       'Crazy Moustache': 'Crazy Mustache', 'Shop ski': 'Skop Ski', "Zippee's": "Zippie's", "To Disciple's Ridge": 'To Disciples Ridge',
       'Ski/Border Cross Course': 'Chmielew-ski Skier/Boarder Cross Course', 'Center McClouth': 'Center McLouth',
       'North McClouth': 'North McLouth', 'South McClouth': 'South McLouth', 'In the Woods': 'In To The Woods'}


def plain(nm):
    return re.sub(r'[^a-z0-9]+', '', nm.lower())


def dense(q):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(q, float), axis=0).T))]
    t = np.arange(0, s[-1] + 0.5, 1.0)
    return np.c_[np.interp(t, s, [p[0] for p in q]), np.interp(t, s, [p[1] for p in q])]


im = np.asarray(Image.open(os.path.join(P.W, 'map.png')).convert('RGB')).astype(float)
h, w = im.shape[:2]
ink = {c: np.linalg.norm(im - np.array(rgb), axis=2) < 60 for c, rgb in {**P.INK, 'black': (3, 4, 4)}.items()}
far = {c: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) for c, m in ink.items()}
text = open(os.path.join(DATA, 'trails.ts')).read()
trails = {m[1]: (m[2] or m[3], m[4]) for m in re.finditer(r"id: '([^']+)', name: (?:\"([^\"]+)\"|'([^']+)'), difficulty: '([^']+)'", text)}
paths = json.load(open(os.path.join(DATA, 'trailPaths.json')))['trails']
cover = np.zeros((h, w), np.uint8)
n = 0
for tid, (nm, rating) in trails.items():
    for s in paths[tid]['segments']:
        q = [(x * w / 100, y * h / 100) for x, y in s]
        cv2.polylines(cover, [np.array(q).round().astype(np.int32)], False, 1, 25)
        if nm in names.PARKS:
            continue
        pts = dense(q)
        d = far['black' if 'black' in rating else rating]
        bad = np.array([d[min(h - 1, int(y)), min(w - 1, int(x))] > 2 for x, y in pts])
        n += len(pts)
        edge = np.flatnonzero(np.diff(np.r_[0, bad, 0]))
        for a, b in zip(edge[::2], edge[1::2]):
            if b - a > 16:
                print(f'OFF {nm}: {b - a} px from {pts[a].round().astype(int).tolist()} to {pts[b - 1].round().astype(int).tolist()}')
for c in ('green', 'blue'):
    close = np.linalg.norm(im - np.array(P.INK[c]), axis=2) < 30  # (the trees' shadows are a near blue)
    k, lab, stats, _c = cv2.connectedComponentsWithStats(close.astype(np.uint8))
    seen = np.unique(lab[cover > 0])
    for i in set(range(1, k)) - set(seen.tolist()):
        x, y, bw, bh, size = stats[i]
        if size > 100:
            print(f'LEFT {c}: {size} px at {x},{y}, {bw} x {bh}')
mine = {plain(nm): r for nm, r in trails.values()}
osm = json.load(open(os.path.join(P.W, 'osm.json')))
for e in osm.get('elements', osm):
    t = e.get('tags', {})
    nm, r = t.get('name'), RATED.get(t.get('piste:difficulty'))
    if t.get('piste:type') == 'downhill' and nm and mine.get(plain(OSM.get(nm, nm))) != r:
        print('RATING', nm, r, '- on the map:', mine.get(plain(OSM.get(nm, nm))))
print(f'{n} px of overlay looked at;', dict(collections.Counter(r for _n, r in trails.values())))
