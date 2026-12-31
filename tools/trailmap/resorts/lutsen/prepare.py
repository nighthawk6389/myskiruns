"""Lutsen Mountains: from its two trail map PDFs (regen.sh fetches them), the inputs pdf_resort.py reads.

- Images: each page rendered at resort.SCALE.
- Lines: the 1.5 pt (Moose and Mystery) and 2 pt (Ullr and Eagle) strokes in the runs' colours, dashed ones too; Caribou
  Curve's teal counts as blue.
- Names: outlined capitals, black, or brown for the gladed areas (tools/trailmap/pdf_glyphs.py; letters.json here has
  each shape's letter, read once on its contact sheets). A lone dash reads '-'.
- Symbols: green circles, blue squares, black diamonds, two overlapping a double diamond.

Writes, per panel in $LUTSEN_WORK/<panel> (default work/lutsen): map.png, pieces.json, printed.json ({labels, symbols},
PDF points).
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('LUTSEN_WORK', os.path.join(REPO, 'work/lutsen')))
LETTERS = os.path.join(HERE, 'letters.json')
sys.path.insert(0, HERE)
import resort  # noqa: E402

BLACK, BLUE, GREEN, BROWN = '0.14,0.12,0.13', '0,0.61,0.86', '0,0.65,0.32', '0.58,0.35,0.01'
LINES = [f'black={BLACK}', f'blue={BLUE}', f'green={GREEN}', 'blue=0,0.32,0.36', 'freestyle=0.98,0.67,0.3']
WIDTHS = {'eagle': ('1.9', '2.1'), 'moose': ('1.4', '2.1')}


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def rgb(c):
    return ','.join(map(str, c))


def lines(panel, pdf, W):
    args = ['python3', f'{T}/extract_pdf_vectors.py', pdf, '--clip', rgb((0, 0, *resort.SIZE[panel])), '--scale',
            str(resort.SCALE), '--min-width', WIDTHS[panel][0], '--max-width', WIDTHS[panel][1], '--exclude',
            rgb(resort.LEGEND[panel]), '--min-length', '4', '--out', os.path.join(W, 'pieces.json')]
    for c in LINES:
        args += ['--color', c]
    return run(*args).strip().splitlines()[-1].replace(ROOT + '/', '')


def printed(panel, pdf, W):
    g, gf = (os.path.join(W, f) for f in ('glyphs.json', 'glyph_labels.json'))
    run('python3', f'{T}/pdf_glyphs.py', 'collect', pdf, '--out', g, '--color', f'black={BLACK}', '--color',
        f'brown={BROWN}', '--color', f'blue={BLUE}', '--color', f'green={GREEN}', '--max-size', '24', '--exclude',
        rgb(resort.LEGEND[panel]))
    run('python3', f'{T}/pdf_glyphs.py', 'labels', pdf, '--glyphs', g, '--letters', LETTERS, '--out', gf, '--square',
        'blue', '--diamond', 'black', '--circle', 'green', '--any-circles', '--overlapped-doubles', '--rounded',
        '--rect-squares')
    d = json.load(open(gf))
    labels = [{**lab, 'text': re.sub(r'(?<=\w)\*(?=\w)', '-', lab['text']), 'font': 'glyph'} for lab in d['labels']]
    other = sorted(lab['text'] for lab in labels if not resort.is_name(lab))
    json.dump({'labels': labels, 'symbols': d['symbols']}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    return f'{panel}: {len(labels)} labels, {len(d["symbols"])} symbols; not runs: {other}'


def image(pdf, W):
    png = os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        pymupdf.open(pdf)[0].get_pixmap(matrix=pymupdf.Matrix(resort.SCALE, resort.SCALE), alpha=False).save(png)


if __name__ == '__main__':
    P = [(panel, os.path.join(ROOT, resort.PDF[panel]), os.path.join(ROOT, panel)) for panel, _name in resort.PANELS]
    for _panel, _pdf, W in P:
        os.makedirs(W, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor() as pool:  # (each is processes of its own)
        jobs = [pool.submit(f, *p) for f in (lines, printed) for p in P]
    for _panel, pdf, W in P:
        image(pdf, W)
    for j in jobs:
        print(' ', j.result())
