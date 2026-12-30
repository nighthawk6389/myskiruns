"""Banff Sunshine: from the three trail map PDFs (regen.sh fetches them), the inputs pdf_resort.py reads.

- Images: each page rendered at its panel's SCALE over its CLIP (the paintings are 1.4 px/pt under sharper vectors).
- Lines: the runs' strokes in their colours, each map's one thin width and the easiest ways' 3 pt; the 2 pt strokes in
  the same colours are the names' boxes. Lines drawn on past the page are cut at its edge.
- Names: live text, one label each (its box's copy aside), in the names' font.
- Symbols: a number in a circle, a square, a diamond or, for the experts' runs, the first of two diamonds, each with
  its run's name (resort.KEY). A number away from any print of its name also stands as a label of its own.

Writes, per panel in $BANFF_SUNSHINE_WORK/<panel> (default work/banff-sunshine): map.png, pieces.json, printed.json
(labels, PDF points), symbols.json (map px); and labels_<panel>.json in the folder itself.
"""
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
ROOT = os.path.abspath(os.environ.get('BANFF_SUNSHINE_WORK', os.path.join(REPO, 'work/banff-sunshine')))
sys.path.insert(0, HERE)
from resort import KEY, KEY_IN, PANELS, RENAME  # noqa: E402

GREEN, BLUE, BLACK = (0.0, 0.65, 0.32), (0.0, 0.68, 0.94), (0.14, 0.12, 0.13)
WIDTHS = {'goats-eye': (1.05, 1.5), 'lookout': (0.65, 1.05), 'standish': (0.75, 1.05)}  # the runs' thin strokes, pt
WIDE = (2.8, 3.1)
NAME_FONT, NUMBER_FONT = 'Montserrat-SemiBold', 'MyriadPro-Bold'
ZONES = {'THE WILD WEST', 'DELIRIUM DIVE'}  # the two freeride zones, their names in the font of the places'


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'bs_{panel.replace("-", "_")}',
                                                  os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


def col(c):
    return tuple(round(v, 2) for v in c) if c else None


def on_page(pts):
    """The stretches of a line (percent of the image) on the page: one drawn on past its edge is cut there, and one
    that comes back in (Banff Ave. on Standish's map) is two."""
    def ok(q):
        return all(0 <= v <= 100 for v in q)

    def edge(q, out):  # where the way from q, inside, to out crosses the edge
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


def lines(panel, pdf, R, W):
    f = os.path.join(W, 'pieces.json')
    for i, (lo, hi) in enumerate((WIDTHS[panel], WIDE)):
        args = ['python3', f'{T}/extract_pdf_vectors.py', pdf, '--clip', ','.join(map(str, R.CLIP)), '--scale',
                str(R.SCALE), '--min-width', str(lo), '--max-width', str(hi), '--min-length', '4', '--out', f]
        for cls, c in (('green', GREEN), ('blue', BLUE), ('black', BLACK)):
            args += ['--color', f'{cls}={",".join(map(str, c))}']
        print(f'  {panel}: {run(*args, *(["--append"] if i else [])).strip().splitlines()[-1]}')
    doc = json.load(open(f))
    P = []
    for p in doc['polylines']:
        for part in on_page(p['points']):
            if not any(q['cls'] == p['cls'] and max(math.dist(q['points'][k], part[k]) for k in (0, -1)) < 0.1 and
                       abs(q['lengthPx'] - p['lengthPx']) < 3 for q in P):  # (one of Goat's Eye's is drawn twice)
                P.append({**p, 'points': part})
    doc['polylines'] = [{**p, 'id': i} for i, p in enumerate(P)]
    json.dump(doc, open(f, 'w'))


def symbols(panel, R, W, page, L):
    """[(type, name, centre in PDF points, half width)]: every number and the symbol under it."""
    fills = [(col(d['fill']), d['rect']) for d in page.get_drawings() if d.get('fill')]
    shape = {k: [r for c, r in fills if c == k and 4 < r.width < 16 and 4 < r.height < 16]
             for k in (GREEN, BLUE, BLACK)}
    out = []
    for lab in L:
        if lab['font'] != NUMBER_FONT or not lab['text'].isdigit() or not inside(lab['c'], R.CLIP):
            continue
        c, n = lab['c'], int(lab['text'])
        under = [(max(r.width, r.height), k, r) for k in shape for r in shape[k]
                 if r.contains(pymupdf.Point(*c)) and math.dist(c, ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)) < 2.5]
        if not under:
            print(f'  {panel}: number {lab["text"]} at {c} on no symbol')
            continue
        _w, k, r = min(under, key=lambda u: u[0])
        kind = {GREEN: 'circle', BLUE: 'square', BLACK: 'diamond'}[k]
        m = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        if kind == 'diamond' and any(abs((q.y0 + q.y1) / 2 - m[1]) < 1 and 3 < (q.x0 + q.x1) / 2 - m[0] < 1.1 * r.width
                                     for q in shape[BLACK]):
            kind = 'double-diamond'
        name = KEY_IN.get((n, kind), KEY[n])
        if not any(name == o[1] and math.dist(m, o[2]) < 2 for o in out):
            out.append((kind, name, m, r.width / 2))
    x0, y0 = R.CLIP[:2]
    json.dump([{'type': t, 'group': n, 'src': [round((c[0] - x0) * R.SCALE, 2), round((c[1] - y0) * R.SCALE, 2)],
                'sizePt': round(2 * h, 2)} for t, n, c, h in out], open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
    print(f'  {panel}: symbols', {k: sum(o[0] == k for o in out) for k in sorted({o[0] for o in out})})
    return out


def labels(panel, R, W, L, syms):
    out = []
    for lab in L:
        if lab['font'] != NAME_FONT and lab['text'] not in ZONES:
            continue
        if not inside(lab['c'], R.CLIP) or any(o['text'] == lab['text'] and math.dist(o['c'], lab['c']) < 1 for o in out):
            continue  # (each name is drawn twice, its box and its letters)
        out.append(lab)
    for _t, name, c, _h in syms:
        near = [o for o in out if RENAME.get(o['text'], o['text']).replace('’', "'").split(' ')[0] in name.split(' ')
                and min(math.dist(c, q) for q in (o['pts'][0], o['pts'][-1])) < R.SYMBOL_REACH]
        if not near:
            out.append({'seq': 0, 'text': name, 'color': [1, 1, 1], 'font': NUMBER_FONT, 'size': 5,
                        'c': [round(v, 1) for v in c], 'pts': [[round(v, 1) for v in c]]})
            print(f'  {panel}: a number alone: {name} at {[round(v) for v in c]}')
    json.dump(out, open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    print(f'  {panel}: {len(out)} text objects')


if __name__ == '__main__':
    for panel, _name in PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        pdf, f = os.path.join(ROOT, f'{panel}.pdf'), os.path.join(ROOT, f'labels_{panel}.json')
        run('python3', f'{T}/pdf_labels.py', pdf, '--out', f)
        L, page = json.load(open(f)), pymupdf.open(pdf)[0]
        png = os.path.join(W, 'map.png')
        if not os.path.exists(png) or os.environ.get('IMAGES'):
            page.get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(png)
        lines(panel, pdf, R, W)
        labels(panel, R, W, L, symbols(panel, R, W, page, L))
