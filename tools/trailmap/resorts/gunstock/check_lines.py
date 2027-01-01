"""Gunstock: check the reading and the routed lines, after regen.sh.

    python3 tools/trailmap/resorts/gunstock/check_lines.py

OFF     a routed stretch (not a name's) with no ink of the line's colour within 2 px: under a lift or another run's name, or a wrong route.
KINK    a line turning back on itself within a few px: two points read out of order, or one moved onto a neighbour.
EMPTY   a run of the built data (trailPaths.json) without a line.
WEB     the web map's runs (web.json) against names.py: names only there or only here, other ratings; and FAR, a run whose web line strays
        more than 16 px from ours (most of it beside ours: the web map's lines are rough).
OSM     names and ratings for OpenStreetMap's runs (work/gunstock/osm.json: osm_check.py fetch gunstock --bbox 43.525,-71.385,43.552,-71.345).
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
import web_map  # noqa: E402

INKED = 70  # colour distance from the ink up to which a pixel counts as its line
A = np.asarray(Image.open(P.image()).convert('RGB')).astype(np.float32)
h, w = A.shape[:2]
far = {c: cv2.distanceTransform((np.abs(A - ink).max(2) > INKED).astype(np.uint8), cv2.DIST_L2, 5) for c, ink in P.INK.items()}
lines = iter(json.load(open(os.path.join(P.W, 'pieces.json')))['polylines'])
on_web = {r['name']: P.on_print(web_map.points(r)) for r in web_map.kept()}


def along(pts, step):
    """The polyline's points every step px."""
    pts = np.array(pts, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    return np.array([(np.interp(v, s, pts[:, 0]), np.interp(v, s, pts[:, 1])) for v in np.arange(0, s[-1], step)])


for nm, rating, runs, *colour in (r for rows in names.READING.values() for r in rows):
    for ln in runs:
        line = next(lines)
        assert line['name'] == nm, (line['name'], nm)
        m = along([(x * w / 100, y * h / 100) for x, y in line['points']], 2)
        for i in range(3, len(m) - 3):
            a, b = m[i] - m[i - 3], m[i + 3] - m[i]
            if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                print('KINK', nm, tuple(int(v) for v in m[i] + (P.X0, P.Y0)))
        q = along(on_web[resort.SPELT.get(nm, nm)], 4) - (P.X0, P.Y0)
        gap = np.hypot(*(q[:, None] - m[None]).transpose(2, 0, 1)).min(1)
        if gap.max() > 16:
            print('FAR ', nm, f'{gap.max():.0f} px at', tuple(int(v) for v in q[gap.argmax()] + (P.X0, P.Y0)), f'{(gap > 16).mean():.0%} of its web line')
        if isinstance(ln, dict):
            continue
        straight = np.zeros((h, w), np.uint8)  # the names and gaps, joined straight
        for i, p in enumerate(ln):
            if isinstance(p, list):
                ends = [ln[j] for j in (i - 1, i + 1) if 0 <= j < len(ln)]
                ends = [q if isinstance(q, tuple) else q[-1 if e == 0 else 0] for e, q in enumerate(ends)]
                q = np.array(P.on_image(ends[:1] * (i > 0) + list(p) + ends[-1:]))
                cv2.polylines(straight, [q.astype(np.int32)], False, 1, 9)
        q = [(min(w - 1, round(x)), min(h - 1, round(y))) for x, y in m]
        ink = colour[0] if colour else P.CLS[rating]
        bad = [(x + P.X0, y + P.Y0) for x, y in q if far[ink][y, x] > 2 and not straight[y, x]]
        if bad:
            print('OFF ', nm, f'{2 * len(bad)} px:', bad[0], bad[-1])
built = os.path.join(HERE, '../../../../src/data/resorts/gunstock/trailPaths.json')
for k, v in json.load(open(built))['trails'].items():
    if not any(len(seg) > 1 for seg in v['segments']):
        print('EMPTY', k)


def key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


def compare(title, there, spelt):
    """there: {name: rating}. spelt: {a name of the map: the name there}."""
    here = {key(spelt.get(r[0], r[0])): (r[0], r[1]) for rows in names.READING.values() for r in rows}
    there = {key(n): (n, c) for n, c in there.items()}
    print(title, 'only:', sorted(there[k][0] for k in set(there) - set(here)), '; map only:', sorted(here[k][0] for k in set(here) - set(there)))
    for k in sorted(set(here) & set(there)):
        if there[k][1] and here[k][1] not in there[k][1]:
            print(f'  {title} rates {here[k][0]} {there[k][1]}, the map {here[k][1]}')


compare('WEB', {r['name']: {'easiest': ['green'], 'more-difficult': ['blue'], 'most-difficult': ['black'], 'expert-only': ['expert']}.get(r['class'])
                for r in web_map.kept()}, resort.SPELT)
osm = os.path.join(P.W, 'osm.json')
if os.path.exists(osm):
    there = {}
    for t in (e.get('tags', {}) for e in json.load(open(osm))['elements']):
        if 'piste:type' in t and 'name' in t:
            c = {'novice': 'green', 'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert'}.get(t.get('piste:difficulty'))
            there.setdefault(t['name'], []).append(c)
    compare('OSM', there, {})
