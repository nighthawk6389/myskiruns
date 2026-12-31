"""Castle Mountain: check the reading and the routed lines, after prepare.py.

    python3 tools/trailmap/resorts/castle-mountain/check_lines.py

OFF     a routed stretch (not a name's, not across a None) with no ink of the run's colour within 3 px: under a lift
        or another run's name, or a wrong route.
KINK    a line turning back on itself within a few px: two points read out of order, or one moved onto a neighbour.
PDF     The Chutes' 2023 edition is a PDF of the same photograph with its lines as strokes and its names as text (skimap.org
        map 28029, as work/castle-mountain/chutes_2023.pdf): how far each routed line (its names' gaps left out) is from
        the strokes. The dimmed runs across the ridge (Giddy Up, Mountainside Road, Maverick, Bear's Paw, Stagecoach
        Alley) aren't in that edition. AFFINE places the PDF's points on the photograph (register_pages.py: 1,005
        matches, 0.4 px).
EMPTY   a run of the built data (trailPaths.json) with neither a line nor a marker.
OSM     OpenStreetMap's runs (work/castle-mountain/osm.json: osm_check.py fetch castle-mountain --bbox
        49.28,-114.46,49.36,-114.36) against names.py: names only there or only here, other ratings.
Places in px of the panel's photograph, as in names.py. Look at each on a crop.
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

AFFINE = (4.5833078, 0.0003708, -612.1896, 0.0001870, 4.5829429, -310.1270)  # x = a x + b y + c, y = d x + e y + f
INKED = 45  # colour distance from the ink up to which a pixel counts as its line


def pdf_strokes(w, h):
    """How far each pixel of The Chutes' photograph is from the 2023 PDF's strokes."""
    pdf = os.path.join(P.ROOT, 'chutes_2023.pdf')
    if not os.path.exists(pdf):
        return None
    import pymupdf
    page = pymupdf.open(pdf)[0]
    a, b, c, d, e, f = AFFINE
    ink = np.full((h, w), 255, np.uint8)
    for g in page.get_drawings():
        if g['type'] != 's' or not g['items']:
            continue
        for it in g['items']:
            q = [it[1], it[2]] if it[0] == 'l' else [it[k] for k in range(1, 5)] if it[0] == 'c' else []
            if len(q) == 4:
                t = np.linspace(0, 1, 24)[:, None]
                B = np.array(q)
                q = (1 - t) ** 3 * B[0] + 3 * t * (1 - t) ** 2 * B[1] + 3 * t * t * (1 - t) * B[2] + t ** 3 * B[3]
            if len(q):
                q = np.array([(a * x + b * y + c, d * x + e * y + f) for x, y in q])
                cv2.polylines(ink, [np.round(q).astype(np.int32)], False, 0, 1)
    return cv2.distanceTransform(ink, cv2.DIST_L2, 5)


def plain(A, inks):
    """Each pixel's colour distance from the ink, unblurred."""
    return np.min([np.abs(A.astype(np.int16) - ink).max(axis=2) for ink in inks], axis=0)


for panel in resort.PHOTO:
    W = os.path.join(P.ROOT, panel)
    R = P.Router(os.path.join(W, 'map.png'), 'vail')
    h, w = R.A.shape[:2]
    far = {c: cv2.distanceTransform((plain(R.A, ink) > INKED).astype(np.uint8), cv2.DIST_L2, 5) for c, ink in P.INK.items()}
    strokes = pdf_strokes(w, h) if panel == 'chutes' else None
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
                    ends = [ln[j] for j in (i - 1, i + 1) if p is None]
                    ends = [q if isinstance(q, tuple) else q[-1 if e == 0 else 0] for e, q in enumerate(ends)]
                    cv2.polylines(straight, [np.array(p or ends, np.int32)], False, 1, 9)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
            t = np.arange(0, s[-1], 2)
            q = [(min(w - 1, round(x)), round(y)) for x, y in zip(np.interp(t, s, pts[:, 0]), np.interp(t, s, pts[:, 1]))]
            m = np.array([(np.interp(v, s, pts[:, 0]), np.interp(v, s, pts[:, 1])) for v in np.arange(0, s[-1], 2)])
            for i in range(3, len(m) - 3):
                a, b = m[i] - m[i - 3], m[i + 3] - m[i]
                if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                    print('KINK', panel, nm, tuple(int(v) for v in m[i]))
            if strokes is not None:
                v = np.array([strokes[min(h - 1, y), x] for x, y in q if not straight[min(h - 1, y), x]])
                if len(v):
                    print(f'PDF   {nm}: {np.median(v):.1f} px from the 2023 strokes, {100 * np.mean(v <= 4):.0f}% within 4')
            bad = [(x, y) for x, y in q if far['red' if nm in names.RED else P.CLS[rating]][min(h - 1, y), x] > 3 and not straight[min(h - 1, y), x]]
            if bad:
                print('OFF', panel, nm, f'{2 * len(bad)} px:', bad[0], bad[-1])
data = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../src/data/resorts/castle-mountain/panels')
for panel in resort.PHOTO:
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
