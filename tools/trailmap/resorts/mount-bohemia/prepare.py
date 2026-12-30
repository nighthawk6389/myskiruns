"""Mount Bohemia: the four map images, their runs' lines and names, for tools/trailmap/pdf_resort.py.

The maps are JPEGs of a painting with names and symbols over it, and the runs white slopes with no line drawn. A run's
line is names.py's points down the middle of its slope, joined and smoothed (slope_trace.py, straight: the printed
names cover the snow a tracer would need). The front and Voodoo's maps are 6200 px wide: scaled down to resort.SIZE.

Writes, per panel, in $BOHEMIA_WORK/<panel> (default work/mount-bohemia/<panel>): map.png (the app's image), pieces.json
(one line per line of names.py, with its run's name), printed.json ({labels, symbols}, map px: a label per run, at the
middle of its first line or at its marker).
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
import resort  # noqa: E402
from slope_trace import Slopes  # noqa: E402

ROOT = os.path.abspath(os.environ.get('BOHEMIA_WORK', os.path.join(REPO, 'work/mount-bohemia')))
CLS = {'blue': 'blue', 'black': 'black', 'expert': 'black', 'extreme': 'black'}


def panel(name):
    W = os.path.join(ROOT, name)
    os.makedirs(W, exist_ok=True)
    png, (w, h) = os.path.join(W, 'map.png'), resort.SIZE[name]
    source = Image.open(os.path.join(ROOT, f'2026-{resort.IMAGE[name]}.jpg'))
    kx, ky = w / source.width, h / source.height
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        im = source.convert('RGB')
        (im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS)).save(png)
    S, lines, labels = Slopes(png), [], []
    for seq, (nm, rating, runs) in enumerate(names.READING[name]):
        at = [runs[0][len(runs[0]) // 2][0] * kx, runs[0][len(runs[0]) // 2][1] * ky]
        labels.append({'seq': seq, 'text': nm, 'color': rating, 'pts': [at], 'c': [round(v, 1) for v in at]})
        for ln in runs:
            if names.is_marker(ln):
                continue
            q = S.trace([(x * kx, y * ky) for x, y in ln], straight=True)
            lines.append({'id': len(lines), 'cls': CLS[rating], 'name': nm,
                          'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:]))),
                          'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in q]})
    json.dump({'_source': f"Mount Bohemia {name}: the middles of the painted slopes, names.py's points (prepare.py)",
               'polylines': lines}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {name}: {len(names.READING[name])} names, {len(lines)} lines')


if __name__ == '__main__':
    for p, _title in resort.PANELS:
        panel(p)
