"""Mont-Sainte-Anne: each line's name against everything the map prints on it, beside pdf_resort.py's own matching:
- the letters: a name most of whose letters lie on one line, or in its gap, names that line;
- the symbols: one that sits on a line has the colour of that line and the name its trail has;
- the trees: a glade's sign sits on the line of a run in resort.GLADES, and every one of these has a sign;
- the colours: a line's own against its run's rating (La Crête and La Montmorency turn blue on their way down).

    python3 tools/trailmap/resorts/mont-sainte-anne/check_lines.py [-v]     # after a build of the panels
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../..')]
import resort as TOP  # noqa: E402
from pdf_resort import Resort, line_dist  # noqa: E402

COLOUR = {'circle': 'green', 'square': 'blue', 'diamond': 'black', 'double-diamond': 'black'}
treed = set()
for panel, _name in TOP.PANELS:
    r = Resort(f'mont-sainte-anne/{panel}')
    P = [{**p, 'pt': r.pts_of(p)} for p in r.load('pieces_cut.json')['polylines']]
    assign = {int(k): v[0] for k, v in r.load('assign.json')['assign'].items()}
    S, (x0, y0) = r.R.SCALE, r.R.CLIP[:2]
    lines = P[:len(r.load('pieces.json')['polylines'])]  # (the rest: stretches along names)

    def px(q):
        return [(q[0] - x0) * S, (q[1] - y0) * S]
    printed = r.load('printed.json')
    off, bad, colour, letters = [], [], [], 0
    for lab in printed['labels']:
        if lab.get('two_line'):
            continue
        pts, best = [px(q) for q in lab['pts']], []
        for p in lines:
            best.append((sum(line_dist(q, p['pt']) < 2.2 * S for q in pts), -p['id']))
        n, i = max(best)
        if n < len(pts) / 2:
            off.append(f"{lab['text']} {[round(v) for v in px(lab['c'])]}")
        else:
            letters += 1
            if assign.get(-i) != lab['text']:
                bad.append(('letters', lab['text'], 'on', assign.get(-i), [round(v) for v in px(lab['c'])]))
        if '-v' in sys.argv:
            print(f"    {lab['text']}: {n}/{len(pts)} letters on {-i} ({assign.get(-i)})")
    for s in printed['symbols']:
        q = px(s['c'])
        d, i = min((line_dist(q, p['pt']), p['id']) for p in lines)
        p = next(p for p in lines if p['id'] == i)
        if d > 4 * S:
            off.append(f"a {s['t']} {[round(v) for v in q]}")
        elif p['cls'] != COLOUR[s['t']]:
            colour.append((s['t'], 'on', assign.get(i), p['cls'], [round(v) for v in q]))
        if '-v' in sys.argv:
            print(f"    {s['t']} {[round(v) for v in q]} on {i} ({assign.get(i)}), {d / S:.1f} pt")
    on_glade, others = set(), 0
    for q in r.load('signs.json'):
        d, i = min((line_dist(q, p['pt']), p['id']) for p in lines)
        if assign.get(i) in TOP.GLADES and d < 4 * S:
            on_glade.add(assign[i])
        else:
            others += 1
    treed |= on_glade
    print(f'{panel}: {letters} of {len(printed["labels"])} names lie on their line; disagreeing: {bad or "none"};')
    print(f'  printed off every line: {off or "none"};')
    print(f'  symbols of another colour than the line under them: {colour or "none"};')
    print(f'  {len(on_glade)} glades with a sign on their line, {others} signs on other runs (smileys, snowparks)')
print('glades with no tree on their line:', sorted(TOP.GLADES - treed) or 'none')
