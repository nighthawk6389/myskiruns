"""Greek Peak: check the reading and its lines, after regen.sh.

    python3 tools/trailmap/resorts/greek-peak/check_lines.py

KINK    a line turning back on itself within a few px: two points read out of order. The winding paths (names.C) do turn so, and are
        left out: look at those on crops.
EMPTY   a run of the built data (trailPaths.json) with neither a line nor a marker.
OSM     OpenStreetMap's runs (work/greek-peak/osm.json: osm_check.py fetch greek-peak --bbox
        42.485,-76.18,42.52,-76.13) against names.py: names only there or only here, other ratings.
Places in px of the app's image, as in names.py. Look at each on a crop.
"""
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import names  # noqa: E402

REPO = os.path.join(HERE, '../../../..')
W = os.path.abspath(os.environ.get('GREEK_PEAK_WORK', os.path.join(REPO, 'work/greek-peak')))
w, h = 2166, 820
winding = {re.sub('[^a-z]', '', n.lower()) for runs in names.READING.values() for n, (_r, lines) in runs.items()
           if any(k == 'curve' for k, _p in lines)}
paths = json.load(open(os.path.join(REPO, 'src/data/resorts/greek-peak/trailPaths.json')))['trails']
for k, v in paths.items():
    if 'label' not in v and not any(len(s) > 1 for s in v['segments']):
        print('EMPTY', k)
    for seg in [] if k.replace('-', '') in winding else v['segments']:
        p = np.array(seg) * (w / 100, h / 100)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        m = np.array([(np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])) for t in np.arange(0, s[-1], 4)])
        for i in range(3, len(m) - 3):
            a, b = m[i] - m[i - 3], m[i + 3] - m[i]
            if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                print('KINK', k, tuple(int(c) for c in m[i]))
osm = os.path.join(W, 'osm.json')
if os.path.exists(osm):
    def key(n):
        return re.sub('[^a-z]', '', n.lower().replace('trail', ''))
    rank = {'novice': 'green', 'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert'}
    there = {}
    for e in json.load(open(osm))['elements']:
        t = e.get('tags', {})
        if t.get('piste:type') and t.get('name'):
            there.setdefault(key(t['name']), (t['name'], set()))[1].add(rank.get(t.get('piste:difficulty')))
    here = {key(n): (n, r) for runs in names.READING.values() for n, (r, _l) in runs.items()}
    print('OSM only:', sorted(n for k, (n, _r) in there.items() if k not in here))
    print('map only:', sorted(n for k, (n, _r) in here.items() if k not in there))
    for k, (n, r) in sorted(here.items()):
        if k in there and r not in there[k][1]:
            print('OSM rates', n, there[k][1], 'the map', r)
