"""Killington: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/killington/prepare.py      # regen.sh runs it

- Image: the 2026-27 PDF's page rendered at resort.SCALE inside resort.CLIP (the painting is one 300 dpi image,
  everything printed on it vectors), less the sky above the 2025-26 map's frame.
- Lines: its 3 pt strokes in the runs' green, blue and near-black; lifts are maroon, the boundary yellow dots, the
  magenta bands wide translucent ones under the lines.
- Names: outlined glyphs in the map's near-black (tools/trailmap/pdf_glyphs.py; each shape's letter, read once on
  its contact sheets, is in letters.json here), each in a gap of its run's line with its symbol.

Writes, in $KILLINGTON_WORK (default work/killington): map.png, pieces.json, glyphs.json, printed.json
({labels, symbols}, PDF points).
"""
import json
import os
import subprocess
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, HERE)
from resort import CLIP, SCALE  # noqa: E402

W = os.path.abspath(os.environ.get('KILLINGTON_WORK', os.path.join(REPO, 'work/killington')))
PDF = os.path.join(W, 'killington_2026-27.pdf')
LETTERS = os.path.join(HERE, 'letters.json')

GREEN, BLUE, DARK = (0, 0.65, 0.32), (0, 0.61, 0.86), (0.14, 0.12, 0.13)
DARK2 = (0.13, 0.12, 0.12)  # GRIZZLY's black
LINES = {'green': GREEN, 'blue': BLUE, 'black': DARK}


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
        page = pymupdf.open(PDF)[0]
        page.get_pixmap(clip=pymupdf.Rect(*CLIP), matrix=pymupdf.Matrix(SCALE, SCALE), alpha=False).save(out)


def lines():
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', ','.join(map(str, CLIP)),
            '--scale', str(SCALE), '--min-width', '2.9', '--max-width', '3.1', '--min-length', '1',
            '--out', os.path.join(W, 'pieces.json')]
    for cls, c in LINES.items():
        args += ['--color', f'{cls}={rgb(c)}']
    print(' ', run(*args).strip().replace(W + '/', ''))
    # a few lines are drawn twice, one stroke on the other: keep one
    f = os.path.join(W, 'pieces.json')
    d = json.load(open(f))
    keep = []
    for p in d['polylines']:
        a, b = p['points'], p['points'][::-1]
        if any(len(q['points']) == len(a) and any(
                all(abs(u[0] - v[0]) < 0.02 and abs(u[1] - v[1]) < 0.02 for u, v in zip(q['points'], w)) for w in (a, b))
               for q in keep):
            continue
        keep.append({**p, 'id': len(keep)})
    print(f"  {len(d['polylines']) - len(keep)} drawn twice")
    d['polylines'] = keep
    json.dump(d, open(f, 'w'))


def glyphs():
    args = ['python3', f'{T}/pdf_glyphs.py', 'collect', PDF, '--out', os.path.join(W, 'glyphs.json'),
            '--max-size', '17']  # (a double diamond is 16 pt wide)
    for cls, c in (('black', DARK), ('black', DARK2), ('blue', BLUE), ('green', GREEN)):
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
    syms = [s for s in d['symbols'] if x0 <= s['c'][0] <= x1 and y0 <= s['c'][1] <= y1]
    json.dump({'labels': labs, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(labs)} labels, {len(syms)} symbols')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    image()
    lines()
    glyphs()
    labels()
