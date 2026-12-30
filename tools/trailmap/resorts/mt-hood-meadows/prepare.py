"""Mt. Hood Meadows: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/mt-hood-meadows/prepare.py      # regen.sh runs it

- Image: the 2026-27 map, a 6000 x 5100 px JPEG (resort.REG: where the 2025-26 page lies on it), from its legend's
  right edge, at resort.SCALE px per point of that page (resort.CLIP): the grid everything else is on.
- Lines: the 2025-26 PDF's (page 2, the map) 0.69 pt strokes in the runs' green, blue and black (the 2.78 pt green dots are uphill routes, the
  2.78 pt black dots the area's boundary; lifts are maroon dashes; the legend left out). The 2026-27 map redrew some twenty of them a little: resort.REDRAWN's are
  routed along the image's own line (tools/trailmap/route_trace.py), the others lie on it as they are
  (checks/redrawn.py measures it).
- Names: outlined glyphs in the map's near-black (tools/trailmap/pdf_glyphs.py; each shape's letter, read once on
  its contact sheets, is in letters.json here: Beaver Creek's, the same font, and the shapes this map adds; one
  name's glyphs, Memorial Bowl's, a shade darker), and the one name set as text (Dallas Bowl, pdf_labels.py); each
  run's symbol is printed on its line by the name: green circles, blue squares, black diamonds with rounded corners
  (two overlapping in one fill: a double diamond). The names the 2026-27 map moved, with their symbols:
  resort.MOVED; the one it dropped: resort.GONE.

Writes, in $MT_HOOD_MEADOWS_WORK (default work/mt-hood-meadows): map.png, pieces.json, glyphs.json, printed.json
({labels, symbols}, PDF points).
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, HERE)
sys.path.insert(1, T)
from resort import CLIP, GONE, MOVED, REDRAWN, REG, SCALE, SIZE  # noqa: E402
from route_trace import Router, simplify  # noqa: E402

Image.MAX_IMAGE_PIXELS = None

W = os.path.abspath(os.environ.get('MT_HOOD_MEADOWS_WORK', os.path.join(REPO, 'work/mt-hood-meadows')))
PDF = os.path.join(W, 'hood_2025-26.pdf')
JPG = os.path.join(W, 'hood_2026-27.jpg')
PAGE = 1
LETTERS = os.path.join(HERE, 'letters.json')

GREEN, BLUE, DARK = (0, 0.65, 0.32), (0, 0.61, 0.86), (0.14, 0.12, 0.13)
DARKER = (0, 0.09, 0.06)  # one name's glyphs (Memorial Bowl's) are a shade darker than the others'
LINES = {'green': GREEN, 'blue': BLUE, 'black': DARK}
LEGEND = (1150, 900, 1440, 1224)  # PDF points: the map key's box


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def rgb(c):
    return ','.join(str(v) for v in c)


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        (sx, x0), (sy, y0) = REG
        box = (x0 + sx * CLIP[0], y0 + sy * CLIP[1], x0 + sx * CLIP[2], y0 + sy * CLIP[3])
        Image.open(JPG).convert('RGB').resize(SIZE, Image.LANCZOS, box=box).save(out)


def lines():
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--page', str(PAGE), '--clip', ','.join(map(str, CLIP)),
            '--scale', str(SCALE), '--min-width', '0.6', '--max-width', '0.8', '--min-length', '1',
            '--exclude', ','.join(map(str, LEGEND)), '--out', os.path.join(W, 'pieces.json')]
    for cls, c in LINES.items():
        args += ['--color', f'{cls}={rgb(c)}']
    print(' ', run(*args).strip().replace(W + '/', ''))


def centred(mask, path):
    """A routed path on the middle of its line (the router's hugs the line's inner edge in a bend): every 2 px of it
    moved to the middle of the line's pixels around it, smoothed."""
    pts = [path[0]]
    for u, v in zip(path, path[1:]):
        n = max(1, round(math.dist(u, v) / 2))
        pts += [(u[0] + (v[0] - u[0]) * k / n, u[1] + (v[1] - u[1]) * k / n) for k in range(1, n + 1)]
    out = []
    for x, y in pts:
        i, j = round(x), round(y)
        ys, xs = np.nonzero(mask[max(0, j - 4):j + 5, max(0, i - 4):i + 5])
        out.append((xs.mean() + max(0, i - 4), ys.mean() + max(0, j - 4)) if len(xs) > 8 else (x, y))
    out = [out[0]] + [tuple(sum(p[k] for p in out[i - 1:i + 2]) / 3 for k in (0, 1)) for i in range(1, len(out) - 1)
                      ] + [out[-1]]
    return simplify(out, 0.6)


def redrawn():
    """The lines the 2026-27 map redrew: each piece resort.REDRAWN names by its old ends, along the image's own line."""
    f = os.path.join(W, 'pieces.json')
    d = json.load(open(f))
    w, h = SIZE
    router = Router(os.path.join(W, 'map.png'))
    for cls, a, b, way in REDRAWN:
        ends = [(p, [(p['points'][k][0] * w / 100, p['points'][k][1] * h / 100) for k in (0, -1)])
                for p in d['polylines'] if p['cls'] == cls]
        p, (e0, e1) = min(ends, key=lambda t: math.dist(t[1][0], a) + math.dist(t[1][1], b))
        assert math.dist(e0, a) + math.dist(e1, b) < 6, (cls, a, b, 'no piece with these ends', e0, e1)
        path = centred(router.M[cls], router.route(cls, way))
        p['points'] = [[round(100 * x / w, 2), round(100 * y / h, 2)] for x, y in path]
        p['lengthPx'] = round(sum(math.dist(u, v) for u, v in zip(path, path[1:])))
    json.dump(d, open(f, 'w'))
    print(f'  {len(REDRAWN)} lines routed along the 2026-27 map')


def moved(labs, syms):
    """The names the 2026-27 map moved (resort.MOVED: the new line of their letters, first to last, or how
    far they moved; and their symbol's old and new place, map px) and dropped (resort.GONE), on their new places."""
    def pt(q):
        return [round(CLIP[0] + q[0] / SCALE, 2), round(CLIP[1] + q[1] / SCALE, 2)]

    def near(q):
        s = min(syms, key=lambda s: math.dist(s['c'], pt(q)))
        assert math.dist(s['c'], pt(q)) < 2, (q, 'no symbol there')
        return s

    for text, sym in GONE:
        labs[:] = [lab for lab in labs if lab['text'] != text]
        syms.remove(near(sym))
    for text, way, old, new in MOVED:
        lab, = [lab for lab in labs if lab['text'] == text]
        n = len(lab['pts'])
        if isinstance(way, tuple):
            lab['pts'] = [[p[j] + way[j] / SCALE for j in (0, 1)] for p in lab['pts']]
        else:
            run = [0]
            for u, v in zip(way, way[1:]):
                run.append(run[-1] + math.dist(u, v))
            lab['pts'] = []
            for i in range(n):  # the letters evenly along the new line
                t = run[-1] * i / (n - 1)
                k = next(k for k in range(1, len(run)) if run[k] >= t - 1e-9)
                s = (t - run[k - 1]) / (run[k] - run[k - 1])
                lab['pts'].append(pt([way[k - 1][j] + s * (way[k][j] - way[k - 1][j]) for j in (0, 1)]))
        lab['pts'] = [[round(v, 2) for v in p] for p in lab['pts']]
        lab['c'] = [round(sum(p[j] for p in lab['pts']) / n, 1) for j in (0, 1)]
        if isinstance(old, str):
            syms.append({**next(s for s in syms if s['t'] == old), 'c': pt(new)})
        elif old:
            near(old)['c'] = pt(new)


def glyphs():
    args = ['python3', f'{T}/pdf_glyphs.py', 'collect', PDF, '--page', str(PAGE), '--out',
            os.path.join(W, 'glyphs.json'), '--max-size', '12', '--exclude', ','.join(map(str, LEGEND)),
            '--exclude', f'0,0,{CLIP[0]},{CLIP[3]}']
    for cls, c in (('black', DARK), ('black', DARKER), ('blue', BLUE), ('green', GREEN)):
        args += ['--color', f'{cls}={rgb(c)}']
    print(' ', run(*args).strip())


def labels():
    f = os.path.join(W, 'glyph_labels.json')
    print(' ', run('python3', f'{T}/pdf_glyphs.py', 'labels', PDF, '--glyphs', os.path.join(W, 'glyphs.json'),
                   '--letters', LETTERS, '--out', f, '--square', 'blue', '--diamond', 'black', '--circle', 'green',
                   '--turned', 'nu', '--turned-hole', '69', '--rounded', '--overlapped-doubles'
                   ).strip().replace('\n', '\n  '))
    d = json.load(open(f))
    x0, y0, x1, y1 = CLIP
    labs = [{**lab, 'font': 'glyph'} for lab in d['labels'] if x0 <= lab['c'][0] <= x1 and y0 <= lab['c'][1] <= y1]
    f = os.path.join(W, 'text_labels.json')
    run('python3', '-I', f'{T}/pdf_labels.py', PDF, '--page', str(PAGE), '--out', f)
    for lab in json.load(open(f)):  # the one name set as text (Dallas Bowl's, in the names' near-black)
        if lab['font'].startswith('FuturaPTCond-Medium') and x0 <= lab['c'][0] <= x1 and y0 <= lab['c'][1] <= y1:
            labs.append({'text': ' '.join(lab['text'].split()), 'font': lab['font'], 'size': lab['size'],
                         'seq': lab['seq'], 'color': 'black', 'pts': lab['pts'], 'c': lab['c']})
    os.remove(f)
    syms = [s for s in d['symbols'] if x0 <= s['c'][0] <= x1 and y0 <= s['c'][1] <= y1]
    moved(labs, syms)
    json.dump({'labels': labs, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(labs)} labels, {len(syms)} symbols')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    image()
    lines()
    redrawn()
    glyphs()
    if os.path.exists(LETTERS):
        labels()
