"""Big White: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/big-white/prepare.py      # regen.sh runs it

One Illustrator page (3600 x 2400 pt): Rad Smith's painting (4001 px across 4000 pt) under vectors.

- Image: the page within resort.CLIP at resort.SCALE, the painting resampled first (matte_pdf_layer.py --resample).
- Lines: every run is a filled outline 3.5 pt wide (the artwork's strokes outlined) in green, blue or black, drawn
  first (LINE_SEQ), whole, on under its names (their halos hide it: it shows between their words)
  (pdf_outline_lines.py: centre lines).
- Names: outlined capitals in the run's colour (glades and open slopes in black small letters), drawn after the lines
  (pdf_glyphs.py; each shape's letter, read once on its contact sheets, is in letters.json here).
- Symbols: green circles, blue squares, black diamonds, double diamonds.

Writes, in $BIG_WHITE_WORK (default work/big-white): map.png, pieces.json, glyphs.json, printed.json ({labels,
symbols}, PDF points).
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, HERE)
from resort import CLIP, SCALE  # noqa: E402

W = os.path.abspath(os.environ.get('BIG_WHITE_WORK', os.path.join(REPO, 'work/big-white')))
PDF = os.path.join(W, 'map.pdf')
LETTERS = os.path.join(HERE, 'letters.json')
PAINTING = 71  # xref
LINE_SEQ = ('101,200', '4133,4134')  # drawing order: the runs' lines, and Ogopogo Trail's, drawn with its name
BLUE, GREEN = '0.0,0.45,0.73', '0.0,0.67,0.31'
K0, K01, K14 = '0.0,0.0,0.0', '0.01,0.01,0.02', '0.14,0.12,0.13'
LEGEND, LOGO = '130,1600,810,2280', '2700,100,3500,560'
AREA = ','.join(map(str, CLIP))


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        run('python3', f'{T}/matte_pdf_layer.py', '--pdf', PDF, '--out', out, '--scale', str(SCALE), '--clip', AREA,
            '--resample', str(PAINTING))


def lines():
    print(' ', run('python3', f'{T}/pdf_outline_lines.py', PDF, '--clip', AREA, '--scale', str(SCALE),
                   '--color', f'green={GREEN}', '--color', f'blue={BLUE}', '--color', f'black={K14}',
                   '--color', f'black={K0}', *(v for s in LINE_SEQ for v in ('--seq', s)), '--max-width', '4.5',
                   '--dash', '1', '--min-length', '6', '--caps', '--rings', '--out', os.path.join(W, 'pieces.json')).strip().replace(W + '/', ''))


def glyphs():
    print(' ', run('python3', f'{T}/pdf_glyphs.py', 'collect', PDF, '--out', os.path.join(W, 'glyphs.json'),
                   '--color', f'blue={BLUE}', '--color', f'green={GREEN}', '--color', f'k0={K0}', '--color',
                   f'k01={K01}', '--color', f'k14={K14}', '--max-size', '30', '--exclude', LEGEND, '--exclude', LOGO)
          .strip().replace(W + '/', ''))


def word(w):
    """Among small letters a capital O is an o and a capital I an l (one shape each in the glades' narrower face)."""
    return w[0] + w[1:].replace('O', 'o').replace('I', 'l') if re.search(r'[a-z]', w) else w


def labels():
    f = os.path.join(W, 'glyph_labels.json')
    print(' ', run('python3', f'{T}/pdf_glyphs.py', 'labels', PDF, '--glyphs', os.path.join(W, 'glyphs.json'),
                   '--letters', LETTERS, '--out', f, '--square', 'blue', '--diamond', 'k14', '--diamond', 'k0',
                   '--circle', 'green', '--join', '30', '--space', '4', '--sym-min', '10', '--any-circles',
                   '--rect-squares').strip().replace(W + '/', '').replace('\n', '\n  '))
    d = json.load(open(f))
    labs = [{**lab, 'text': ' '.join(word(w) for w in lab['text'].split(' ') if w), 'font': 'glyph'}
            for lab in d['labels']]
    json.dump({'labels': labs, 'symbols': d['symbols']}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(labs)} labels, {len(d["symbols"])} symbols')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    image()
    glyphs()
    lines()
    labels()
