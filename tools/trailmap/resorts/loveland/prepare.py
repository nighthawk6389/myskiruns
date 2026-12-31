"""Loveland: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/loveland/prepare.py      # regen.sh runs it

- Image: the season's map is a 1920 x 960 px JPEG. The 2015-16 PDF's page is the same artwork, sharper: it is rendered
  in the JPEG's frame (resort.REG) and its colours fitted to the JPEG's (a cubic in r, g, b), and wherever the two
  differ (42 regions: the insets, new labels and symbols, lifts replaced since) the JPEG's own pixels are laid over it.
  So the map shows this season's edition everywhere, and the painting, lines and names it shares with the old one sharp.
- Lines: the page's 1.5 pt strokes in the runs' green, blue and black (extract_pdf_vectors.py).
- Names: the page's text (pdf_labels.py), each name's copy in its run's colour (it is drawn twice, a halo pass first);
  the ones the JPEG moved, renamed or added: resort.GONE, ADDED.
- Symbols: the JPEG's, resort.SYMBOLS.

Writes, in $LOVELAND_WORK (default work/loveland): map.png, regions.json (where the editions differ, JPEG px),
pieces.json, printed.json (PDF points).
"""
import json
import os
import subprocess
import sys

import numpy as np
import pymupdf
from PIL import Image, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, HERE)
from resort import ADDED, CLIP, GONE, INSETS, JPG_SIZE, REG, SCALE, SIZE, SYMBOLS  # noqa: E402

W = os.path.abspath(os.environ.get('LOVELAND_WORK', os.path.join(REPO, 'work/loveland')))
PDF = os.path.join(W, 'loveland_2015-16.pdf')
JPG = os.path.join(W, 'loveland_2025-26.jpg')
GREEN, BLUE, DARK = (0, 0.65, 0.32), (0, 0.6, 0.86), (0.14, 0.12, 0.13)
COLOURS = {'green': GREEN, 'blue': BLUE, 'black': DARK}


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def page(scale, size, x0, y0):
    """The PDF's page at scale px per pt, from its point (x0, y0)."""
    pix = pymupdf.open(PDF)[0].get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False)
    im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    return im.transform(size, Image.AFFINE, (1, 0, x0 * scale, 0, 1, y0 * scale), Image.BICUBIC, fillcolor='white')


def cubic(px):
    r, g, b = (px.reshape(-1, 3) / 255.0).T
    return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, r * b, g * b, r**3, g**3, b**3, r * g * b], 1)


def blurred(im, r):
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(float)


def image():
    a, b, c, d, e, f = REG
    x0, y0 = CLIP[:2]
    old = page(SCALE, SIZE, x0, y0)
    # the JPEG in the map's frame
    new = Image.open(JPG).convert('RGB').transform(
        SIZE, Image.AFFINE, (a / SCALE, b / SCALE, a * x0 + b * y0 + c, d / SCALE, e / SCALE, d * x0 + e * y0 + f),
        Image.BICUBIC)
    # compared at the JPEG's own size
    o1, n1 = old.resize(JPG_SIZE, Image.LANCZOS), new.resize(JPG_SIZE, Image.LANCZOS)
    X, Y = cubic(np.asarray(o1).astype(float)), np.asarray(n1).astype(float).reshape(-1, 3)
    keep = np.ones(len(X), bool)
    for _ in range(4):  # the colours the two agree on
        fit = np.linalg.lstsq(X[keep][::7], Y[keep][::7], rcond=None)[0]
        err = np.abs(X @ fit - Y).max(1)
        keep = err < max(20, np.percentile(err, 80))

    def colours(px):
        return np.clip(cubic(px) @ fit, 0, 255).reshape(px.shape)
    diff = np.abs(colours(blurred(o1, 1.2)) - blurred(n1, 1.2)).max(2)
    m = ndimage.median_filter((diff > 38).astype('uint8'), 3) > 0
    lab, _n = ndimage.label(ndimage.binary_dilation(m, iterations=5))
    mask, regions = np.zeros(m.shape, bool), []
    for i, s in enumerate(ndimage.find_objects(lab), 1):
        at = (lab[s] == i) & m[s]
        n = int(at.sum())
        if n >= 120 or n >= 25 and np.percentile(diff[s][at], 90) > 70:
            mask[s] |= lab[s] == i
            regions.append([s[1].start, s[0].start, s[1].stop, s[0].stop])
    for x0, y0, x1, y1 in INSETS:
        mask[y0:y1, x0:x1] = True
    json.dump(regions, open(os.path.join(W, 'regions.json'), 'w'))
    alpha = Image.fromarray((mask * 255).astype('uint8')).resize(SIZE, Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))
    alpha = np.asarray(alpha).astype(float)[..., None] / 255
    out = colours(np.asarray(old).astype(float)) * (1 - alpha) + np.asarray(new).astype(float) * alpha
    Image.fromarray(np.round(out).astype('uint8')).save(os.path.join(W, 'map.png'))
    print(f'  map {SIZE[0]} x {SIZE[1]} px; the editions differ in {len(regions)} regions, {mask.mean():.1%} of it')


def lines():
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', ','.join(map(str, CLIP)), '--scale', str(SCALE),
            '--min-width', '1.4', '--max-width', '1.6', '--min-length', '6', '--max-icon', '14',
            '--out', os.path.join(W, 'pieces.json')]
    for cls, c in COLOURS.items():
        args += ['--color', f'{cls}={",".join(map(str, c))}']
    print(' ', run(*args).strip().replace(W + '/', ''))


def pt(x, y):
    """A point of the JPEG, in PDF points."""
    a, b, c, d, e, f = REG
    det = a * e - b * d
    return [round((e * (x - c) - b * (y - f)) / det, 2), round((a * (y - f) - d * (x - c)) / det, 2)]


def labels():
    f = os.path.join(W, 'text_labels.json')
    run('python3', '-I', f'{T}/pdf_labels.py', PDF, '--out', f)
    labs = []
    for lab in json.load(open(f)):
        cls = next((k for k, c in COLOURS.items() if max(abs(u - v) for u, v in zip(c, lab['color'])) < 0.02), None)
        text = ' '.join(lab['text'].replace('‘', "'").replace('’', "'").split())
        if cls is None or text in GONE or lab['size'] not in (10.5, 11.0) or len(text) < 2:
            continue  # (a third copy of one name is drawn letter by letter)
        if any(q['text'] == text and abs(q['c'][0] - lab['c'][0]) + abs(q['c'][1] - lab['c'][1]) < 3 for q in labs):
            continue  # the halo pass
        labs.append({'text': text, 'font': lab['font'], 'size': lab['size'], 'seq': lab['seq'], 'color': cls,
                     'pts': lab['pts'], 'c': lab['c']})
    for text, cls, way in ADDED:
        (xa, ya), (xb, yb) = way
        n = len(text.replace(' ', ''))
        pts = [pt(xa + (xb - xa) * i / (n - 1), ya + (yb - ya) * i / (n - 1)) for i in range(n)]
        labs.append({'text': text, 'font': 'JPEG', 'size': 11.0, 'seq': 99999, 'color': cls, 'pts': pts,
                     'c': pt((xa + xb) / 2, (ya + yb) / 2)})
    syms = [{'t': t, 'c': pt(x, y)} for t, x, y in SYMBOLS]
    json.dump({'labels': labs, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(labs)} labels, {len(syms)} symbols')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    if not os.path.exists(os.path.join(W, 'map.png')) or os.environ.get('IMAGES'):
        image()
    lines()
    labels()
