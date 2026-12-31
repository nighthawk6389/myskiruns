"""Red River: the images of its three maps, their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Images: each PDF's page, drawn at resort.PAGE's scale.
- Lines: the page's strokes of the runs' width, each named by the name printed on it (names.py's NAMED, ALSO), cut where it turns
  into another run (CUTS) and at the page's edge; strokes of one run that meet are joined. A stroke with no name must be one
  of UNNAMED or lie on a named line (the backside's dashed line has three dashes drawn twice).
- The four names with no line: a stretch down the name (BY_NAME).

Writes, per panel, in $RED_RIVER_WORK/<panel> (default work/red-river/<panel>): map.png, pieces.json (each line with its run's name),
printed.json (a label where each name is printed, in the page's points).
"""
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import names  # noqa: E402
import resort  # noqa: E402
from join_names import along, away, cut, rounded  # noqa: E402

ROOT = os.path.abspath(os.environ.get('RED_RIVER_WORK', os.path.join(REPO, 'work/red-river')))
INK = {'green': (0.26, 0.64, 0.27), 'blue': (0.03, 0.53, 0.67), 'black': (0.1, 0.1, 0.1)}
NEAR = 12  # pt: a name's middle this near a line is printed on it (its letters stand up to 11 pt off; the next line is 20 and more)
MEET = 16  # pt: two strokes of a run that end this near each other are one line


def colour(c):
    k, d = min(((k, math.dist(v, c)) for k, v in INK.items()), key=lambda v: v[1])
    return k if d < 0.2 else None


def bezier(a, b, c, d, n=12):
    t = np.linspace(0, 1, n + 1)[:, None]
    a, b, c, d = (np.array(v) for v in (a, b, c, d))
    return [tuple(v) for v in ((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d).tolist()]


def strokes(page, widths):
    """The runs' strokes as [(colour, [(x, y), ...])], in the order they are drawn."""
    out = []
    for d in page.get_drawings():
        k = d['type'] in ('s', 'fs') and widths[0] <= (d['width'] or 0) <= widths[1] and colour(d['color'])
        if not k:
            continue
        lines = []
        for op, *v in d['items']:
            assert op in 'lc', f'a {op} in a run stroke'
            q = [tuple(p) for p in v] if op == 'l' else bezier(*map(tuple, v))
            if lines and math.dist(lines[-1][-1], q[0]) < 0.05:
                lines[-1] += q[1:]
            else:
                lines.append(q)
        out += [(k, p) for p in lines]
    return out


def in_page(p, box):
    """The part of a line on the page (each line leaves it at most once)."""
    x0, y0, x1, y1 = box
    q = [tuple(v) for v in rounded(p, 0.5)] if not all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in p) else p
    return [(x, y) for x, y in q if x0 <= x <= x1 and y0 <= y <= y1]


def joined(parts):
    """The strokes of one run, those whose ends meet as one line, cut halfway where they overlap."""
    parts = [list(p) for p in parts]
    while True:
        best = min(((math.dist(a[i], b[j]), m, n, i, j) for m, a in enumerate(parts) for n, b in enumerate(parts) if m < n
                    for i in (0, -1) for j in (0, -1)), default=(99,))
        if best[0] > MEET:
            return parts
        _d, m, n, i, j = best
        b, a = parts.pop(n), parts.pop(m)
        a, b = a if i else a[::-1], b[::-1] if j else b
        mid = tuple((u + v) / 2 for u, v in zip(a[-1], b[0]))
        a, b = cut(a, 0, away(mid, a)[1]), cut(b, away(mid, b)[1], along(b)[1][-1])
        parts.append(a + b)


def panel(p):
    pdf, box, scale, widths = resort.PAGE[p]
    W = os.path.join(ROOT, p)
    os.makedirs(W, exist_ok=True)
    page = pymupdf.open(os.path.join(ROOT, pdf))[0]
    png = os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), clip=pymupdf.Rect(*box), alpha=False).save(png)
    drawn = strokes(page, widths)
    parts = []  # (colour, line, the run it is cut for)
    for k, line in drawn:
        for at, place, above, below in names.CUTS[p]:
            if away(at, line)[0] < NEAR and k == names.NAMED[p][above][0]:
                v, end = away(place, line)[1], along(line)[1][-1]
                (up, down) = (cut(line, 0, v), cut(line, v, end))
                if away(at, up)[0] > away(at, down)[0] and above != 'Lariat':
                    up, down = down, up
                rest = [c for c in names.CUTS[p] if c[2] == below]
                parts.append((k, up, above))
                if rest:
                    v = away(rest[0][1], down)[1]
                    parts += [(k, cut(down, 0, v), below), (k, cut(down, v, along(down)[1][-1]), rest[0][3])]
                else:
                    parts.append((k, down, below))
                break
        else:
            parts.append((k, line, None))
    runs, used, labels = {}, set(), []
    for nm, (k, spots) in [*names.NAMED[p].items(), *names.ALSO[p].items()]:
        for i, c in enumerate(spots):
            d, j = min((away(c, line)[0], j) for j, (kk, line, own) in enumerate(parts) if kk == k and own in (None, nm))
            assert d < NEAR, f'{p}: no {k} line under {nm} at {c} (the nearest is {d:.1f} pt off)'
            if j not in used:
                runs.setdefault(nm, []).append(j)
                used.add(j)
            if nm in names.NAMED[p] and names.NAMED[p][nm][1] is spots:
                labels.append((nm, k, c))
    lines = [(nm, parts[js[0]][0], line) for nm, js in runs.items()
             for line in joined([q for q in (in_page(parts[j][1], box) for j in js) if len(q) > 1])]
    left = [j for j in range(len(parts)) if j not in used]
    unnamed = {min((away(c, parts[j][1])[0], j) for j in left)[1] for c in names.UNNAMED[p]}
    for j in left:
        k, line, own = parts[j]
        twice = any(max(away(q, w)[0] for q in line) < 3 for _nm, kk, w in lines if kk == k)
        assert j in unnamed or twice, f'{p}: a {k} line with no name, {[tuple(map(round, line[i])) for i in (0, -1)]}'
    for nm, (k, pts) in names.BY_NAME[p].items():
        lines.append((nm, k, [tuple(q) for q in rounded(pts, 1)]))
        labels.append((nm, k, pts[len(pts) // 2]))
    out = []
    for nm, k, line in lines:
        q = cv2.approxPolyDP(np.array(line, np.float32).reshape(-1, 1, 2), 0.1, False).reshape(-1, 2).tolist()
        out.append({'id': len(out), 'cls': k, 'name': nm,
                    'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:])) * scale),
                    'points': [[round(100 * (x - box[0]) / (box[2] - box[0]), 3), round(100 * (y - box[1]) / (box[3] - box[1]), 3)]
                               for x, y in q]})
    with open(os.path.join(W, 'pieces.json'), 'w') as f:
        json.dump({'_source': f"Red River {p}: the PDF's strokes, named by the names printed on them (prepare.py)", 'polylines': out}, f)
    with open(os.path.join(W, 'printed.json'), 'w') as f:
        json.dump({'labels': [{'seq': i, 'text': nm, 'color': k, 'pts': [list(c)], 'c': list(c)} for i, (nm, k, c) in enumerate(labels)],
                   'symbols': []}, f, indent=0)
    return (f'  {p}: {len(drawn)} strokes, {len(out)} lines of {len({v[0] for v in lines})} runs, {len(labels)} names; '
            f'{len(unnamed)} unnamed, {len(left) - len(unnamed)} drawn twice')


if __name__ == '__main__':
    with ProcessPoolExecutor() as pool:
        print(*pool.map(panel, resort.PAGE), sep='\n')
