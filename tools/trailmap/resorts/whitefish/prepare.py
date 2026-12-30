"""Whitefish Mountain Resort: from the three trail map PDFs (regen.sh fetches them), the inputs pdf_resort.py reads.

    python3 tools/trailmap/resorts/whitefish/prepare.py      # regen.sh runs it

- Images: each page rendered at its panel's SCALE over its CLIP (the paintings are 2.4 px/pt and finer).
- Lines: the runs' strokes, each map's one width (LINE_WIDTH), in their colours: green, blue, black, and orange for the
  terrain parks. A run is one stroke, drawn whole, on under its name and symbol; the easiest routes' yellow and the night
  skiing's purple casings are strokes of their own under it, the boundary a dashed one in a lighter orange. Lines drawn
  on past the page are cut at its edge, and a stretch drawn twice kept once.
- Names: live text in the run's colour (Arial Black), drawn over two copies in white and black: the coloured one is
  kept. Those drawn as outlines are read on crops (each panel's resort.EXTRA).
- Symbols: the fills in the legend's shapes and colours: a circle of four curves, an upright square, a square on its
  corner (a diamond; two side by side, a double diamond).

Writes, per panel in $WHITEFISH_WORK/<panel> (default work/whitefish): map.png, pieces.json, printed.json (labels, PDF
points), symbols.json (map px).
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
ROOT = os.path.abspath(os.environ.get('WHITEFISH_WORK', os.path.join(REPO, 'work/whitefish')))
sys.path.insert(0, HERE)
from resort import PANELS  # noqa: E402

GREEN, BLUE, BLACK, ORANGE = (0.0, 0.62, 0.3), (0.0, 0.54, 0.81), (0.14, 0.12, 0.13), (0.96, 0.51, 0.12)
LINE_WIDTH = {'front-side': (8.0, 8.5), 'north-side': (18.5, 18.9), 'hellroaring': (7.8, 8.0)}  # pt
NAME_FONT = 'Arial-Black'


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'wf_{panel.replace("-", "_")}',
                                                  os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


def col(c):
    return tuple(round(v, 2) for v in c) if c else None


def on_page(pts):
    """The stretches of a line (percent of the image) on the page: one drawn on past its edge is cut there."""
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


def seg_dist(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1e-9)))
    return math.dist(q, (a[0] + t * dx, a[1] + t * dy))


def repeats(pts, others):
    """Whether a line lies on another all along: a stretch drawn again in the next run's colour (the North Side: Goat
    Haunt's lower half, blue on the orange, and Caribou's start)."""
    return any(all(min(seg_dist(q, a, b) for a, b in zip(o, o[1:])) < 0.05 for q in pts) for o in others)


def lines(panel, pdf, R, W):
    f = os.path.join(W, 'pieces.json')
    lo, hi = LINE_WIDTH[panel]
    args = ['python3', f'{T}/extract_pdf_vectors.py', pdf, '--clip', ','.join(map(str, R.CLIP)), '--scale', str(R.SCALE),
            '--min-width', str(lo), '--max-width', str(hi), '--min-length', '10', '--out', f]
    for cls, c in (('green', GREEN), ('blue', BLUE), ('black', BLACK), ('freestyle', ORANGE)):
        args += ['--color', f'{cls}={",".join(map(str, c))}']
    print(f'  {panel}: {run(*args).strip().splitlines()[-1]}')
    doc = json.load(open(f))
    P = [{**p, 'points': part} for p in doc['polylines'] for part in on_page(p['points'])]
    P = [p for p in P if not repeats(p['points'], [o['points'] for o in P if o is not p])]
    doc['polylines'] = [{**p, 'id': i} for i, p in enumerate(P)]
    json.dump(doc, open(f, 'w'))


def symbols(panel, R, W, page):
    """Symbol fills (see the docstring): [{type, src (map px), sizePt}]."""
    shapes = []
    for d in page.get_drawings():
        c, r, kinds = col(d.get('fill')), d['rect'], ''.join(i[0] for i in d['items'])
        m = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        if not inside(m, R.CLIP) or not R.SYMBOL_PT[0] < r.width < R.SYMBOL_PT[1] or abs(r.width - r.height) > 0.1 * r.width:
            continue
        if c == GREEN and kinds == 'cccc':
            shapes.append(('circle', m, r.width))
        elif c == BLUE and kinds in ('llll', 're'):
            shapes.append(('square', m, r.width))
        elif c == BLACK and kinds == 'llll' and d['type'] == 'f':  # (the facilities' upright black squares are 're's)
            shapes.append(('diamond', m, r.width))
    out, used = [], set()
    for i, (t, m, w) in enumerate(shapes):
        if i in used:
            continue
        if t == 'diamond':
            j = next((j for j in range(i + 1, len(shapes)) if j not in used and shapes[j][0] == 'diamond' and
                      abs(shapes[j][1][1] - m[1]) < 0.2 * w and abs(shapes[j][1][0] - m[0]) < 1.5 * w), None)
            if j is not None:
                used.add(j)
                t, m = 'double-diamond', ((m[0] + shapes[j][1][0]) / 2, m[1])
        out.append((t, m, w))
    x0, y0 = R.CLIP[:2]
    json.dump([{'type': t, 'src': [round((c[0] - x0) * R.SCALE, 2), round((c[1] - y0) * R.SCALE, 2)],
                'sizePt': round(w, 2)} for t, c, w in out], open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
    print(f'  {panel}: symbols', {k: sum(o[0] == k for o in out) for k in sorted({o[0] for o in out})})


def labels(panel, pdf, R, W):
    f = os.path.join(ROOT, f'labels_{panel}.json')
    run('python3', f'{T}/pdf_labels.py', pdf, '--out', f)
    out = []
    for lab in json.load(open(f)):
        if lab['font'] == NAME_FONT and col(lab['color']) in (GREEN, BLUE, BLACK, ORANGE) and inside(lab['c'], R.CLIP):
            # the last drawn copy at a place is the run's colour, over its white and black ones
            out = [o for o in out if o['text'] != lab['text'] or math.dist(o['c'], lab['c']) > 3] + [lab]
    json.dump(out, open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    print(f'  {panel}: {len(out)} text objects')


if __name__ == '__main__':
    for panel, _name in PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        pdf = os.path.join(ROOT, f'{panel}.pdf')
        page = pymupdf.open(pdf)[0]
        png = os.path.join(W, 'map.png')
        if not os.path.exists(png) or os.environ.get('IMAGES'):
            page.get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(png)
        lines(panel, pdf, R, W)
        labels(panel, pdf, R, W)
        symbols(panel, R, W, page)
