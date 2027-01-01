"""Mt. Rose: check the reading and its lines, after regen.sh.

    python3 tools/trailmap/resorts/mt-rose/check_lines.py

KINK    a line turning back on itself within a few pt: two strokes joined at the wrong ends, or two points read out of order.
CROSS   two runs without a drawn line that cross or lie within 3 pt of each other for a while: one of them read down the other's slope.
EMPTY   a run a panel names with neither a line nor a marker in the built data (trailPaths.json).
RATING  a run rated otherwise on another panel.
OSM     OpenStreetMap's runs (work/mt-rose/osm.json: osm_check.py fetch mt-rose --bbox 39.285,-119.925,39.345,-119.855) against names.py.
        Sky Tavern's, a hill of its own across the road, lie in the same box: SKY_TAVERN.
Places in pt of each panel's page, as in names.py. Look at each on a crop.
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
W = os.path.abspath(os.environ.get('MT_ROSE_WORK', os.path.join(REPO, 'work/mt-rose')))
LEVEL = {'easy': {'green'}, 'intermediate': {'blue'}, 'advanced': {'black', 'glade', 'park'}, 'expert': {'expert'}}
SKY_TAVERN = {"Barry's Cornice", '9 Lives', 'Pieces of Eight', '7th Heaven', 'Olsen Cutoff', 'Lower Cascade', 'Schoolyard', 'Creekside',
              "Rich's Run", 'Hertz Trail', 'Chicken Chute', 'Four Fun', '4 of a Kind', 'High Five', '5 Bowl', 'Flat Pine', '5 Trees',
              'Upper Cascade', 'Cascade', '10 G'}


def key(n):
    return re.sub('[^a-z0-9]', '', n.lower())


rated = {}
for panel, title in R.PANELS:
    paths = json.load(open(os.path.join(REPO, 'src/data/resorts/mt-rose/panels', panel, 'trailPaths.json')))['trails']
    at, lines, (x0, y0, x1, y1) = {}, 0, R.CLIPS[panel]
    for nm, rating, runs in names.READING[panel]:
        if rated.setdefault(nm, rating) != rating:
            print('RATING', panel, nm, rating, 'not', rated[nm])
        v = paths.get(re.sub(r'[^a-z0-9]+', '-', nm.lower().replace("'", '')), {'segments': []})
        if 'label' not in v and not any(len(s) > 1 for s in v['segments']):
            print('EMPTY', panel, nm)
        for seg in v['segments']:
            p = np.array(seg) / 100 * (x1 - x0, y1 - y0) + (x0, y0)
            s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
            m = np.array([(np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])) for t in np.arange(0, s[-1], 3)])
            lines += 1
            if any(isinstance(line[0], list) for line in runs):
                at[nm] = np.vstack([at[nm], m]) if nm in at else m
            for i in range(3, len(m) - 3):
                a, b = m[i] - m[i - 3], m[i + 3] - m[i]
                if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                    print('KINK', panel, nm, tuple(int(c) for c in m[i]))
    print(f'{panel}: {len(names.READING[panel])} runs, {lines} lines, {sum("label" in v for v in paths.values())} markers')
    for a in at:
        for b in at:
            if a < b:
                near = np.hypot(*(at[a][:, None] - at[b][None]).transpose(2, 0, 1)).min(axis=1) < 3
                if near.sum() > 2:
                    print('CROSS', panel, a, b, f'{3 * near.sum()} pt from', tuple(int(c) for c in at[a][near][0]))
print(len(rated), 'runs')
osm = os.path.join(W, 'osm.json')
if os.path.exists(osm):
    tags = [e.get('tags', {}) for e in json.load(open(osm))['elements']]
    there = {key(t['name']): t for t in tags if t.get('piste:type') and t.get('name') and t['name'] not in SKY_TAVERN}
    here = {key(n): n for n in rated}
    print('OSM', len(there), 'names; only there', sorted(there[k]['name'] for k in there.keys() - here.keys()),
          '; only on the maps', sorted(here[k] for k in here.keys() - there.keys()))
    for k in sorted(there.keys() & here.keys()):
        level = there[k].get('piste:difficulty')
        if rated[here[k]] not in LEVEL.get(level, ()):
            print('OSM rates', here[k], level, '; the map', rated[here[k]])
