"""Dodge Ridge: check the reading and its lines, after regen.sh.

    python3 tools/trailmap/resorts/dodge-ridge/check_lines.py

KINK    a line turning back on itself within a few px: two points read out of order.
EMPTY   a run of the built data (trailPaths.json) with neither a line nor a marker.
LIST    the resort's own trail list (report.json) against names.py: names only there or only here, other ratings.
OSM     OpenStreetMap's runs (work/dodge-ridge/osm.json: osm_check.py fetch dodge-ridge --bbox 38.160,-119.985,38.205,-119.910), likewise.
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
import resort as R  # noqa: E402

REPO = os.path.join(HERE, '../../../..')
W = os.path.abspath(os.environ.get('DODGE_RIDGE_WORK', os.path.join(REPO, 'work/dodge-ridge')))
w, h = R.IMAGE
paths = json.load(open(os.path.join(REPO, 'src/data/resorts/dodge-ridge/trailPaths.json')))['trails']
for k, v in paths.items():
    if 'label' not in v and not any(len(s) > 1 for s in v['segments']):
        print('EMPTY', k)
    for seg in v['segments']:
        p = np.array(seg) * (w / 100, h / 100)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        m = np.array([(np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])) for t in np.arange(0, s[-1], 4)])
        for i in range(3, len(m) - 3):
            a, b = m[i] - m[i - 3], m[i + 3] - m[i]
            if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                print('KINK', k, tuple(int(c) for c in m[i]))


def key(n):
    return re.sub('[^a-z]', '', n.lower())


def compare(what, there):
    """there: [(name, rating), ...], a name once for each of its ratings"""
    far = {}
    for n, r in there:
        far.setdefault(key(n), (n, set()))[1].add(r)
    print(f'{what}: {len(far)} names; only there:', sorted(n for k, (n, _r) in far.items() if k not in here),
          '; only on the map:', sorted(n for k, (n, _r) in here.items() if k not in far))
    for k, (n, r) in sorted(here.items()):
        if k in far and far[k][1] != {r}:
            print(f'{what} rates', n, sorted(map(str, far[k][1])), 'the map', r)


here = {key(n): (n, r) for runs in names.READING.values() for n, (r, _l) in runs.items()}
compare('LIST', [(n, 'expert' if r == 'double_black' else r) for n, r in json.load(open(os.path.join(HERE, 'report.json')))['trails']])
osm = os.path.join(W, 'osm.json')
if os.path.exists(osm):
    rank = {'novice': 'green', 'easy': 'green', 'intermediate': 'blue', 'advanced': 'black', 'expert': 'expert'}
    tags = [e.get('tags', {}) for e in json.load(open(osm))['elements']]
    compare('OSM', [(t['name'], rank.get(t.get('piste:difficulty'))) for t in tags if t.get('piste:type') and t.get('name')])
