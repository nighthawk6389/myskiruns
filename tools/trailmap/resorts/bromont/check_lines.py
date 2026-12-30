"""Bromont: each line's name against everything the map prints on it, beside pdf_resort.py's own matching:
- the numbers: one whose symbol sits on a line numbers that line;
- the pointers: a name's pointer ends on its line (or in its glade);
- the colours: a line's own colour against its run's rating in the key (Knowlton, Carmel and Los Angeles turn easier on
  their way down, by the map).

    python3 tools/trailmap/resorts/bromont/check_lines.py      # after a build of the three panels
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../..')]
import resort as TOP  # noqa: E402
from pdf_resort import Resort, line_dist  # noqa: E402

COLOUR = {'circle': 'green', 'square': 'blue', 'diamond': 'black', 'double-diamond': 'black'}
for panel, _name in TOP.PANELS:
    r = Resort(f'bromont/{panel}')
    P = [{**p, 'pt': r.pts_of(p)} for p in r.load('pieces_cut.json')['polylines']]
    assign = {int(k): v[0] for k, v in r.load('assign.json')['assign'].items()}
    S, bad, far, turned = r.R.SCALE, [], [], {}
    seen = set()
    for s in r.load('symbols.json'):
        if s['group'] in TOP.GLADES and s['group'] != 'Forêt des Cantons':
            continue
        d, i = min((line_dist(s['src'], p['pt']), p['id']) for p in P)
        seen.add(s['group'])
        if d > 14 * S:
            far.append((s['group'], [round(v) for v in s['src']], round(d)))
        elif assign.get(i) != s['group']:
            bad.append(('number', s['group'], 'on', assign.get(i), [round(v) for v in s['src']]))
    for q in r.load('pointers.json'):
        nm = TOP.RENAME.get(q['text'], q['text'])
        if nm in TOP.GLADES or nm not in TOP.NAMES:
            continue
        d, i = min((line_dist(q['at'], p['pt']), p['id']) for p in P)
        if d > 8 * S:
            far.append((nm + ' (pointer)', [round(v) for v in q['at']], round(d)))
        elif assign.get(i) != nm:
            bad.append(('pointer', nm, 'on', assign.get(i), [round(v) for v in q['at']]))
    for p in P:
        nm = assign.get(p['id'])
        if nm and p['cls'] not in ('orange', COLOUR[TOP.RATING[nm]]):
            turned.setdefault(nm, set()).add(p['cls'])
    print(f'{panel}: {len(seen)} numbered runs; disagreeing: {bad}; off every line: {far};')
    print('  in another colour than its rating:', {k: sorted(v) for k, v in turned.items()})
    print('  drawn, with no number on this panel:', sorted(set(assign.values()) - seen))
