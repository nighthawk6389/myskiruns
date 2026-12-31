"""Mont-Sainte-Anne: from the two trail map PDFs (regen.sh fetches them), the inputs pdf_resort.py reads, per panel.

- Images: the page rendered at the panel's SCALE over its CLIP.
- Lines: the strokes in the runs' colours and widths (panels/<panel>/resort.py), cut at the panel's frame. The lifts are
  red, the new one orange; the thin black strokes are the arrows of names printed off their run.
- Names: live text, each name printed whole and once more letter by letter: the whole one is read. A run's line is drawn
  on under its name, so the name whose letters lie on a line is that line's; a panel's BESIDE has a point on the line of
  each name printed off it (an arrow's, one beside its line, two lines with the name between).
- Symbols: filled circles (four curves) and squares (four sides; eight for the "extreme" pair, one outline); a black
  circle is a tree, a smiley (family zone) or a snowpark's sign, not a rating. A symbol is its line's run's.

Writes, per panel in $MONT_SAINTE_ANNE_WORK/<panel> (default work/mont-sainte-anne): map.png, pieces.json, printed.json
({labels, symbols}, PDF points) and signs.json (the black circles' centres, map px).
"""
import concurrent.futures
import importlib.util
import json
import math
import os
import subprocess
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('MONT_SAINTE_ANNE_WORK', os.path.join(REPO, 'work/mont-sainte-anne')))
sys.path.insert(0, HERE)
import resort as TOP  # noqa: E402

BLACK, BLUE, GREEN = (0.01, 0.08, 0.13), (0.0, 0.32, 0.61), (0.05, 0.58, 0.27)
TEXT = ([0.14, 0.12, 0.13], [0.01, 0.08, 0.13])  # the names' inks


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def rgb(c):
    return ','.join(map(str, c))


def settings(panel):
    """The panel's resort.py (CLIP, SCALE, WIDTHS, SKIP, SIZES)."""
    spec = importlib.util.spec_from_file_location(f'msa_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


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


def seg(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1e-9)))
    return math.dist(q, (a[0] + t * dx, a[1] + t * dy))


def far(q, pts):
    return min(seg(q, a, b) for a, b in zip(pts, pts[1:]))


def lines(panel, R, W, pdf, labels):
    """The panel's pieces, each with its run's name, written for pdf_resort.py; returns [(name, points in PDF points)]."""
    f = os.path.join(W, 'pieces.json')
    args = ['python3', f'{T}/extract_pdf_vectors.py', pdf, '--clip', rgb(R.CLIP), '--scale', str(R.SCALE),
            '--min-length', '3', '--out', f]
    for b in R.SKIP:
        args += ['--exclude', rgb(b)]
    for k, (lo, hi, cols) in enumerate(R.WIDTHS):
        colours = [v for c in cols for v in ('--color', f'{c}={rgb({"black": BLACK, "blue": BLUE, "green": GREEN}[c])}')]
        run(*args, *colours, '--min-width', str(lo), '--max-width', str(hi), *(['--append'] if k else []))
    doc = json.load(open(f))
    doc['polylines'] = P = [{**p, 'id': i} for i, p in enumerate({**p, 'points': q} for p in doc['polylines']
                                                                 for q in in_frame(p['points']))]
    (x0, y0, x1, y1), named = R.CLIP, {}
    pt = [[(x0 + a * (x1 - x0) / 100, y0 + b * (y1 - y0) / 100) for a, b in p['points']] for p in P]
    for lab in labels:  # the line most of its letters lie on, or none
        n, i = max((sum(far(q, pts) < R.ON for q in lab['pts']), -k) for k, pts in enumerate(pt))
        if n > len(lab['pts']) / 2:
            named.setdefault(-i, set()).add(lab['text'])
    for name, points in R.BESIDE.items():
        for q in points:
            d, i = min((far(q, pts), k) for k, pts in enumerate(pt))
            if d > R.ON:
                sys.exit(f'{panel}: no line at {q} for {name}: the nearest is {d:.0f} pt off, by {pt[i][len(pt[i]) // 2]}')
            named.setdefault(i, set()).add(name)
    for i, ns in sorted(named.items()):
        if len(ns) > 1:
            sys.exit(f'{panel}: two names on the line at {pt[i][0]}: {ns}')
        P[i]['name'] = min(ns)
    left = [(p['cls'], [[round(v) for v in q] for q in (pts[0], pts[-1])]) for p, pts in zip(P, pt) if not p.get('name')]
    if left:
        print(f'  {panel}: lines with no name on them:', *left, sep='\n    ')
    json.dump(doc, open(f, 'w'))
    return [(p.get('name'), pts) for p, pts in zip(P, pt)]


def symbols(R, page):
    """The ratings' symbols, and the black circles (signs), PDF points."""
    out, signs = [], []
    for d in page.get_drawings():
        r, kinds = d['rect'], ''.join(i[0] for i in d['items'])
        fill = tuple(round(v, 2) for v in d['fill']) if d.get('fill') and d['type'] == 'f' else None
        c = [round((r.x0 + r.x1) / 2, 2), round((r.y0 + r.y1) / 2, 2)]
        if not R.SIZES[0] <= max(r.width, r.height) <= R.SIZES[1] or not inside(c, R.CLIP) or any(inside(c, b) for b in R.SKIP):
            continue
        if fill == BLACK and kinds == 'cccc':
            signs.append([round((c[0] - R.CLIP[0]) * R.SCALE, 1), round((c[1] - R.CLIP[1]) * R.SCALE, 1)])
            continue
        t = {(GREEN, 'cccc'): 'circle', (BLUE, 'llll'): 'square', (BLUE, 're'): 'square', (BLACK, 'llll'): 'diamond',
             (BLACK, 'llllllll'): 'double-diamond'}.get((fill, kinds))
        if t:
            out.append({'t': t, 'c': c, 'color': {GREEN: 'green', BLUE: 'blue', BLACK: 'black'}[fill], 'seq': d['seqno']})
    return out, signs


def names(R, labels):
    """The runs' names printed whole on the panel, spelled as resort.NAMES; L'Oie Blanche, on two lines, joined."""
    out = []
    for lab in labels:
        k = TOP.key(lab['text'])
        if lab['color'] not in TEXT or k not in TOP.BY_KEY or not inside(lab['c'], R.CLIP) or any(inside(lab['c'], b) for b in R.SKIP):
            continue
        name = TOP.BY_KEY[k]
        if any(o['text'] == name and math.dist(o['c'], lab['c']) < 1 for o in out):
            continue
        half = next((o for o in out if o['text'] == name == "L'Oie Blanche"), None)
        if half:
            half['two_line'] = True
            continue
        out.append({**lab, 'text': name})
    return out


def panel_inputs(panel):
    R, W, pdf = settings(panel), os.path.join(ROOT, panel), os.path.join(ROOT, TOP.PDF[panel])
    os.makedirs(W, exist_ok=True)
    page, png = pymupdf.open(pdf)[0], os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        page.get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(png)
    live = os.path.join(W, 'live.json')
    run('python3', f'{T}/pdf_labels.py', pdf, '--out', live)
    labels, (syms, signs) = names(R, json.load(open(live))), symbols(R, page)
    P = lines(panel, R, W, pdf, labels)
    for s in syms:
        s['group'] = min(((far(s['c'], pts), name) for name, pts in P), key=lambda x: x[0])[1]
    json.dump({'labels': labels, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    json.dump(signs, open(os.path.join(W, 'signs.json'), 'w'))
    return {lab['text'] for lab in labels}, (f'  {panel}: {len(P)} pieces, {len(labels)} names, symbols '
                                             f'{ {t: sum(s["t"] == t for s in syms) for t in sorted({s["t"] for s in syms})} }')


if __name__ == '__main__':
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        done = list(pool.map(panel_inputs, [p for p, _name in TOP.PANELS]))
    print('\n'.join(line for _names, line in done))
    print('  runs printed on no panel:', sorted(set(TOP.NAMES) - set().union(*(n for n, _line in done))) or 'none')
