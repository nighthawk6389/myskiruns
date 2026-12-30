"""Mont-Tremblant: from the trail map PDF (regen.sh fetches it), the inputs pdf_resort.py reads.

- Images: the page's two paintings, each rendered at its panel's SCALE over its CLIP.
- The page places the whole artwork twice: first cropped to its left half, the South Side, then, from step SECOND on,
  12.5 pt left and 17 pt down and cropped to its right half, the North Side. The PDF's drawings and text list both in
  full, so each panel reads only its own.
- Lines: the 0.9 pt strokes (three green ones 0.7, Windigo's 1.06) in the runs' colours and the snowparks' orange ones.
- Names: outlined glyphs (tools/trailmap/pdf_glyphs.py; letters.json here has each shape's letter, read once on its
  contact sheets) or live text, each with its run's number (glyphs, text, or one of each: joined here). A label's
  letters and number must be a run of resort.KEY.
- Symbols: blue squares and black diamonds, two side by side a double diamond; a green run's is the circle its number
  stands in.

Writes, per panel in $MONT_TREMBLANT_WORK/<panel> (default work/mont-tremblant): map.png, pieces.json, printed.json
({labels, symbols}, PDF points).
"""
import concurrent.futures
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import unicodedata

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('MONT_TREMBLANT_WORK', os.path.join(REPO, 'work/mont-tremblant')))
PDF = os.path.join(ROOT, 'tremblant.pdf')
LETTERS = os.path.join(HERE, 'letters.json')
sys.path.insert(0, HERE)
from resort import GLADES_WITH_LINE, KEY, PANELS, PARKS  # noqa: E402

SECOND = 20042  # the drawing step (seqno) where the second placing begins
STEPS = {'south': (0, SECOND), 'north': (SECOND, 10 ** 9)}
LINES = [('black', (0, 0, 0)), ('black', (0.07, 0.07, 0.05)), ('blue', (0.02, 0.4, 0.68)),
         ('green', (0.08, 0.63, 0.22)), ('green', (0.09, 0.63, 0.22)), ('green', (0.23, 0.66, 0.21)),
         ('freestyle', (0.93, 0.46, 0))]
GLYPHS = [('black', (0, 0, 0)), ('black', (0.07, 0.07, 0.05)), ('white', (1, 1, 1)), ('blue', (0.02, 0.4, 0.68))]
LEGEND, STATS = (0, 648, 1584, 864), (1280, 495, 1560, 645)
RED = (0.83, 0.07, 0.09)  # the lifts' names
NUMBER_OF = {'Équilibre': (259.5, 472.0)}  # a circle whose number is not read (36, green on white)
PAIR = 4.7  # pt between a double diamond's two
REACH = 16  # pt from a name's end to its number, or to its symbol


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def rgb(c):
    return ','.join(map(str, c))


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'mt_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def key(t):
    t = unicodedata.normalize('NFKD', t.replace('’', "'"))
    return re.sub(r'[^a-z]', '', re.sub(r'[̀-ͯ]', '', t).lower())


BY_KEY = {key(n): (k, n) for k, names in KEY.items() for n in names}
PARK_BY_KEY = {key(n.replace(' Snowpark', '')): n for n in PARKS}


def printed(panel, R, W):
    """Every run's label (its number's glyphs first, then its name's) and every symbol on the panel, PDF points."""
    g, gf = (os.path.join(W, f) for f in ('glyphs.json', 'glyph_labels.json'))
    args = ['python3', f'{T}/pdf_glyphs.py', 'collect', PDF, '--out', g, '--max-size', '9', '--seq',
            rgb(STEPS[panel]), '--exclude', rgb(LEGEND), '--exclude', rgb(STATS)]
    for cls, c in GLYPHS:
        args += ['--color', f'{cls}={rgb(c)}']
    run(*args)
    run('python3', f'{T}/pdf_glyphs.py', 'labels', PDF, '--glyphs', g, '--letters', LETTERS, '--out', gf,
        '--square', 'blue', '--diamond', 'black', '--turned-hole', '69', '--rounded', '--overlapped-doubles')
    d, (x0, y0, x1, y1) = json.load(open(gf)), R.CLIP
    raw = [lab for lab in [{**lab, 'font': 'glyph'} for lab in d['labels']] + [
        lab for lab in json.load(open(os.path.join(ROOT, 'live.json')))
        if STEPS[panel][0] <= lab['seq'] < STEPS[panel][1] and [round(v, 2) for v in lab['color']] != list(RED)]
        if x0 <= lab['c'][0] <= x1 and y0 <= lab['c'][1] <= y1]
    names, numbers = [], []
    for lab in raw:
        t = re.sub(r'(?<=\d)O', '0', lab['text']) if re.match(r'\d+O\s*•', lab['text']) else lab['text']
        m = re.match(r'\D*?(\d+)\W*(.*)$', t)
        n, rest = (int(m[1]), m[2]) if m else (None, t)
        rest = re.sub('0', 'O', rest)
        if n is not None and not key(rest):
            numbers.append((n, lab))
        elif key(rest) in BY_KEY and (n is None or n == BY_KEY[key(rest)][0]):
            names.append((n, BY_KEY[key(rest)][1], lab))
        elif key(rest) in PARK_BY_KEY and lab['font'] == 'MyriadPro-Bold':
            names.append((0, PARK_BY_KEY[key(rest)], lab))
    labels, circles, seen = [], [], set()
    for n, name, lab in names:
        pts, green = lab['pts'], list(lab['color']) == [1.0, 1.0, 1.0] or lab['color'] == 'white'
        if name not in PARKS:
            if n is None:  # the number apart from the name, in glyphs or text
                near = [(math.dist(q['pts'][-1], pts[0]), i) for i, (k, q) in enumerate(numbers)
                        if k == BY_KEY[key(name)][0] and math.dist(q['pts'][-1], pts[0]) < REACH]
                if near:
                    q = numbers[min(near)[1]][1]
                    pts = [*q['pts'], *pts]
                elif name in NUMBER_OF:
                    pts = [list(NUMBER_OF[name]), *pts]
                elif name != 'C.B.C.':  # (85, printed again on its line with no number)
                    print(f'  {panel}: no number by {name} at {lab["c"]}: not a run\'s name')
                    continue
            if green:
                k = len(str(BY_KEY[key(name)][0])) if name not in NUMBER_OF else 1
                circles.append([round(sum(p[a] for p in pts[:k]) / k, 2) for a in (0, 1)])
        seen.add(name)
        labels.append({**lab, 'text': name, 'pts': pts, **({'glade': True} if name in GLADES_WITH_LINE else {}),
                       'c': [round((min(p[a] for p in pts) + max(p[a] for p in pts)) / 2, 1) for a in (0, 1)]})
    left = sorted(k for k, q in numbers if k in KEY and not any(math.dist(q['c'], p) < 3 for lab in labels
                                                                for p in lab['pts']))
    syms = symbols(d['symbols'], labels) + [{'t': 'circle', 'c': c, 'color': 'green', 'seq': 0} for c in circles]
    json.dump({'labels': labels, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0,
              ensure_ascii=False)
    print(f'  {panel}: {len(labels)} names,', {t: sum(s['t'] == t for s in syms) for t in sorted({s['t'] for s in syms})},
          'numbers with no name (parking lots, mountain stats):', left or 'none')
    return seen


def symbols(syms, labels):
    """The squares and diamonds at a run's name (the icons' and the sides of the map's arrows are not)."""
    ends = [p for lab in labels for p in (lab['pts'][0], lab['pts'][-1])]
    near = [s for s in syms if min(math.dist(s['c'], p) for p in ends) < REACH]
    out, used = [], set()
    for i, s in enumerate(near):
        if i in used:
            continue
        t = 'double-diamond' if s['t'] == 'ex' else s['t']  # (a glade's dash over it)
        c = s['c']
        if t == 'diamond':
            j = next((j for j in range(i + 1, len(near)) if j not in used and near[j]['t'] == 'diamond' and
                      math.dist(near[j]['c'], c) < PAIR), None)
            if j is not None:
                used.add(j)
                t, c = 'double-diamond', [round((a + b) / 2, 2) for a, b in zip(c, near[j]['c'])]
        out.append({**s, 't': t, 'c': c})
    return out


def lines(panel, R, W):
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', rgb(R.CLIP), '--scale', str(R.SCALE),
            '--min-width', '0.65', '--max-width', '1.1', '--min-length', '2', '--seq', rgb(STEPS[panel]),
            '--out', os.path.join(W, 'pieces.json')]
    for cls, c in LINES:
        args += ['--color', f'{cls}={rgb(c)}']
    return run(*args).strip().splitlines()[-1].replace(ROOT + '/', '')


def image(R, W):
    png = os.path.join(W, 'map.png')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        pymupdf.open(PDF)[0].get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(png)


if __name__ == '__main__':
    P = [(panel, settings(panel), os.path.join(ROOT, panel)) for panel, _name in PANELS]
    for _panel, _R, W in P:
        os.makedirs(W, exist_ok=True)
    run('python3', f'{T}/pdf_labels.py', PDF, '--out', os.path.join(ROOT, 'live.json'))
    with concurrent.futures.ThreadPoolExecutor() as pool:  # (each is processes of its own)
        traced = [pool.submit(lines, *p) for p in P]
        read = [pool.submit(printed, *p) for p in P]
    for _panel, R, W in P:
        image(R, W)
    for t in traced:
        print(' ', t.result())
    print('  runs of the key not printed:', sorted({n for v in KEY.values() for n in v}
                                                   - set().union(*(r.result() for r in read))) or 'none')
