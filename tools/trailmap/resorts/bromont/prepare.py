"""Bromont: from the trail map PDF (regen.sh fetches it), the inputs pdf_resort.py reads, for its three panels.

- Images: the page over each panel's CLIP at its SCALE (the paintings are embedded at 100 dpi, 1.4 px/pt, under sharper
  vectors).
- Lines: the runs' strokes, 4.1 pt (the inset's 4.9 and 5.7), in green, two blues, three blacks and the snow parks'
  orange. Lifts are red and wider, the uphill trail dashed, the names' pointers 2 pt.
- Numbers: white, in the run's symbol; each stands as a label at its symbol, with its run's name (resort.NUMBER; a park
  shares its number with the run beside it: Cowansville and Vallée des bonbons are both 47, told apart by the colour of
  the line under the symbol, or by the name beside it).
- Names: live text. One printed in a gap of its line is a label with a stretch along it; one with a pointer, or inside a
  glade, only repeats a number's name, and is left out (check_lines.py reads the pointers).

Writes, per panel in $BROMONT_WORK/<panel> (default work/bromont): map.png, pieces.json, printed.json (labels, PDF points),
symbols.json (map px), pointers.json (each pointed name and where its pointer ends, map px).
"""
import importlib.util
import json
import math
import os
import re
import subprocess
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('BROMONT_WORK', os.path.join(REPO, 'work/bromont')))
PDF = os.path.join(ROOT, 'map.pdf')
sys.path.insert(0, HERE)
import resort as TOP  # noqa: E402

COLOURS = [('green', (0.0, 0.65, 0.32)), ('blue', (0.12, 0.28, 0.51)), ('blue', (0.01, 0.29, 0.51)),
           ('black', (0.14, 0.12, 0.12)), ('black', (0.0, 0.0, 0.0)), ('black', (0.11, 0.11, 0.11)),
           ('orange', (1.0, 0.59, 0.16))]
KEY_BOX = (0, 2915, 6880, 5184)


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def settings(panel):
    """The panel's resort.py (CLIP, SCALE, WIDTHS)."""
    spec = importlib.util.spec_from_file_location(f'br_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


def col(c):
    return tuple(round(v, 2) for v in c) if c else None


def seg(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1e-9)))
    return math.dist(q, (a[0] + t * dx, a[1] + t * dy))


def far(q, pts):
    return min(seg(q, a, b) for a, b in zip(pts, pts[1:])) if len(pts) > 1 else math.dist(q, pts[0])


def in_frame(pts):
    """The stretches of a line (percent of the image) on the image: one drawn on past its frame is cut there."""
    def ok(q):
        return all(0 <= v <= 100 for v in q)

    def edge(q, out):
        t = min([(100 - u) / (v - u) for u, v in zip(q, out) if v > 100] + [u / (u - v) for u, v in zip(q, out) if v < 0])
        return [round(u + t * (v - u), 2) for u, v in zip(q, out)]
    parts, cur = [], []
    for i, q in enumerate(pts):
        if ok(q):
            if not cur and i:
                cur = [edge(q, pts[i - 1])]
            cur.append(q)
        elif cur:
            parts.append(cur + [edge(cur[-1], q)])
            cur = []
    return [p for p in [*parts, cur] if len(p) > 1]


def lines(R, W):
    """The panel's pieces, written for pdf_resort.py; returns [(class, points in PDF points)]."""
    f, (x0, y0, x1, y1) = os.path.join(W, 'pieces.json'), R.CLIP
    run('python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', ','.join(map(str, R.CLIP)), '--scale', str(R.SCALE),
        '--min-width', str(R.WIDTHS[0]), '--max-width', str(R.WIDTHS[1]), '--min-length', '4', '--out', f,
        *[v for c, k in COLOURS for v in ('--color', f'{c}={",".join(map(str, k))}')])
    doc = json.load(open(f))
    P = [{**p, 'points': q} for p in doc['polylines'] for q in in_frame(p['points'])]
    doc['polylines'] = [{**p, 'id': i} for i, p in enumerate(P)]
    json.dump(doc, open(f, 'w'))
    return [(p['cls'], [(x0 + a * (x1 - x0) / 100, y0 + b * (y1 - y0) / 100) for a, b in p['points']]) for p in P]


def symbols(R, page, L):
    """[(type, number, centre in PDF points, half width)]: every number and the symbol under it."""
    fills = {'circle': [(0.0, 0.65, 0.32)], 'square': [(0.12, 0.28, 0.51), (0.01, 0.29, 0.51)], 'diamond': [(0.14, 0.12, 0.12)]}
    shapes = [(k, d['rect']) for d in page.get_drawings() for k, cs in fills.items()
              if col(d.get('fill')) in cs and 20 < d['rect'].width < 50 and 20 < d['rect'].height < 50]
    out = []
    for lab in L:
        if not lab['text'].isdigit() or not inside(lab['c'], R.CLIP):
            continue
        x, y = lab['c']
        under = [(k, r) for k, r in shapes if abs((r.y0 + r.y1) / 2 - y) < 9 and abs((r.x0 + r.x1) / 2 - x) < 14]
        if not under:
            continue  # (a lift's number)
        kind, r = under[0]
        if kind == 'diamond' and r.width < 0.85 * r.height:
            kind = 'double-diamond'  # (two shapes, side by side)
        c = tuple(sum((r[i] + r[i + 2]) / 2 for _k, r in under) / len(under) for i in (0, 1))
        half = (max(r[2] for _k, r in under) - min(r[0] for _k, r in under)) / 2
        if not any(o[1] == int(lab['text']) and math.dist(o[2], c) < 3 for o in out):
            out.append((kind, int(lab['text']), c, half))
    return out


def pointers(page, R):
    """[(a, b)]: the names' pointers, thin black strokes, PDF points."""
    out = []
    for d in page.get_drawings():
        if col(d.get('color')) in ((0.14, 0.12, 0.12), (0.0, 0.0, 0.0), (0.11, 0.11, 0.11)) and 1.0 < (d['width'] or 0) < 2.2 \
                and d['dashes'] in (None, '', '[] 0') and all(i[0] == 'l' for i in d['items']):
            a, b = d['items'][0][1], d['items'][-1][2]
            if 6 < math.dist(a, b) < 160 and inside(a, R.CLIP) and inside(b, R.CLIP):
                out.append((tuple(a), tuple(b)))
    return out


def key(L):
    """The map's printed key against resort.KEY: every number with its name."""
    def plain(t):
        return ' '.join(re.sub(r'[^\w\']+', ' ', t.upper().replace('’', "'").split('  ')[0]).split())
    row = [lab for lab in L if inside(lab['pts'][0], KEY_BOX) and 28 < lab['size'] < 45]
    printed = set()
    for n in row:
        if n['text'].isdigit():
            x, y = n['pts'][0]
            name = sorted((q['pts'][0][1], q['text']) for q in row if not q['text'].isdigit()
                          and abs(q['pts'][0][1] - y) < 24 and 60 < q['pts'][0][0] - x < 330)
            near = [t for v, t in name if abs(v - y) < 16] or [t for _v, t in name]  # (8's is on two lines)
            printed.add((int(n['text']), plain(' '.join(near))))
    ours = {(n, plain(nm.split(' (')[0])) for n, nm, _a, _s, _k in TOP.ROWS}
    print(f'  key: {len(printed)} runs printed; in the key or here only:', sorted(printed ^ ours))


if __name__ == '__main__':
    f = os.path.join(ROOT, 'labels.json')
    run('python3', f'{T}/pdf_labels.py', PDF, '--out', f)
    L, page = json.load(open(f)), pymupdf.open(PDF)[0]
    key(L)
    for panel, _name in TOP.PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        x0, y0 = R.CLIP[:2]

        def px(q):
            return [round((q[0] - x0) * R.SCALE, 2), round((q[1] - y0) * R.SCALE, 2)]
        png = os.path.join(W, 'map.png')
        if not os.path.exists(png) or os.environ.get('IMAGES'):
            page.get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(png)
        P = lines(R, W)
        printed = [lab for lab in L if TOP.is_name(lab) and inside(lab['c'], R.CLIP) and lab['size'] < 30
                   and not any(inside(lab['c'], b) for b in R.SKIP)]
        syms = []
        for t, n, c, h in symbols(R, page, L):
            if any(inside(c, b) for b in R.SKIP):
                continue
            names = TOP.NUMBER[n]
            if len(names) > 1:  # the run, or the park numbered as it is
                beside = [lab for lab in printed if math.dist(lab['pts'][0], c) < 45 and lab['text'] in names]
                under = min(P, key=lambda p: far(c, p[1]))
                names = [beside[0]['text'] if beside else names[under[0] == 'orange']]
                print(f'  {panel}: the {n} at {[round(v) for v in c]} is {names[0]}')
            syms.append((t, names[0], c, h))
        json.dump([{'type': t, 'group': nm, 'src': px(c), 'sizePt': round(2 * h, 2)} for t, nm, c, h in syms],
                  open(os.path.join(W, 'symbols.json'), 'w'), indent=0, ensure_ascii=False)
        ends = pointers(page, R)
        out, pointed = [], []
        for lab in printed:
            near = [(min(far(a, lab['pts']), far(b, lab['pts'])), a, b) for a, b in ends]
            near = [q for q in near if q[0] < 24]
            if near:
                _d, a, b = min(near)
                pointed.append({'text': lab['text'], 'at': px(max((a, b), key=lambda q: far(q, lab['pts'])))})
            elif TOP.RENAME.get(lab['text'], lab['text']) not in TOP.GLADES and lab['text'] not in R.POINTED:
                out.append(lab)
        out += [{'seq': 0, 'text': nm, 'color': [1, 1, 1], 'font': 'number', 'size': 5, 'c': [round(v, 1) for v in c],
                 'pts': [[round(v, 1) for v in c]]} for _t, nm, c, _h in syms]
        json.dump(out, open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
        json.dump(pointed, open(os.path.join(W, 'pointers.json'), 'w'), indent=0, ensure_ascii=False)
        print(f'  {panel}: {len(P)} lines, {len(syms)} numbers, {len(out) - len(syms)} names on their lines, '
              f'{len(pointed)} pointed: {" ".join(q["text"] for q in pointed)}')
