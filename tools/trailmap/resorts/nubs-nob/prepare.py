"""Nub's Nob: the two map panels, their runs' lines and names, for tools/trailmap/pdf_resort.py.

The front side's image is painting.py's, the south side's the resort's own. The runs are white slopes with no line drawn: a
run's line is names.py's points down the middle of its slope, joined and smoothed (slope_trace.py, straight: the printed
names cover the snow a tracer would need).

Writes, per panel, in $NUBS_NOB_WORK/<panel> (default work/nubs-nob/<panel>): map.png (the app's image), pieces.json (one line
per line of names.py, with its run's name), printed.json ({labels, symbols}, map px: a label per run, at the middle of its
first line or at its marker).
"""
import json
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import names  # noqa: E402
import painting  # noqa: E402
import resort  # noqa: E402
from slope_trace import Slopes  # noqa: E402

ROOT = os.path.abspath(os.environ.get('NUBS_NOB_WORK', os.path.join(REPO, 'work/nubs-nob')))
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}


def source(name):
    if name == 'front':
        return painting.compose(os.path.join(ROOT, 'front-2026.jpg'), os.path.join(ROOT, 'map-2021.jpg'))
    return Image.open(os.path.join(ROOT, 'south-2026.jpg')).convert('RGB')


def panel(name):
    W = os.path.join(ROOT, name)
    os.makedirs(W, exist_ok=True)
    png, (w, h) = os.path.join(W, 'map.png'), resort.SIZE[name]
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        im = source(name)
        assert im.size == (w, h), im.size
        im.save(png)
    S, lines, labels = Slopes(png), [], []
    for seq, (nm, rating, runs) in enumerate(names.READING[name]):
        at = list(runs[0][len(runs[0]) // 2])
        labels.append({'seq': seq, 'text': nm, 'color': rating, 'pts': [at], 'c': at})
        for ln in runs:
            if names.is_marker(ln):
                continue
            q = S.trace(ln, straight=True)
            lines.append({'id': len(lines), 'cls': CLS[rating], 'name': nm,
                          'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:]))),
                          'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in q]})
    json.dump({'_source': f"Nub's Nob, {name}: the middles of the painted slopes, names.py's points (prepare.py)",
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {name}: {len(names.READING[name])} names, {len(lines)} lines')

if __name__ == '__main__':
    for p, _title in resort.PANELS:
        panel(p)
