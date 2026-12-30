"""Deer Valley: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/deer-valley/prepare.py      # regen.sh runs it

- Image: the print's picture at half its size (resort.BOX: 1.53 px per point of the web export, whose own painting is
  coarser).
- Lines: the web export's 2.1 pt strokes in green, blue and black (each on a 4.1 pt white casing; lifts are red,
  the boundary orange dots, slow zones yellow hatching), the legend left out, on the image's grid (resort.CLIP and
  SCALE come from the registration).
- Names: outlined glyphs, all in the map's near-black (tools/trailmap/pdf_glyphs.py; each shape's letter, read once
  on its contact sheets, is in letters.json here); 18 are text in a substitute font, off their place, and are laid
  where the print has them (resort.TEXT_NAMES); with the run's symbol at one end: green circles, blue squares
  (two side by side: advanced intermediate), black diamonds (two: expert).

Writes, in $DEER_VALLEY_WORK (default work/deer-valley): map.png, pieces.json, glyphs.json, printed.json ({labels,
symbols}, PDF points).
"""
import json
import math
import os
import re
import subprocess
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, HERE)
from resort import AFFINE, BOX, CLIP, SCALE, TEXT_NAMES  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
W = os.path.abspath(os.environ.get('DEER_VALLEY_WORK', os.path.join(REPO, 'work/deer-valley')))
PDF = os.path.join(W, 'deervalley_2026-27.pdf')
PRINT = os.path.join(W, 'deervalley_2026-27_print.png')
LETTERS = os.path.join(HERE, 'letters.json')

GREEN, BLUE, DARK = (0.04, 0.68, 0.3), (0, 0.68, 0.93), (0.14, 0.12, 0.12)
BLACK = (0, 0, 0)  # the diamonds' (the names' and lines' is DARK)
LINES = {'green': GREEN, 'blue': BLUE, 'black': DARK}
LEGEND = (3065, 1430, 3490, 2007)  # PDF points: the legend's white box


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
        im = Image.open(PRINT).convert('RGB')
        im.resize((im.width // 2, im.height // 2), Image.LANCZOS).crop(BOX).save(out)


def lines():
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', ','.join(map(str, CLIP)), '--scale', str(SCALE),
            '--min-width', '1.6', '--max-width', '2.2', '--min-length', '1', '--exclude', ','.join(map(str, LEGEND)),
            '--out', os.path.join(W, 'pieces.json')]
    for cls, c in LINES.items():
        args += ['--color', f'{cls}={rgb(c)}']
    print(' ', run(*args).strip().replace(W + '/', ''))


def glyphs():
    args = ['python3', f'{T}/pdf_glyphs.py', 'collect', PDF, '--out', os.path.join(W, 'glyphs.json'),
            '--exclude', ','.join(map(str, LEGEND)), '--max-size', '19']
    for cls, c in (('black', DARK), ('black', BLACK), ('blue', BLUE), ('green', GREEN)):
        args += ['--color', f'{cls}={rgb(c)}']
    print(' ', run(*args).strip())


def word(w):
    """l and I are one shape (a bar): inside a word with small letters it is l (BowI, GIade, DaIy)."""
    return w[:1] + w[1:].replace('I', 'l') if re.search('[a-z]', w) else w


def text_labels():
    """The names the export sets as text, where the print has them (resort.TEXT_NAMES): the characters spaced evenly
    along the name."""
    out = []
    for n, (text, line) in enumerate(TEXT_NAMES):
        line = [((x + BOX[0] - AFFINE[2]) / AFFINE[0], (y + BOX[1] - AFFINE[5]) / AFFINE[4]) for x, y in line]
        ends = [0.0]
        for p, q in zip(line, line[1:]):
            ends.append(ends[-1] + math.dist(p, q))
        pts = []
        for k, ch in enumerate(text):
            t = ends[-1] * k / (len(text) - 1)
            i = next(i for i in range(1, len(ends)) if t <= ends[i] + 1e-9)
            f = (t - ends[i - 1]) / (ends[i] - ends[i - 1])
            if ch != ' ':
                pts.append([round(line[i - 1][c] + f * (line[i][c] - line[i - 1][c]), 2) for c in (0, 1)])
        out.append({'seq': n, 'text': text, 'color': 'black', 'size': 12.0, 'font': 'text', 'pts': pts,
                    'c': [round(sum(p[c] for p in pts) / len(pts), 1) for c in (0, 1)]})
    return out


def labels():
    f = os.path.join(W, 'glyph_labels.json')
    print(' ', run('python3', f'{T}/pdf_glyphs.py', 'labels', PDF, '--glyphs', os.path.join(W, 'glyphs.json'),
                   '--letters', LETTERS, '--out', f, '--square', 'blue', '--diamond', 'black', '--circle', 'green',
                   '--turned', 'nu', '--turned-hole', '69', '--join', '13', '--diamond-curves', '4', '--sym-min', '4',
                   '--double-dist', '1.6').strip().replace('\n', '\n  '))
    d = json.load(open(f))
    x0, y0, x1, y1 = CLIP
    labs = [{**lab, 'text': ' '.join(word(w) for w in lab['text'].split(' ')), 'font': 'glyph'} for lab in d['labels']
            if x0 <= lab['c'][0] <= x1 and y0 <= lab['c'][1] <= y1]
    syms = [s for s in d['symbols'] if x0 <= s['c'][0] <= x1 and y0 <= s['c'][1] <= y1]
    labs += text_labels()
    json.dump({'labels': labs, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(labs)} labels, {len(syms)} symbols')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    image()
    lines()
    glyphs()
    if os.path.exists(LETTERS):
        labels()
