"""Mont Orford: check the reading and its lines, after regen.sh.

    python3 tools/trailmap/resorts/mont-orford/check_lines.py

KINK    a line turning back on itself within a few pt: two strokes joined at the wrong ends, or through another run's name.
OFF     a number printed in white some way off its run's line: most stand beside it, a lift's number may be near by chance.
EMPTY   a run of the built data (trailPaths.json) with neither a line nor a marker.
LIST    the resort's own list (report.json) against names.py by number: numbers only there or only here, other names, areas or ratings.
OSM     OpenStreetMap's runs (work/mont-orford/osm.json: osm_check.py fetch mont-orford --bbox 45.285,-72.275,45.335,-72.185).
Places in pt of the 2021-22 page, as in names.py. Look at each on a crop.
"""
import json
import math
import os
import re
import sys
import unicodedata

import numpy as np
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import names  # noqa: E402
import resort as R  # noqa: E402

REPO = os.path.join(HERE, '../../../..')
W = os.path.abspath(os.environ.get('MONT_ORFORD_WORK', os.path.join(REPO, 'work/mont-orford')))


def plain(n):
    return ''.join(c for c in unicodedata.normalize('NFD', n) if unicodedata.category(c) != 'Mn').lower()


def key(n):
    return re.sub('[^a-z0-9]', '', re.sub(r"^(la |le |les |l')", '', plain(n)))


paths = json.load(open(os.path.join(REPO, 'src/data/resorts/mont-orford/trailPaths.json')))['trails']
at, count = {}, 0
for nm in R.NAMES:
    v = paths[re.sub(r'[^a-z0-9]+', '-', plain(nm).replace("'", '')).strip('-')]
    at[nm] = []
    if 'label' not in v and not any(len(s) > 1 for s in v['segments']):
        print('EMPTY', nm)
    for seg in v['segments']:
        p = np.array(seg) * (R.CLIP[2] / 100, R.CLIP[3] / 100)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        m = np.array([(np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])) for t in np.arange(0, s[-1], 1.5)])
        at[nm] += m.tolist()
        count += 1
        for i in range(3, len(m) - 3):
            a, b = m[i] - m[i - 3], m[i + 3] - m[i]
            if a @ b < 0.35 * np.hypot(*a) * np.hypot(*b):
                print('KINK', nm, tuple(int(c) for c in m[i]))
print(f'{count} lines, {sum("label" in v for v in paths.values())} markers')

of = {no: nm for nm, (no, _r, _l) in R.RUNS.items() if no}
seen = set()
for w in pymupdf.open(os.path.join(W, 'map_2021-22.pdf'))[0].get_text('dict')['blocks']:
    for s in (s for ln in w.get('lines', []) for s in ln['spans'] if s['color'] == 0xffffff and s['text'].strip().isdigit()):
        x, y = (s['bbox'][0] + s['bbox'][2]) / 2, (s['bbox'][1] + s['bbox'][3]) / 2
        no = int(s['text'])
        if no not in of or y > 560:
            continue
        d = min(math.dist((x, y), q) for q in at[of[no]])
        if d < 30:
            seen.add(no)
        if 4 < d < 30:
            print('OFF', no, of[no], (round(x), round(y)), f'{d:.0f} pt from its line')
print('OFF: numbers with no symbol near their line:', sorted(set(of) - seen))

there = {no: (nm, a, r) for nm, no, a, r, _k in R.REPORT if no}
parks = [nm for nm, no, *_ in R.REPORT if not no]
print('LIST', len(there), 'numbers, parks', parks, '; only there', sorted(set(there) - set(of)), '; only on the map', sorted(set(of) - set(there)))
for no, nm in sorted(of.items()):
    (n, a, r), here = there[no], R.RUNS[nm][1]
    if plain(n) != plain(nm):
        print('LIST spells', no, n, '; the map', nm)
    if r != here:
        print('LIST rates', no, nm, r, '; the map', here)
    if key(a).replace('mont', '') != key(R.AREA_OF[nm]).replace('mont', ''):
        print('LIST puts', no, nm, 'in', a)
osm = os.path.join(W, 'osm.json')
if os.path.exists(osm):
    tags = [e.get('tags', {}) for e in json.load(open(osm))['elements']]
    far, mine = {key(t['name']): t['name'] for t in tags if t.get('piste:type') and t.get('name')}, {key(n): n for n in R.NAMES}
    print('OSM', len(far), 'names; only there', sorted(far[k] for k in set(far) - set(mine)), '; only on the map', sorted(mine[k] for k in set(mine) - set(far)))
