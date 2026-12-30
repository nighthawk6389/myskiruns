"""Panorama: the map images, line pieces, printed names and symbols of its two panels, from the trail map PDF, for
tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/panorama/prepare.py      # regen.sh runs it

One PDF page holds the whole mountain and, framed above it, the Taynton Bowl from its other side. Each is a panel
(resort.py PANELS; each one's settings in panels/<panel>/resort.py, its files in work/panorama/<panel>/).

- Images: the page rendered at each panel's SCALE over its CLIP, its painting (2.1 px/pt) resampled first
  (matte_pdf_layer.py --resample). In the main panel the logos, the legend and the boxes give way to the painting
  under them (COVER).
- Lines: strokes 1.16 pt wide (the bowl's 1.24) in the trail colours (tools/trailmap/extract_pdf_vectors.py). The dots
  along some runs are the resort's "signature tours", drawn beside the runs' own lines: left out.
- Names: live text (tools/trailmap/pdf_labels.py), the font and colours of the runs' names. A name in two lines is two
  objects (resort.py JOIN).
- Symbols: small fills in the names' colours: four curves the circle, a blue square, a black one the diamond, and an
  outline of eight sides the double diamond.

Writes, per panel in $PANORAMA_WORK/<panel> (default work/panorama): map.png, pieces.json, printed.json (labels, PDF
points), symbols.json (map px); and labels.json (the whole page) in the folder itself.
"""
import importlib.util
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('PANORAMA_WORK', os.path.join(REPO, 'work/panorama')))
PDF = os.path.join(ROOT, 'map.pdf')
sys.path.insert(0, HERE)
from resort import PANELS  # noqa: E402

COLOURS = {'green': [(0.24, 0.71, 0.29)], 'blue': [(0.12, 0.58, 0.82), (0.12, 0.58, 0.83)],
           'black': [(0.01, 0.02, 0.02), (0.14, 0.12, 0.13), (0.13, 0.12, 0.12)]}
CLASS = {c: k for k, cs in COLOURS.items() for c in cs}
PAINTINGS = {'main': [414], 'taynton-bowl': [668, 669]}  # the paintings' images (xref)
# the main panel painted over, PDF points: the Monster X box, the medals, the legend, the frame's pointer, the logos
COVER = [(0, 540, 338, 700), (0, 828, 323, 904), (0, 934, 326, 1340), (456, 470, 494, 600), (1190, 470, 1420, 548)]


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'pan_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


def col(c):
    return tuple(round(v, 2) for v in c)


def painted(im, R):
    """The main panel with nothing but the painting in COVER."""
    d = pymupdf.open(PDF)
    xref = PAINTINGS['main'][0]
    r, pm = d[0].get_image_rects(xref)[0], pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(d, xref))
    paint, (x0, y0, _x1, _y1) = Image.frombytes('RGB', (pm.width, pm.height), pm.samples), R.CLIP
    f = paint.width / r.width
    for a, b, c, e in COVER:
        a, b = max(a, x0), max(b, y0)
        box = [round((a - x0) * R.SCALE), round((b - y0) * R.SCALE), min(im.width, round((c - x0) * R.SCALE)),
               min(im.height, round((e - y0) * R.SCALE))]
        if box[2] <= box[0] or box[3] <= box[1]:
            continue
        src = ((x0 + box[0] / R.SCALE - r.x0) * f, (y0 + box[1] / R.SCALE - r.y0) * f,
               (x0 + box[2] / R.SCALE - r.x0) * f, (y0 + box[3] / R.SCALE - r.y0) * f)
        im.paste(paint.resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS, box=src), box[:2])
    return im


def image(panel, R, W):
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return
    args = [a for x in PAINTINGS[panel] for a in ('--resample', str(x))]
    print(run('python3', f'{T}/matte_pdf_layer.py', '--pdf', PDF, '--out', out, '--scale', str(R.SCALE), '--clip',
              ','.join(map(str, R.CLIP)), *args).strip())
    if panel == 'main':
        painted(Image.open(out).convert('RGB'), R).save(out)


def trim(path):
    """Cut a line that runs on past the image's edge (Turnpike 1 and the Taynton Trail, right of the inset) at the edge."""
    d = json.load(open(path))
    for p in d['polylines']:
        pts = p['points']
        for end in (0, -1):
            step = 1 if end == 0 else -1
            while len(pts) > 1 and not on_image(pts[end]):
                a, b = pts[end + step], pts[end]  # the edge is crossed between them, or before a
                if not on_image(a):
                    pts.pop(end)
                    continue
                t = min((lim - a[k]) / (b[k] - a[k]) for k in (0, 1) for lim in (0, 100) if b[k] != a[k]
                        and (b[k] - lim) * (lim - a[k]) >= 0 and not 0 <= b[k] <= 100)
                pts[end] = [round(a[k] + t * (b[k] - a[k]), 3) for k in (0, 1)]
    json.dump(d, open(path, 'w'))


def on_image(p):
    return -1e-9 <= p[0] <= 100 + 1e-9 and -1e-9 <= p[1] <= 100 + 1e-9


def lines(panel, R, W):
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', ','.join(map(str, R.CLIP)), '--scale',
            str(R.SCALE), '--min-width', '1.1', '--max-width', '1.3', '--min-length', '0.8', '--out',
            os.path.join(W, 'pieces.json')]
    for cls, cs in COLOURS.items():
        for c in cs:
            args += ['--color', f'{cls}={",".join(map(str, c))}']
    print(f'  {panel}: {run(*args).strip().splitlines()[-1]}')
    trim(os.path.join(W, 'pieces.json'))


def labels(panel, R, W, L):
    out = [lab for lab in L if lab['font'] == 'GloberxBold' and 4 < lab['size'] < 4.9 and col(lab['color']) in CLASS
           and inside(lab['c'], R.CLIP)]
    json.dump(out, open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    print(f'  {panel}: {len(out)} text objects')


def symbols(panel, R, W):
    out = []
    for g in pymupdf.open(PDF)[0].get_drawings():
        cls, r = CLASS.get(col(g['fill'])) if g['type'] != 's' and g['fill'] else None, g['rect']
        c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        if not cls or not 2.5 < max(r.width, r.height) < 8.5 or not inside(c, R.CLIP) \
                or panel == 'main' and any(inside(c, b) for b in COVER):
            continue
        kinds = ''.join(i[0] for i in g['items'])
        t = {('green', 'cccc'): 'circle', ('blue', 'llll'): 'square', ('blue', 're'): 'square',
             ('black', 'llll'): 'diamond', ('black', 're'): 'diamond', ('black', 'l' * 8): 'double-diamond'}.get((cls, kinds))
        if kinds == 'llll':  # an access arrow is a black quadrilateral too, but its sides differ
            sides = [math.dist(i[1], i[2]) for i in g['items']]
            t = t if max(sides) < 1.3 * min(sides) else None
        if t:
            out.append({'type': t, 'src': [round((c[0] - R.CLIP[0]) * R.SCALE, 1), round((c[1] - R.CLIP[1]) * R.SCALE, 1)],
                        'sizePt': round(max(r.width, r.height), 2)})
        elif min(r.width, r.height) > 2.5:
            print(f'  {panel}: another small {cls} fill at {[round(v) for v in c]}: {kinds}')
    json.dump(out, open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
    print(f'  {panel}: symbols', {k: sum(s['type'] == k for s in out) for k in sorted({s['type'] for s in out})})


if __name__ == '__main__':
    f = os.path.join(ROOT, 'labels.json')
    run('python3', f'{T}/pdf_labels.py', PDF, '--out', f)
    L = json.load(open(f))
    for panel, _name in PANELS:
        os.makedirs(os.path.join(ROOT, panel), exist_ok=True)
    with ThreadPoolExecutor() as ex:  # the slow part: both panels at once
        list(ex.map(lambda p: image(p[0], settings(p[0]), os.path.join(ROOT, p[0])), PANELS))
    for panel, _name in PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        lines(panel, R, W)
        labels(panel, R, W, L)
        symbols(panel, R, W)
