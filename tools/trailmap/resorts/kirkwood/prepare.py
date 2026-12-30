"""Kirkwood: the map image, the runs' lines, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/kirkwood/prepare.py      # regen.sh runs it

- Painting: the PDF embeds James Niehues's painting 2100 px wide; the 2022-23 PDF has the same picture 8490 px wide
  (it registers on it within 0.4 px: resort.OLD_AFFINE). painting.png is that one on this season's image, 4 px for 1.
- Image: the page's map part at resort.SCALE px/pt with that painting in place of its own (matte_pdf_layer.py
  --replace).
- Lines: the map draws none. Where a run is a white slope between trees, the middle of the slope through slopes.py's
  points, on the bare painting (slope_trace.py), on open slopes the points themselves; each line carries its run's
  name (resort.GROUPED).
- Names: outlined black letters (pdf_glyphs.py; letters.json has each shape's letter, read once on its contact sheet).
- Symbols: black diamonds (rounded: two lines, two curves; two side by side a double), blue squares, green circles.

Writes, in $KIRKWOOD_WORK (default work/kirkwood): painting.png, map.png, bare.png (the painting on the map's grid),
pieces.json, printed.json ({labels, symbols}, PDF points).
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path[:0] = [HERE, T]
import resort as R  # noqa: E402
from slope_trace import Slopes  # noqa: E402
from slopes import OPEN, SLOPES  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
W = os.path.abspath(os.environ.get('KIRKWOOD_WORK', os.path.join(REPO, 'work/kirkwood')))
PDF = os.path.join(W, 'kirkwood_2025-26.pdf')
OLD = os.path.join(W, 'kirkwood_2022-23.pdf')
GLYPHS = {'black': (0, 0, 0), 'blue': (0, 0.54, 0.81), 'green': (0, 0.65, 0.32)}
CLS = {'circle': 'green', 'square': 'blue', 'diamond': 'black', 'double-diamond': 'black'}
UP = 4  # painting.png's px per px of the PDF's own painting


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def rgb(c):
    return ','.join(str(v) for v in c)


def embedded(pdf):
    """A page's largest image: (xref, BGR array, its place on the page)."""
    d = pymupdf.open(pdf)
    info = max(d[0].get_image_info(xrefs=True), key=lambda i: i['width'] * i['height'])
    pm = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(d, info['xref']))
    return info['xref'], np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, 3)[:, :, ::-1], info['bbox']


def paint():
    """painting.png, map.png and bare.png; the map's size."""
    xref, new, box = embedded(PDF)
    painting, out, bare = (os.path.join(W, f) for f in ('painting.png', 'map.png', 'bare.png'))
    if not all(map(os.path.exists, (painting, out, bare))) or os.environ.get('IMAGES'):
        _x, old, _b = embedded(OLD)
        h, w = new.shape[0] * UP, new.shape[1] * UP

        def scaled(sx, sy):  # pixel centres
            return np.array([[sx, 0, sx / 2 - 0.5], [0, sy, sy / 2 - 0.5], [0, 0, 1]])
        q = R.OLD_QUARTER
        M = scaled(UP, UP) @ np.array([*np.reshape(R.OLD_AFFINE, (2, 3)), (0, 0, 1)]) \
            @ scaled(q[0] / old.shape[1], q[1] / old.shape[0])
        base = cv2.resize(new, (w, h), interpolation=cv2.INTER_LANCZOS4)  # the sky above the older one's top edge
        im = cv2.warpAffine(old, M[:2], (w, h), dst=base, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_TRANSPARENT)
        cv2.imwrite(painting, im)
        run('python3', '-I', f'{T}/matte_pdf_layer.py', '--pdf', PDF, '--out', out, '--scale', str(R.SCALE),
            '--clip', rgb(R.CLIP), '--replace', f'{xref}={painting}')
        k = R.SCALE * (box[2] - box[0]) / w
        m = R.SCALE * (box[3] - box[1]) / h
        A = np.array([[k, 0, R.SCALE * (box[0] - R.CLIP[0])], [0, m, R.SCALE * (box[1] - R.CLIP[1])]])
        cv2.imwrite(bare, cv2.warpAffine(im, A, Image.open(out).size, flags=cv2.INTER_AREA))
    return Image.open(out).size, bare


def lines(size, bare):
    S, P = Slopes(bare), []
    for name, pts, straight in [(*s, False) for s in SLOPES] + [(*s, True) for s in OPEN]:
        q = S.trace(pts, straight)
        P.append({'id': len(P), 'cls': CLS[R.RATING[name]], 'name': name,
                  'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:]))),
                  'points': [[round(x * 100 / size[0], 3), round(y * 100 / size[1], 3)] for x, y in q]})
    json.dump({'image': {'width': size[0], 'height': size[1]}, 'polylines': P},
              open(os.path.join(W, 'pieces.json'), 'w'))
    print(f'  {len(P)} slopes traced')


def printed():
    g, raw = os.path.join(W, 'glyphs.json'), os.path.join(W, 'labels_raw.json')
    args = ['python3', '-I', f'{T}/pdf_glyphs.py', 'collect', PDF, '--out', g, '--max-size', '14']
    for b in R.EXCLUDE:
        args.append('--exclude=' + rgb(b))
    for cls, c in GLYPHS.items():
        args += ['--color', f'{cls}={rgb(c)}']
    run(*args)
    run('python3', '-I', f'{T}/pdf_glyphs.py', 'labels', PDF, '--glyphs', g, '--letters',
        os.path.join(HERE, 'letters.json'), '--out', raw, '--space', '2.2')
    labels = json.load(open(raw))['labels']
    for lab in labels:
        t = lab['text'].replace('’', "'")
        if t.replace('l', '').upper() == t.replace('l', ''):  # in capitals the shape read as l is an I
            t = t.replace('l', 'I')
        lab.update(text=t, color='name')
    syms, dia = [], []
    for x in json.load(open(g))['glyphs']:
        w, h = x['rect'][2] - x['rect'][0], x['rect'][3] - x['rect'][1]
        side = math.sqrt(area(x['pts']))
        if x['col'] == 'black' and is_diamond(x, side):
            dia.append(x)
        elif x['col'] == 'blue' and (x['kinds'] == 'llll' and 7 < side < 9 or x['kinds'] == 'l' and w > 7):  # (l: 're')
            syms.append({'t': 'square', 'c': x['c'], 'color': 'blue', 'seq': x['seq']})
        elif x['col'] == 'green' and set(x['kinds']) == {'c'} and 0.9 < w / h < 1.1 and w > 6:
            syms.append({'t': 'circle', 'c': x['c'], 'color': 'green', 'seq': x['seq']})
    while dia:
        x = dia.pop(0)
        y = min(dia, key=lambda o: math.dist(o['c'], x['c']), default=None)
        if y and math.dist(y['c'], x['c']) < 8.5:
            dia.remove(y)
            syms.append({'t': 'double-diamond', 'c': [(x['c'][i] + y['c'][i]) / 2 for i in (0, 1)], 'color': 'black',
                         'seq': x['seq']})
        else:
            syms.append({'t': 'diamond', 'c': x['c'], 'color': 'black', 'seq': x['seq']})
    json.dump({'labels': labels, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    n = {t: sum(s['t'] == t for s in syms) for t in CLS}
    print(f'  {len(labels)} labels, {len(syms)} symbols {n}')


def area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def is_diamond(x, side):
    """A black fill of two lines and two curves (its corners rounded off); the lifts' dots are four curves."""
    return x['kinds'] == 'lccl' and 5 < side < 8.5


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    size, bare = paint()
    lines(size, bare)
    printed()
