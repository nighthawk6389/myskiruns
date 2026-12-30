"""Sun Peaks: the map images, line pieces, printed names and symbols of its two panels, from the 2026-27 alpine trail
map PDF, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/sun-peaks/prepare.py      # regen.sh runs it

One PDF page (sunpeaksresort.com's trail-maps page) holds the whole resort and, framed at its top left, the West Bowl
from the other side. Each is a panel (resort.py PANELS; each one's settings in panels/<panel>/resort.py, its files in
work/sun-peaks/<panel>/).

- Images: the page rendered at each panel's SCALE over its CLIP (the paintings are finer: 1.7 and 1.4 px/pt under
  sharper vectors). The main panel's corner behind the inset's frame is painted white, as the page's margin is.
- Lines: strokes 5.5 to 9.5 pt wide in the trail colours (tools/trailmap/extract_pdf_vectors.py): green (the easiest
  way to the village the same green under light green dashes), blue, black, the ski-outs' yellow under orange dashes,
  the X-course's red. The arrow to the inset is left out.
- Names: live text (tools/trailmap/pdf_labels.py). A name's object starts with its symbol's character, cut off here;
  the letters of a curved name are also drawn one object each (pdf_resort.py joins them). Kept: the names' fonts,
  sizes and colours on the map. The glades are numbers on navy squares, named in the page's key: written here as
  names at their squares.
- Symbols: Wingdings characters, l the circle, n the square, t and u the diamond, two diamonds side by side the
  expert runs' double one.

Writes, per panel in $SUN_PEAKS_WORK/<panel> (default work/sun-peaks): map.png, pieces.json, printed.json (labels,
PDF points), symbols.json (map px); and labels.json (the whole page) in the folder itself.
"""
import importlib.util
import json
import math
import os
import subprocess
import sys

import pymupdf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('SUN_PEAKS_WORK', os.path.join(REPO, 'work/sun-peaks')))
PDF = os.path.join(ROOT, 'sunpeaks_2026-27.pdf')
sys.path.insert(0, HERE)
from resort import PANELS  # noqa: E402

GREEN, BLUE, BLACK = (0.0, 0.51, 0.28), (0.0, 0.61, 0.86), (0.0, 0.0, 0.0)
YELLOW, YELLOW2, ORANGE, RED = (0.99, 0.72, 0.2), (0.99, 0.69, 0.25), (0.97, 0.58, 0.12), (0.75, 0.12, 0.18)
INSET = (0, 0, 2424, 1870)  # PDF points: the inset's frame and the white margin around it
INSET_LINES = (0, 0, 2450, 1960)  # its lines run a little past its frame, under the page's white
# inside the main panel's clip: the arrow and title of the inset, the logo, the codes to scan
ARROW = (2266, 190, 2890, 700)
NOT_MAP = [(0, 0, 2424, 1870), ARROW, (5270, 0, 5904, 1110), (5470, 3180, 5904, 4110)]
SYMBOLS = {0xf06c: 'circle', 0xf06e: 'square', 0xf074: 'diamond', 0xf075: 'diamond'}
# the page's key: the glades' numbers
GLADES = ["Ralph's Reach", 'Crystal', 'Bushwacker', 'Chillway', 'Cruiser', 'Bling', 'Cariboo', 'Coquihalla', 'Cahilty',
          'Lonesome Fir', "Grannie Greene's", 'Three Bears', 'Bug Out', 'Cześć', 'Hasta La Vista', "Ça M'a Fait Plaisir"]
NAME_FONTS = ('GothamNarrow-Bold', 'GothamNarrow-Medium', 'Wingdings-Regular', 'Webdings')


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'sp_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


def col(c):
    return tuple(round(v, 2) for v in c)


def image(panel, R, W):
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return
    pymupdf.open(PDF)[0].get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(out)
    if panel == 'main':
        im = Image.open(out).convert('RGB')
        x0, y0 = R.CLIP[:2]
        ImageDraw.Draw(im).rectangle((0, 0, (INSET[2] - x0) * R.SCALE, (INSET[3] - y0) * R.SCALE), fill='white')
        im.save(out)


def lines(panel, R, W):
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', ','.join(map(str, R.CLIP)), '--scale',
            str(R.SCALE), '--min-width', '5.5', '--max-width', '9.5', '--min-length', '8', '--out',
            os.path.join(W, 'pieces.json')]
    for cls, c in (('green', GREEN), ('blue', BLUE), ('black', BLACK), ('orange', YELLOW), ('orange', YELLOW2),
                   ('red', RED)):
        args += ['--color', f'{cls}={",".join(map(str, c))}']
    for e in NOT_MAP if panel == 'main' else [ARROW]:
        args += ['--exclude', ','.join(map(str, e))]
    print(f'  {panel}: {run(*args).strip().splitlines()[-1]}')
    f = os.path.join(W, 'pieces.json')
    doc = json.load(open(f))
    if panel == 'main':  # the inset's lines that run out from under its frame into this panel's clip
        x0, y0, x1, y1 = R.CLIP
        kept = [p for p in doc['polylines'] if not all(
            inside((x0 + x * (x1 - x0) / 100, y0 + y * (y1 - y0) / 100), INSET_LINES) for x, y in p['points'])]
        print(f"  main: {len(doc['polylines']) - len(kept)} of the inset's lines left out")
        doc['polylines'] = [{**p, 'id': i} for i, p in enumerate(kept)]
    # lines that run on past the picture, cut at its edge: McGillivray Ski-Back at the page's foot; Juniper Ridge,
    # Round-A-Bout and 7 Mile Road at the inset's frame
    for p in doc['polylines']:
        pts = p['points']
        if not all(0 <= v <= 100 for v in pts[0]):
            pts.reverse()
        n = next((i for i, q in enumerate(pts) if not all(0 <= v <= 100 for v in q)), None)
        if n is None:
            continue
        (ax, ay), (bx, by) = pts[n - 1], pts[n]
        t = min([(100 - u) / (v - u) for u, v in ((ax, bx), (ay, by)) if v > 100]
                + [u / (u - v) for u, v in ((ax, bx), (ay, by)) if v < 0])
        p['points'] = pts[:n] + [[round(ax + t * (bx - ax), 2), round(ay + t * (by - ay), 2)]]
    json.dump(doc, open(f, 'w'))


def labels(panel, R, W, L):
    out = []
    for lab in L:
        if lab['font'] not in NAME_FONTS or not inside(lab['c'], R.CLIP) \
                or panel == 'main' and any(inside(lab['c'], e) for e in NOT_MAP):
            continue
        c, t = col(lab['color']), lab['text']
        if t.isdigit() and c == (1.0, 1.0, 1.0) and 24 < lab['size'] < 27 and lab['font'] == 'GothamNarrow-Bold':
            out.append({**lab, 'text': GLADES[int(t) - 1] + ' Glades', 'pts': [lab['c']]})
            continue
        if c not in (GREEN, BLUE, BLACK, ORANGE, RED):
            continue
        pts = lab['pts']
        while t and 0xf000 <= ord(t[0]) <= 0xf0ff:  # the symbol's own character
            t, pts = t[1:].strip(), pts[1:]
        if not t:
            continue
        n = len(pts)
        out.append({**lab, 'text': t, 'pts': pts, 'c': [round(sum(p[k] for p in pts) / n, 1) for k in (0, 1)]})
    json.dump(out, open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    print(f'  {panel}: {len(out)} text objects')


def symbols(panel, R, W, page):
    x0, y0 = R.CLIP[:2]
    found = []  # (type, centre, size): each symbol character once (the halo's copy aside)
    for s in page.get_texttrace():
        for ch in s['chars']:
            kind = SYMBOLS.get(ch[0])
            b = ch[3]
            c = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)
            if kind and col(s['color']) in (GREEN, BLUE, BLACK) and inside(c, R.CLIP) \
                    and not (panel == 'main' and any(inside(c, e) for e in NOT_MAP)) \
                    and not any(math.dist(c, f[1]) < 4 for f in found):
                found.append((kind, c, s['size']))
    out, used = [], set()
    for i, (kind, c, size) in enumerate(found):
        if i in used:
            continue
        j = next((j for j in range(i + 1, len(found)) if kind == found[j][0] == 'diamond' and j not in used
                  and math.dist(c, found[j][1]) < 1.1 * size), None)
        if j is not None:  # two diamonds side by side: an expert run's
            used.add(j)
            kind, c = 'double-diamond', tuple((a + b) / 2 for a, b in zip(c, found[j][1]))
        out.append({'type': kind, 'src': [round((c[0] - x0) * R.SCALE, 2), round((c[1] - y0) * R.SCALE, 2)],
                    'sizePt': round(size, 2)})
    json.dump(out, open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
    print(f'  {panel}: symbols', {k: sum(s['type'] == k for s in out) for k in sorted({s['type'] for s in out})})


if __name__ == '__main__':
    f = os.path.join(ROOT, 'labels.json')
    run('python3', f'{T}/pdf_labels.py', PDF, '--out', f)
    L, page = json.load(open(f)), pymupdf.open(PDF)[0]
    for panel, _name in PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        image(panel, R, W)
        lines(panel, R, W)
        labels(panel, R, W, L)
        symbols(panel, R, W, page)
