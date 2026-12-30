"""Aspen Highlands: the map images, line pieces, printed names and their ratings, of its three panels, for
tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/aspen-highlands/prepare.py      # regen.sh runs it

The 2026-27 trail map (aspensnowmass.com: one Illustrator page, drawn like Aspen Mountain's, whose readers of the pills,
the diamonds and the EX marks this uses: ../aspen-mountain/prepare.py). Two insets at the right draw Highland Bowl and
Olympic Bowl from in front.

Panels (resort.py PANELS; each one's settings in panels/<panel>/resort.py, its files in work/.../<panel>/):
- main: the whole mountain (the page; its insets, the legend and the logo hold no lines of it).
- highland-bowl, olympic-bowl: the two insets.

- Images: the page rendered at resort.SCALE with the three paintings swapped for a Lanczos upscale
  (tools/trailmap/matte_pdf_layer.py --resample).
- Lines: the blue and black strokes in each panel's width (extract_pdf_vectors.py), and the expert runs, each a yellow
  outline with a thin black edge: its centre line (pdf_outline_lines.py). One path is one piece.
- The "least difficult way down": blue dots, a fill each, chained end to end by where they lie (dots()). It is a route
  over the runs, and the only line of the runs it follows by themselves (Red Onion, Jerome, Park Avenue).
- Names: the page's white Semibold text on a pill: the pill's colour is the run's (blue, black; the red ones are lifts).
  A black run is double black where its own line is an outlined one, or (a name with no line of its own) where a pair
  of diamonds is by it.

Writes, per panel in $ASPEN_HIGHLANDS_WORK/<panel> (default work/aspen-highlands): map.png, pieces.json, printed.json
({labels, symbols: []}: pdf_labels.py's labels, PDF points, each with its pill's colour).
"""
import importlib.util
import json
import math
import os
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('ASPEN_HIGHLANDS_WORK', os.path.join(REPO, 'work/aspen-highlands')))
PDF = os.path.join(ROOT, 'highlands_2026-27.pdf')
PAINTINGS = (133, 135, 134)  # the main painting's and the two insets' image xrefs
INSETS = [(429, 84, 706, 313), (496, 318, 706, 504)]  # pt
LEGEND, LOGO = (0, 738, 210, 1016), (0, 0, 276, 65)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


AM = module('aspen_mountain_prepare', os.path.join(HERE, '../aspen-mountain/prepare.py'))
OL = module('pdf_outline_lines', os.path.join(T, 'pdf_outline_lines.py'))
BLUE = ['blue=0,0.64,0.89', 'blue2=0,0.68,0.94']
BLACK = ['black=0.14,0.12,0.12', 'black2=0.14,0.12,0.13']
DOT, YELLOW = (0.0, 0.68, 0.94), (1.0, 0.9, 0.0)
SETUP = AM.SETUP = {
    # strokes: the trail lines' width, pt; diamond: the size of the symbols' diamonds
    'main': {'strokes': (1.1, 1.3), 'diamond': (4.5, 8.5), 'exclude': [*INSETS, LEGEND, LOGO]},
    'highland-bowl': {'strokes': (1.2, 1.25), 'diamond': (2.4, 5.5), 'exclude': []},
    'olympic-bowl': {'strokes': (1.2, 1.25), 'diamond': (4.5, 8.5), 'exclude': []},
}


def image(R, W):
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return
    AM.run('python3', '-I', f'{T}/matte_pdf_layer.py', '--pdf', PDF, '--out', out, '--scale', str(R.SCALE), '--clip',
           ','.join(map(str, R.CLIP)), *[a for x in PAINTINGS for a in ('--resample', str(x))])


def square(p, w):
    """A centre line without the hook to a corner of its cap at either end: the last line width of it is laid straight
    on from what comes before."""
    for _ in range(2):
        p, d = p[::-1], 0
        while len(p) > 2 and d < w:
            d += math.dist(p[0], p[1])
            p = p[1:]
        q = next((q for q in p if math.dist(q, p[0]) > w), p[-1])
        n = math.dist(p[0], q) or 1
        p = [(p[0][0] + (p[0][0] - q[0]) / n * d, p[0][1] + (p[0][1] - q[1]) / n * d)] + p
    return p


def outlined(page):
    """The expert runs' centre lines, PDF points: each yellow outline's (the fill and its thin black edge are one
    path, which pdf_outline_lines.py's own main() leaves out); one with more outline than one line has (two runs drawn
    as one shape, meeting) is read by its skeleton, one line per branch. A single
    line's ends are straightened (`square`)."""
    out = []
    for g in page.get_drawings():
        if g['type'] not in ('f', 'fs') or not g.get('fill') or AM.col(g['fill']) != YELLOW \
                or set(k[0] for k in g['items']) == {'re'} or max(g['rect'].width, g['rect'].height) < 12:
            continue
        for sp in OL.subpaths(g):
            c, w = OL.centre(sp)
            one = c and w < 4 and OL.area(OL.outline(sp)) < 1.15 * OL.length(c) * w
            found = [square(OL.centre(sp, by_caps=True)[0], w)] if one else OL.skeleton(sp)
            out += [OL.simplify(q, 0.1) for q in found if OL.length(q) > 3]
    return out


def dots(page):
    """The dotted way down's dots chained: from each end on to the nearest dot left within 9.5 pt, turning no more
    than 75 degrees; lists of centres, PDF points, chains of four dots or more."""
    D = []
    for g in page.get_drawings():
        r = g['rect']
        if g['type'] == 'f' and g.get('fill') and AM.col(g['fill']) == DOT and 2 < max(r.width, r.height) < 3.6 \
                and set(k[0] for k in g['items']) == {'c'}:
            c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
            if all(math.dist(c, q) > 1 for q in D):
                D.append(c)
    left, out = set(range(len(D))), []

    def on(a, b):  # the next dot after a then b
        best = None
        for i in left:
            d = math.dist(D[b], D[i])
            if d > 9.5 or a is not None and turn(D[a], D[b], D[i]) > 75:
                continue
            if best is None or d < best[0]:
                best = (d, i)
        return best and best[1]
    while left:
        chain = [left.pop()]
        for _ in range(2):  # both ways
            while True:
                n = on(chain[-2] if len(chain) > 1 else None, chain[-1])
                if n is None:
                    break
                left.discard(n)
                chain.append(n)
            chain.reverse()
        if len(chain) > 3:
            out.append([D[i] for i in chain])
    return out


def turn(a, b, c):
    """The turn at b going from a to c, degrees."""
    u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
    n = math.hypot(*u) * math.hypot(*v)
    return math.degrees(math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / n)))) if n else 0


def lines(panel, R, W, page):
    """The strokes, the expert runs' outlines and the dots, one pieces.json (ids in that order)."""
    clip = ','.join(map(str, R.CLIP))
    ex = [a for e in SETUP[panel]['exclude'] for a in ('--exclude', ','.join(map(str, e)))]
    s = os.path.join(W, 'strokes.json')
    lo, hi = SETUP[panel]['strokes']
    AM.run('python3', '-I', f'{T}/extract_pdf_vectors.py', PDF, '--clip', clip, '--scale', str(R.SCALE),
           *[a for c in BLUE + BLACK for a in ('--color', c)], '--min-width', str(lo), '--max-width', str(hi), *ex,
           '--out', s)
    w, h = (R.CLIP[2] - R.CLIP[0]) * R.SCALE, (R.CLIP[3] - R.CLIP[1]) * R.SCALE
    raw = [(p['cls'].rstrip('2'), '', [(x * w / 100, y * h / 100) for x, y in p['points']])
           for p in json.load(open(s))['polylines']]
    os.remove(s)
    for cls, kind, found in (('black', 'expert', outlined(page)), ('blue', 'dotted', dots(page))):
        raw += [(cls, kind, [((x - R.CLIP[0]) * R.SCALE, (y - R.CLIP[1]) * R.SCALE) for x, y in c]) for c in found
                if all(AM.in_panel(panel, R, q) for q in (c[0], c[len(c) // 2], c[-1]))]
    raw = [(cls, kind, part) for cls, kind, pts in raw for part in AM.inside_parts(pts, w, h)]
    P = [{'id': i, 'cls': cls, 'lengthPx': round(AM.length(pts)),
          'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in pts], **({kind: True} if kind else {})}
         for i, (cls, kind, pts) in enumerate(raw)]
    json.dump({'_source': R.SOURCE, 'polylines': P}, open(os.path.join(W, 'pieces.json'), 'w'))
    by = {}
    for p in P:
        k = p['cls'] + ''.join(f'/{t}' for t in ('expert', 'dotted') if p.get(t))
        by[k] = by.get(k, 0) + 1
    print(f'  {panel}: {len(P)} pieces {by}')
    return P


def main():
    sys.path.insert(0, HERE)
    top = module('aspen_highlands', os.path.join(HERE, 'resort.py'))
    doc = pymupdf.open(PDF)
    f = os.path.join(ROOT, 'text.json')
    if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(PDF):  # not another edition's
        AM.run('python3', '-I', f'{T}/pdf_labels.py', PDF, '--out', f)
    L = json.load(open(f))
    z = 6  # px per pt of the render the pills are sampled on
    img = AM.page_render(doc[0], z)
    for panel, _name in top.PANELS:
        R = module(f'ah_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
        W = os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        image(R, W)
        P = lines(panel, R, W, doc[0])
        AM.labels(panel, R, W, L, img, z, doc[0], P)


if __name__ == '__main__':
    main()
