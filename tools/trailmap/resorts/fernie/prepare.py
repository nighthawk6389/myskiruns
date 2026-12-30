"""Fernie: from this season's map image and last season's PDF of the same artwork (regen.sh fetches both), the inputs
pdf_resort.py reads, for the full map and its two insets.

- Images: the full map and the Cedar Bowl inset are cut from this season's image (the inset at twice its size); the
  Polar Peak inset, the same in both seasons, is rendered from the PDF, where its numbers are legible.
- Lines: in the PDF every run is a filled outline about 1.1 pt wide (the artwork's strokes outlined), whole, on under
  its symbols (pdf_outline_lines.py: centre lines), drawn at the steps in SEQ. The boundary, the bowls' coloured
  dashes, closures, lifts and Nordic trails are fills in other colours or steps.
- Symbols: symbols.json, each with its number and so its run's name.

Writes, per panel in $FERNIE_WORK/<panel> (default work/fernie): map.png, pieces.json, printed.json (a label at every
number, PDF points), symbols.json (map px).
"""
import importlib.util
import json
import os
import subprocess
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('FERNIE_WORK', os.path.join(REPO, 'work/fernie')))
IMAGE, PDF = os.path.join(ROOT, 'fernie_2026-27.jpg'), os.path.join(ROOT, 'fernie_2025-26.pdf')
sys.path.insert(0, HERE)
from resort import K, OFFSET, PANELS, SYMBOLS, name_of  # noqa: E402

BLUE, BLUE2, GREEN = '0.0,0.54,0.81', '0.0,0.53,0.78', '0.0,0.62,0.3'
BLACK, BLACK2 = '0.13,0.12,0.12', '0.14,0.12,0.13'
# the drawing steps of the runs' lines
SEQ = {
    'main': [(45, 46), (49, 126), (127, 236), (375, 376), (548, 549), (1657, 1658), (1873, 1874), (1886, 1887), (1909, 1910),
             (1914, 1915), (2403, 2404), (2412, 2413), (2418, 2420), (3550, 3553), (7537, 7538), (7696, 7697),
             (13971, 13972)],
    'cedar-bowl': [(1391, 1408), (2289, 2290), (2425, 2427), (2432, 2433), (2563, 2564), (7569, 7570), (7701, 7702),
                   (7707, 7708), (17993, 17994), (17998, 18000), (18006, 18007)],
    'polar-peak': [(14826, 14841), (15054, 15055), (15103, 15105)],
}
SEQ['main'] = [s for steps in list(SEQ.values()) for s in steps]  # (the full map shows the insets too)

# the insets' windows on the full map (map px): their lines run on under the insets' frames
WINDOWS = {'main': [(10, 27, 864, 459), (2718, 316, 3546, 984)]}


def to_window(panel, W):
    """Keep of each piece what the map shows: inside its inset's frame, inside the image."""
    w, h = Image.open(os.path.join(W, 'map.png')).size
    path = os.path.join(W, 'pieces.json')
    D = json.load(open(path))
    for p in D['polylines']:
        q = [(x * w / 100, y * h / 100) for x, y in p['points']]
        inside = lambda b, c: b[0] <= c[0] <= b[2] and b[1] <= c[1] <= b[3]  # noqa: E731
        box = next((b for b in WINDOWS.get(panel, []) if inside(b, q[len(q) // 2])), (0, 0, w, h))
        while not inside(box, q[0]) or not inside(box, q[-1]):
            if not inside(box, q[0]):
                q.reverse()
            a, b = q[-2:]
            if inside(box, a):  # the last stretch crosses the frame: end it there
                t = min((box[k] - a[i]) / (b[i] - a[i]) for i, k in ((0, 0), (0, 2), (1, 1), (1, 3))
                        if b[i] != a[i] and (box[k] - a[i]) / (b[i] - a[i]) >= 0)
                q[-1] = (round(a[0] + (b[0] - a[0]) * t * 0.999, 2), round(a[1] + (b[1] - a[1]) * t * 0.999, 2))
            else:
                q.pop()
        p['points'] = [[round(x / w * 100, 3), round(y / h * 100, 3)] for x, y in q]
    json.dump(D, open(path, 'w'))


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'fernie_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def image(panel, R, W):
    png = os.path.join(W, 'map.png')
    if os.path.exists(png) and not os.environ.get('IMAGES'):
        return
    if panel == 'polar-peak':
        pymupdf.open(PDF)[0].get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(png)
        return
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(IMAGE).convert('RGB').crop([round(v * K + OFFSET[i % 2]) for i, v in enumerate(R.CLIP)])
    k = R.SCALE / K
    if k != 1:
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    im.save(png)


def lines(panel, R, W):
    cmd = ['python3', f'{T}/pdf_outline_lines.py', PDF, '--clip', ','.join(map(str, R.CLIP)), '--scale', str(R.SCALE),
           '--max-width', '2.4', '--dash', '1', '--min-length', '8', '--dark', 'black', '--dark-min', '14', '--caps',
           '--rings', '--out', os.path.join(W, 'pieces.json')]
    for c, v in (('blue', BLUE), ('blue', BLUE2), ('green', GREEN), ('black', BLACK), ('black', BLACK2)):
        cmd += ['--color', f'{c}={v}']
    for a, b in SEQ[panel]:
        cmd += ['--seq', f'{a},{b}']
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stdout + p.stderr)
    print(' ', p.stdout.strip())


if __name__ == '__main__':
    for panel, _name in PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        image(panel, R, W)
        lines(panel, R, W)
        to_window(panel, W)
        x0, y0, x1, y1 = R.CLIP
        syms = [(n, t, x, y) for n, t, x, y in SYMBOLS if x0 < x < x1 and y0 < y < y1]
        json.dump([{'type': t, 'group': name_of(n, t), 'src': [round((x - x0) * R.SCALE, 2), round((y - y0) * R.SCALE, 2)],
                    'sizePt': 10} for n, t, x, y in syms], open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
        json.dump([{'seq': 0, 'text': name_of(n, t), 'color': [1, 1, 1], 'font': 'number', 'size': 5, 'c': [x, y],
                    'pts': [[x, y]]} for n, t, x, y in syms],
                  open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
        print(f'  {panel}: {len(syms)} symbols')
