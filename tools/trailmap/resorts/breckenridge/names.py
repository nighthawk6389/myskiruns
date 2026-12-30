"""Breckenridge: the printed trail names, each symbol attached to the name it sits beside (before the first
character, after the last, or under a two-line name).

    python3 tools/trailmap/resorts/breckenridge/names.py      # regen.sh runs it

The 2026-27 PDF draws its names as outlines, with no text to read, but it is last season's map with a few places
redrawn, on the same page: every name stands where the 2025-26 PDF's text put it (tools/trailmap/editions_diff.py;
the changed places read on crops), so the names are that text, kept in names_2025-26.json, with this season's changes
below. Reads it and work/symbols.json (symbols.py). Writes work/names.json: {labels: [{text, cls, pts, lines, c, seq,
syms}], syms: [symbol + the label it belongs to]}, in PDF points.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import HERE, work  # noqa: E402
S = json.load(open(work('symbols.json')))
GONE = {'Toyota Banked Slalom'}  # its course is off the map, and Park Lane's line runs on through it
MOVED = {'Park Lane': (18.5, 15.6)}  # printed further down its line, PDF points
labs = []
for text, cls, lines, seq in json.load(open(os.path.join(HERE, 'names_2025-26.json')))['names']:
    if text in GONE:
        continue
    dx, dy = MOVED.get(text, (0, 0))
    lines = [[[round(x + dx, 1), round(y + dy, 1)] for x, y in l] for l in lines]
    pts = [q for l in lines for q in l]
    labs.append({'text': text, 'cls': cls, 'pts': pts, 'lines': lines, 'seq': seq,
                 'c': [round(sum(q[k] for q in pts) / len(pts), 1) for k in (0, 1)]})
# a "symbol" on a name's character is that letter's outline (an o, an l)
S = [s for s in S if not any(math.dist(s['c'], q) < 2 for o in labs for q in o['pts'])]


def gap_to(o, q):
    """How far symbol centre q sits before a line's first char or after its last, along that line (None if off it);
    a two-line name's symbol may also sit under its last line."""
    best = None
    for pts in o['lines']:
        if len(pts) < 2:
            continue
        a, b = pts[0], pts[-1]
        Ln = math.dist(a, b); u = ((b[0] - a[0]) / Ln, (b[1] - a[1]) / Ln)
        v = (q[0] - a[0], q[1] - a[1]); along = v[0] * u[0] + v[1] * u[1]; perp = abs(v[0] * u[1] - v[1] * u[0])
        g = None
        if perp < 4.5 and -12 < along < 0: g = -along
        elif perp < 4.5 and Ln < along < Ln + 12: g = along - Ln
        elif 3 < (v[0] * u[1] - v[1] * u[0]) * -1 < 11 and -3 < along < Ln + 3 and pts is o['lines'][-1]:
            g = 6  # under the name (bowls: the symbol on its own line below)
        if g is not None and (best is None or g < best):
            best = g
    return best


for o in labs:
    o['syms'] = []
for s in S:
    cands = sorted((g, k) for k, o in enumerate(labs) if (g := gap_to(o, s['c'])) is not None)
    if cands:
        labs[cands[0][1]]['syms'].append(s['t']); s['label'] = labs[cands[0][1]]['text']
    else:
        s['label'] = None
json.dump({'labels': labs, 'syms': S}, open(work('names.json'), 'w'), indent=0)
print(len(labs), 'labels,', len({o['text'] for o in labs}), 'names')
print('symbols with no label:', [(s['t'], [round(v) for v in s['c']]) for s in S if not s['label']])
print('labels with 2+ symbols:', [(o['text'], o['syms']) for o in labs if len(o['syms']) > 1])
print('labels with no symbol:', [(o['text'], o['cls']) for o in labs if not o['syms']])
