"""Keystone's named difficulty symbols in map px, for tools/trailmap/symbol_audit.py: names.json's symbols (PDF
points, each with the label it belongs to) -> $KEYSTONE_WORK/named_syms.json [{name, t, c, r}].

    python3 tools/trailmap/resorts/keystone/checks/named_syms.py
    python3 tools/trailmap/symbol_audit.py --symbols work/keystone/named_syms.json \\
        --paths src/data/resorts/keystone/trailPaths.json --trails src/data/resorts/keystone/trails.ts \\
        --image work/keystone/map.png --out work/keystone/symaudit --mode off   # then ends, diamonds
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from common import X0, Y0, work  # noqa: E402
from decisions import REPORT_NAMES  # noqa: E402

S = 2.8  # map px per PDF pt


def shown(n):
    n = n.replace('’', "'")
    return REPORT_NAMES.get(n, n)


out = [{'name': shown(s['label']), 't': s['t'], 'c': [round((s['c'][0] - X0) * S, 1), round((s['c'][1] - Y0) * S, 1)],
        'r': round(s.get('s', 7) * S / 2, 1)} for s in json.load(open(work('names.json')))['syms'] if s.get('label')]
json.dump(out, open(work('named_syms.json'), 'w'), indent=1)
print(len(out), 'named symbols')
