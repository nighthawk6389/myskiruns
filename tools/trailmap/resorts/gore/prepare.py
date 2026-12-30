"""Gore Mountain: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/gore/prepare.py      # regen.sh runs it

- Image: the 2025-26 PDF's second page rendered at resort.IMAGE_SCALE over resort.IMAGE_CLIP (the painting; the page
  is one flattened image).
- Painting: the 2022-23 PDF's own image, the painting with nothing printed on it, on the map's grid (resort.AFFINE).
- Lines: the 2022-23 export's strokes in the runs' colours (about 1 pt) and its park orange (1.7-2 pt, blue on this
  season's map, green in Jibland), then the runs painted as white slopes with no line: the middle of each slope
  through slopes.py's points, on the bare painting (tools/trailmap/slope_trace.py), each carrying its run's name.
- Names: the 2022-23 export's outlined names (tools/trailmap/pdf_glyphs.py; letters.json has each shape's letter, read
  once on its contact sheet), the runs' in black and the glades' in brown, less resort.GONE's, plus resort.NEW_LABELS.
- Symbols: its green circles, blue squares and black diamonds, two overlapping one double diamond, likewise.

Writes, in $GORE_WORK (default work/gore): map.png, painting.png, pieces.json, printed.json ({labels, symbols},
2022-23 PDF points).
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
W = os.path.abspath(os.environ.get('GORE_WORK', os.path.join(REPO, 'work/gore')))
PDF = os.path.join(W, 'gore_2025-26.pdf')
OLD = os.path.join(W, 'gore_2022-23.pdf')
LINES = {'blue': (0, 0.48, 0.76), 'green': (0, 0.65, 0.32), 'black': (0.14, 0.12, 0.13), 'freestyle': (0.98, 0.67, 0.3)}
GLYPHS = {'black': (0.14, 0.12, 0.13), 'brown': (0.31, 0.29, 0.2), 'blue': (0, 0.48, 0.76), 'green': (0, 0.65, 0.32)}
CLS = {'circle': 'green', 'square': 'blue', 'diamond': 'black', 'double-diamond': 'black'}


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def rgb(c):
    return ','.join(str(v) for v in c)


def px(p):
    a = R.AFFINE
    return a[0] * p[0] + a[1] * p[1] + a[2], a[3] * p[0] + a[4] * p[1] + a[5]


def pt(q):
    """Map px -> 2022-23 page points (the affine inverted)."""
    a, b, c, d, e, f = R.AFFINE
    det = a * e - b * d
    x, y = q[0] - c, q[1] - f
    return [round((e * x - b * y) / det, 3), round((a * y - d * x) / det, 3)]


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        s = R.IMAGE_SCALE
        pymupdf.open(PDF)[1].get_pixmap(matrix=pymupdf.Matrix(s, s), clip=pymupdf.Rect(R.IMAGE_CLIP), alpha=False).save(out)
    return Image.open(out).size


def painting(size):
    """The 2022-23 page's one image, the bare painting, warped onto the map."""
    out = os.path.join(W, 'painting.png')
    d = pymupdf.open(OLD)
    info = max(d[0].get_image_info(xrefs=True), key=lambda i: i['width'])
    pm = pymupdf.Pixmap(d, info['xref'])
    if pm.colorspace.n != 3 or pm.alpha:
        pm = pymupdf.Pixmap(pymupdf.csRGB, pm)
    src = np.frombuffer(pm.samples, np.uint8).reshape(pm.h, pm.w, 3)
    x0, y0, x1, y1 = info['bbox']
    a, b, c, d_, e, f = R.AFFINE
    sx, sy = (x1 - x0) / pm.w, (y1 - y0) / pm.h
    M = np.array([[a * sx, b * sy, a * x0 + b * y0 + c], [d_ * sx, e * sy, d_ * x0 + e * y0 + f]])
    Image.fromarray(cv2.warpAffine(src, M, size, flags=cv2.INTER_AREA)).save(out)
    return out


def lines(size, bare):
    f = os.path.join(W, 'pieces.json')
    args = ['python3', '-I', f'{T}/extract_pdf_vectors.py', OLD, '--clip=' + rgb(R.CLIP), '--scale', str(R.SCALE),
            '--min-width', '0.8', '--max-width', '2.05', '--min-length', '4', '--out', f]
    for cls, c in LINES.items():
        args += ['--color', f'{cls}={rgb(c)}']
    print(' ', run(*args).strip().splitlines()[-1].replace(W + '/', ''))
    doc = json.load(open(f))
    P = doc['polylines'] if isinstance(doc, dict) else doc
    for p in P:
        if p['cls'] == 'freestyle':
            x, y = p['points'][0][0] * size[0] / 100, p['points'][0][1] * size[1] / 100
            p['cls'] = 'green' if any(math.dist((x, y), q) < 20 for q in R.GREEN_PARK) else 'blue'
    S = Slopes(bare)
    for name, pts in SLOPES:
        q = [list(p) for p in pts] if name in OPEN else S.trace(pts)
        P.append({'id': len(P), 'cls': CLS[R.RATING[name]], 'name': name,
                  'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:]))),
                  'points': [[round(x * 100 / size[0], 3), round(y * 100 / size[1], 3)] for x, y in q]})
    json.dump(doc, open(f, 'w'))
    print(f'  {len(SLOPES)} slopes traced')


def printed():
    g, raw = os.path.join(W, 'glyphs.json'), os.path.join(W, 'labels_raw.json')
    args = ['python3', '-I', f'{T}/pdf_glyphs.py', 'collect', OLD, '--out', g, *R.COLLECT]
    for cls, c in GLYPHS.items():
        args += ['--color', f'{cls}={rgb(c)}']
    run(*args)
    run('python3', '-I', f'{T}/pdf_glyphs.py', 'labels', OLD, '--glyphs', g, '--letters',
        os.path.join(HERE, 'letters.json'), '--out', raw, '--square', 'blue', '--diamond', 'black', '--circle', 'green',
        '--rect-squares', '--any-circles')
    d = json.load(open(raw))
    labels, syms = d['labels'], d['symbols']
    for lab in labels:
        for a, b in R.SPACES:  # a space read inside a word
            lab['text'] = lab['text'].replace(a, b)
    # two diamonds overlapping, one fill of eight straight sides alike in length (a T's are not)
    syms += [{'t': 'double-diamond', 'c': x['c'], 'color': 'black', 'seq': x['seq']}
             for x in json.load(open(g))['glyphs'] if x['col'] == 'black' and x['kinds'] == 'l' * 8
             and max(x['sig']) < 2 * min(x['sig'])]

    # a name drawn twice a pixel apart (Wild Air), once
    labels = [lab for i, lab in enumerate(labels) if not any(
        o['text'] == lab['text'] and math.dist(o['c'], lab['c']) < 3 for o in labels[:i])]

    def gone(l, listed):
        return any(l['text'] == t and math.dist(px(l['c']), q) < 40 for t, q in listed)
    keep = [lab for lab in labels if not gone(lab, R.GONE['labels'])]
    assert len(labels) - len(keep) == len(R.GONE['labels']), 'GONE: a label not found'
    left = [s for s in syms if not any(math.dist(px(s['c']), q) < 6 for q in R.GONE['symbols'])]
    assert len(syms) - len(left) == len(R.GONE['symbols']), 'GONE: a symbol not found'
    for text, a, b in R.NEW_LABELS:
        k = len(text.replace(' ', ''))
        pts = [pt((a[0] + (b[0] - a[0]) * i / (k - 1), a[1] + (b[1] - a[1]) * i / (k - 1))) for i in range(k)]
        keep.append({**keep[0], 'text': text, 'pts': pts, 'color': 'brown' if 'GLADE' in text else 'black', 'seq': 10 ** 6 + len(keep),
                     'c': pt(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))})
    left += [{'t': t, 'c': pt(q), 'color': CLS[t], 'seq': 0} for t, q in R.NEW_SYMBOLS]
    for lab in keep:  # the names' black and brown are no rating: a glade's is brown
        lab.update(glade=lab['color'] == 'brown', color='name')
    json.dump({'labels': keep, 'symbols': left}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(keep)} labels, {len(left)} symbols')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    size = image()
    lines(size, painting(size))
    printed()
