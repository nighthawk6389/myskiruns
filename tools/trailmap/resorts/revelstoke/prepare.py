"""Revelstoke: the map images, line pieces, printed names and symbols of its two panels, from the 2026-27 trail map
PDF, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/revelstoke/prepare.py      # regen.sh runs it

One PDF page (revelstokemountainresort.com's trail-maps page) holds the whole mountain and, framed at its lower left,
the North Bowl from its other side. Each is a panel (resort.py PANELS; each one's settings in panels/<panel>/resort.py,
its files in work/revelstoke/<panel>/).

- Images: the page rendered at each panel's SCALE over its CLIP, its paintings resampled first (matte_pdf_layer.py
  --resample, --replace). The main one is 0.43 px/pt in every edition. The inset's is 0.26 px/pt here; the 2025-26 PDF
  holds the same one at 2.1, so it is laid into this season's (OLD_INSET, an affine by SIFT, 0.3 px rms) and the
  panel's clip ends where it does. In the main panel the logo, the patrol's telephone number and the inset's frame
  give way to the painting under them.
- Lines: strokes 9 pt wide (the inset's 5 to 7) in the trail colours (tools/trailmap/extract_pdf_vectors.py): green
  (the return route's dashed), blue (the Ninja Traverse's dashed), black. The straight black lines from the signs to
  the places they name are left out.
- Names: live text (tools/trailmap/pdf_labels.py), each drawn three times (a dark copy, a white halo, the name in its
  colour): the last is kept. A name in two or three lines is as many objects (resort.py JOIN).
- Symbols: small fills in the names' colours (tools/trailmap/pdf_symbols.py): four curves the circle, a square, a
  square on its corner the diamond, two of them the expert runs' double one.

Writes, per panel in $REVELSTOKE_WORK/<panel> (default work/revelstoke): map.png, pieces.json, printed.json (labels,
PDF points), symbols.json (map px); and labels.json (the whole page) in the folder itself.
"""
import importlib.util
import json
import math
import os
import subprocess
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('REVELSTOKE_WORK', os.path.join(REPO, 'work/revelstoke')))
PDF = os.path.join(ROOT, 'revelstoke_2026-27.pdf')
OLD = os.path.join(ROOT, 'revelstoke_2025-26.pdf')
sys.path.insert(0, HERE)
from resort import PANELS  # noqa: E402

GREENS = [(0.24, 0.71, 0.29), (0.22, 0.71, 0.29)]
BLUES = [(0.01, 0.67, 0.83), (0.0, 0.67, 0.83), (0.15, 0.67, 0.88), (0.15, 0.66, 0.88)]
BLACKS = [(0.0, 0.0, 0.0), (0.14, 0.12, 0.13)]
ORANGE = (0.95, 0.4, 0.13)  # the parks' signs
PAINTING, INSET = 104, 132  # the paintings' images (xref)
OLD_PAINTING, OLD_INSET = 203, ((0.128477, 0.0, 23.23), (0.0, 0.128653, 34.374))  # old px -> this season's px
# the main panel's strokes and names that are not its own: the inset and the key under it
FRAME = (0, 3200, 2160, 6090)
COVER = [(0, 0, 1960, 970), (0, 1070, 1460, 1280), FRAME]  # painted over: the logo, the patrol's number, the inset
SIGN_LINES = [(3460, 830, 3476, 1120), (4100, 610, 4400, 640), (2590, 1300, 2606, 1590), (1840, 2955, 2245, 2975),
              (3530, 5095, 4000, 5115)]


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'rv_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


def col(c):
    return tuple(round(v, 2) for v in c)


def rgb(doc, xref):
    pm = pymupdf.Pixmap(doc, xref)
    if pm.colorspace.n != 3 or pm.alpha:
        pm = pymupdf.Pixmap(pymupdf.csRGB, pm)
    return Image.frombytes('RGB', (pm.width, pm.height), pm.samples)


def painted(im, R):
    """The main panel with nothing but the painting in COVER: the logo and the inset's frame are no part of the map."""
    d = pymupdf.open(PDF)
    r = d[0].get_image_rects(PAINTING)[0]
    paint, (x0, y0, _x1, _y1) = rgb(d, PAINTING), R.CLIP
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


def inset_painting(R, W):
    """This season's inset painting, at the map's own scale, with last season's sharper copy laid into it."""
    d = pymupdf.open(PDF)
    small, old = rgb(d, INSET), rgb(pymupdf.open(OLD), OLD_PAINTING)
    r = d[0].get_image_rects(INSET)[0]
    size = (round(r.width * R.SCALE), round(r.height * R.SCALE))
    fx, fy = size[0] / small.width, size[1] / small.height
    big = small.resize(size, Image.LANCZOS)
    (a, _b, c), (_d, e, g) = OLD_INSET
    x0, y0 = math.ceil(c * fx), math.ceil(g * fy)  # where the sharper copy starts, whole px
    x1, y1 = min(size[0], math.floor((c + a * old.width) * fx)), min(size[1], math.floor((g + e * old.height) * fy))
    box = ((x0 / fx - c) / a, (y0 / fy - g) / e, (x1 / fx - c) / a, (y1 / fy - g) / e)
    big.paste(old.resize((x1 - x0, y1 - y0), Image.LANCZOS, box=box), (x0, y0))
    out = os.path.join(W, 'painting.png')
    big.save(out)
    return out


def image(panel, R, W):
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return
    swap = ['--resample', str(PAINTING)] if panel == 'main' else ['--replace', f'{INSET}={inset_painting(R, W)}']
    run('python3', f'{T}/matte_pdf_layer.py', '--pdf', PDF, '--out', out, '--scale', str(R.SCALE), '--clip',
        ','.join(map(str, R.CLIP)), *swap)
    if panel == 'main':
        painted(Image.open(out).convert('RGB'), R).save(out)


def lines(panel, R, W):
    lo, hi = ('8.5', '11.5') if panel == 'main' else ('4.5', '7.5')
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', ','.join(map(str, R.CLIP)), '--scale',
            str(R.SCALE), '--min-width', lo, '--max-width', hi, '--min-length', '8', '--out',
            os.path.join(W, 'pieces.json')]
    for cls, cs in (('green', GREENS), ('blue', BLUES), ('black', BLACKS)):
        for c in cs:
            args += ['--color', f'{cls}={",".join(map(str, c))}']
    for e in [FRAME, *SIGN_LINES] if panel == 'main' else []:
        args += ['--exclude', ','.join(map(str, e))]
    print(f'  {panel}: {run(*args).strip().splitlines()[-1]}')


def labels(panel, R, W, L):
    out = []
    for lab in L:
        c = col(lab['color'])
        if not lab['font'].startswith('Roboto') or c not in (*GREENS, *BLUES, *BLACKS, (1.0, 1.0, 1.0)) \
                or not inside(lab['c'], R.CLIP) or panel == 'main' and inside(lab['c'], FRAME):
            continue
        park = lab['text'] in ('TERRAIN', 'PARK', 'GNOME ZONE')  # white on their orange signs
        if (c == (1.0, 1.0, 1.0)) != park:
            continue
        # the copies under the name (the last drawn is the name in its colour)
        out = [o for o in out if o['text'] != lab['text'] or math.dist(o['c'], lab['c']) > 12]
        out.append(lab)
    json.dump(out, open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    print(f'  {panel}: {len(out)} text objects')


def symbols(panel, R, W):
    f = os.path.join(W, 'symbols.json')
    args = ['python3', f'{T}/pdf_symbols.py', PDF, '--clip', ','.join(map(str, R.CLIP)), '--scale', str(R.SCALE),
            '--circle', '0.22,0.71,0.29', '--square', '0.15,0.67,0.88', '--diamond', '0.14,0.12,0.13',
            '--max-diamond', '45', '--max-size', '45', '--max-square', '45', '--out', f]
    if panel == 'main':
        args += ['--exclude', ','.join(map(str, FRAME))]
    run(*args)
    S = json.load(open(f))
    print(f'  {panel}: symbols', {k: sum(s['type'] == k for s in S) for k in sorted({s['type'] for s in S})})


if __name__ == '__main__':
    f = os.path.join(ROOT, 'labels.json')
    run('python3', f'{T}/pdf_labels.py', PDF, '--out', f)
    L = json.load(open(f))
    for panel, _name in PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        image(panel, R, W)
        lines(panel, R, W)
        labels(panel, R, W, L)
        symbols(panel, R, W)
