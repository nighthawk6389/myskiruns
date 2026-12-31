"""Nakiska: from the resort's trail map PDF of December 2025 and its 2026-27 PNG (regen.sh fetches both), the inputs
pdf_resort.py reads.

- Image: the PDF's page (all vectors, so sharp at any size) over its drawing (CLIP) at SCALE. The 2026-27 PNG is the same artboard at
  150 dpi: of the two, only three boxes of text differ (BOXES: the day lodge's dining options, the responsibility code and the
  table of lifts), and those are this season's, from the PNG.
- Lines: every run is a filled outline about 1 pt wide, whole, on under its symbols (pdf_outline_lines.py: centre lines), in the
  runs' three colours. The signs' and boxes' letters and frames in the same black are left out by place (SIGNS). A centre line
  hooks to one side in its outline's round ends and stumbles at corners: ends() and smooth() put that right. Chiniki Cut-Off and Goodstoney By-Pass are one
  outline, and Gold Road and Ralley Alley go wrong at an end or a bend: read from the outlines' own points (SPLICES).
- Symbols: a green disc, a blue square, a black diamond or two, by shape; the number in each was read on crops
  (resort.NUMBERS). A symbol with no number read, or a number with no symbol, stops the build.

Writes in $NAKISKA_WORK (default work/nakiska): map.png, pieces.json, printed.json (a label at every number, PDF points),
symbols.json (map px).
"""
import json
import math
import os
import subprocess
import sys

import numpy as np
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
W = os.path.abspath(os.environ.get('NAKISKA_WORK', os.path.join(REPO, 'work/nakiska')))
PDF, PNG = os.path.join(W, 'map_2025.pdf'), os.path.join(W, 'map_2026-27.png')
sys.path[:0] = [HERE, T]
from resort import CLIP, NUMBERS, SCALE, name_of  # noqa: E402

GREEN, BLUE, BLACK = (0.0, 0.62, 0.3), (0.0, 0.54, 0.81), (0.14, 0.12, 0.13)
PNG_DPI = 150
BOXES = [(27, 500, 150, 584), (872, 406, 1026, 571), (867, 588, 1050, 676)]  # PDF points
# PDF points: the logo, the inset and the boxes on the left; Monster Glades' name; the lodge's and snowshoeing's signs; the boxes on the right
SIGNS = [(0, 0, 330, 555), (0, 555, 235, 681), (940, 20, 1040, 84), (735, 265, 814, 312), (836, 315, 875, 336), (540, 585, 1075, 681),
         (640, 490, 1075, 585), (870, 405, 1075, 585)]

# map px, read from the outlines' own points: the two lines drawn as one outline
CHINIKI = [(1347, 1194.5), (1348.5, 1203), (1349.2, 1213.2), (1348.6, 1221.5), (1347, 1229.4), (1343.4, 1237), (1338.4, 1243.9), (1335.5, 1246.9)]
GOODSTONEY = [(1445.7, 1209.4), (1434.2, 1205.1), (1422, 1202), (1409.3, 1201), (1399.5, 1202.3), (1390.2, 1205.6), (1377, 1214.5),
              (1367.9, 1221.5), (1356.9, 1230.2), (1345.5, 1239.1), (1335.5, 1246.9)]
# ... and the stretches where a centre line went wrong: (an end of the line?, its points)
SPLICES = [
    (True, [(2468.7, 337.9), (2449, 336.8), (2430, 332.5), (2415.2, 327.1), (2399.6, 320.8), (2391.7, 316.5)]),  # Gold Road's top
    (False, [(2440, 378.4), (2433, 379.8), (2424, 379.6), (2419.8, 380.6), (2418.3, 382.6), (2420.3, 385.2), (2430, 390.3)]),  # its bend
    (True, [(2680.6, 1046), (2668, 1048), (2657, 1049.3), (2647, 1049.5), (2641, 1049.2), (2635, 1048)]),  # its foot
    (True, [(1783.4, 900.8), (1771.7, 909.7), (1759.5, 918.5)]),  # Ralley Alley's top half
    (True, [(1741.8, 1028), (1742.2, 1059)]),  # its lower half
]


def box(b):
    return ','.join(map(str, b))


def col(c):
    return tuple(round(v, 2) for v in c) if c else None


def image(page):
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return
    pm = page.get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE), clip=pymupdf.Rect(*CLIP), alpha=False)
    im = Image.frombytes('RGB', (pm.width, pm.height), pm.samples)
    new, k = Image.open(PNG).convert('RGB'), PNG_DPI / 72
    for b in BOXES:
        size = round((b[2] - b[0]) * SCALE), round((b[3] - b[1]) * SCALE)
        im.paste(new.resize(size, Image.LANCZOS, box=[v * k for v in b]),
                 (round((b[0] - CLIP[0]) * SCALE), round((b[1] - CLIP[1]) * SCALE)))
    im.save(out)


def lines():
    cmd = ['python3', f'{T}/pdf_outline_lines.py', PDF, '--clip', box(CLIP), '--scale', str(SCALE), '--max-width', '3', '--dash', '1',
           '--min-length', '8', '--dark', 'black', '--dark-min', '20', '--caps', '--rings', '--out', os.path.join(W, 'pieces.json')]
    for c, v in (('blue', BLUE), ('green', GREEN), ('black', BLACK)):
        cmd += ['--color', f'{c}={box(v)}']
    for b in SIGNS:
        cmd += ['--exclude', box(b)]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    print(' ', p.stdout.strip().split('/')[-1])


def along(q, far):
    """(the point `far` px along the line, how many of its points lie before that)"""
    for i, (a, b) in enumerate(zip(q, q[1:])):
        n = math.dist(a, b)
        if n >= far:
            return (a[0] + (b[0] - a[0]) * far / n, a[1] + (b[1] - a[1]) * far / n), i + 1
        far -= n
    return q[-1], len(q) - 1


def ends(q):
    """The line with points under 3 px apart thinned out, and each end's hook (in the round cap: the last 7 px) made straight."""
    for _ in range(2):
        (a, i), (b, _j) = along(q, 7), along(q, 14)
        n = math.dist(a, b)
        u = (a[0] - b[0]) / n, (a[1] - b[1]) / n
        t = (q[0][0] - a[0]) * u[0] + (q[0][1] - a[1]) * u[1]
        q = [(a[0] + u[0] * t, a[1] + u[1] * t), a, *q[i:]][::-1]
    return q


def steps(q):
    """The line as points a pixel apart."""
    p = np.array(q)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], max(2, round(s[-1])) + 1)
    return np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1)


def smooth(q):
    """The line without the small loops the pairing leaves at a sharp corner, its steps of a pixel or two evened out (a Gaussian
    2.5 px wide along it, ends kept) and its needless points dropped."""
    i = 0
    while i < len(q) - 1:
        far, last = 0, None
        for j in range(i + 1, len(q)):
            far += math.dist(q[j - 1], q[j])
            if far > 40:
                break
            if far > 6 and math.dist(q[i], q[j]) < 3:
                last = j
        if last and last < len(q) - 1:
            q = [*q[:i + 1], *q[last + 1:]]
        i += 1
    p = steps(q)
    ext = np.concatenate([2 * p[0] - p[8:0:-1], p, 2 * p[-1] - p[-2:-10:-1]])
    k = np.exp(-np.arange(-8, 9) ** 2 / (2 * 2.5 ** 2))
    p = np.stack([np.convolve(ext[:, c], k / k.sum(), 'valid') for c in (0, 1)], 1)
    keep, todo = {0, len(p) - 1}, [(0, len(p) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        u = (p[b] - p[a]) / (np.hypot(*(p[b] - p[a])) or 1)
        off = np.abs((p[a + 1:b, 0] - p[a, 0]) * u[1] - (p[a + 1:b, 1] - p[a, 1]) * u[0])
        if off.max() > 0.25:
            m = a + 1 + int(off.argmax())
            keep.add(m)
            todo += [(a, m), (m, b)]
    return [tuple(p[k]) for k in sorted(keep)]


def tidy():
    path = os.path.join(W, 'pieces.json')
    d, (w, h) = json.load(open(path)), ((CLIP[2] - CLIP[0]) * SCALE, (CLIP[3] - CLIP[1]) * SCALE)
    px = {p['id']: [(x * w / 100, y * h / 100) for x, y in p['points']] for p in d['polylines']}
    fine = {i: steps(q) for i, q in px.items()}

    def at(p):
        i = min(fine, key=lambda k: min(math.dist(p, q) for q in fine[k]))
        assert min(math.dist(p, q) for q in fine[i]) < 4, (p, 'no line there')
        return i
    both, spliced = at(GOODSTONEY[3]), [at(pts[0]) for _e, pts in SPLICES]
    px = {i: ends(q) for i, q in px.items()}
    for n, (end, pts) in zip(spliced, SPLICES):
        q = [tuple(p) for p in steps(px[n])]
        if end and math.dist(q[0], pts[-1]) < math.dist(q[-1], pts[-1]):
            q = q[::-1]
        i = min(range(len(q)), key=lambda k: math.dist(q[k], pts[0]))
        j = len(q) if end else min(range(len(q)), key=lambda k: math.dist(q[k], pts[-1]))
        if j < i:
            i, j, pts = j, i, pts[::-1]
        px[n] = [*(p for p in q[:i + 1] if math.dist(p, pts[0]) > 5), *pts, *(p for p in q[j:] if math.dist(p, pts[-1]) > 5)]
    px[both] = GOODSTONEY
    new = max(px) + 1
    d['polylines'].append({**next(p for p in d['polylines'] if p['id'] == both), 'id': new})
    px[new] = CHINIKI
    for p in d['polylines']:
        p['points'] = [[round(x / w * 100, 3), round(y / h * 100, 3)] for x, y in smooth(px[p['id']])]
    json.dump(d, open(path, 'w'))


def symbols(page):
    """[(type, number, centre in PDF points, width)]: each run's symbols."""
    shapes = []
    for d in page.get_drawings():
        k, r = col(d.get('fill')), d['rect']
        kinds = ''.join(i[0] for i in d['items'])
        t = {(GREEN, 'cccc'): 'circle', (BLUE, 'llll'): 'square', (BLACK, 'llll'): 'diamond', (BLACK, 'llllllll'): 'double-diamond'}.get((k, kinds))
        if not t or not (7.8 < r.width < 15 and 7 < r.height < 10.5) or any(r in pymupdf.Rect(*b) for b in SIGNS):
            continue
        shapes.append((t, ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2), r.width))
    out, used = [], set()
    for n, at in NUMBERS.items():
        for p in at:
            near = [i for i, s in enumerate(shapes) if math.dist(s[1], p) < 3]
            assert near, (n, p, 'no symbol there')
            used.update(near)
            c = {round(shapes[i][1][0]) for i in near}
            t = shapes[near[0]][0]
            if t == 'diamond' and max(c) - min(c) > 2:  # 32: two single diamonds side by side
                t = 'double-diamond'
            out.append((t, n, p if len(c) > 1 else shapes[near[0]][1], shapes[near[0]][2]))
    left = [s for i, s in enumerate(shapes) if i not in used and s[1][1] < CLIP[3]]
    assert not left, ('symbols with no number read', left)
    return out


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    page = pymupdf.open(PDF)[0]
    image(page)
    lines()
    tidy()
    syms, (x0, y0) = symbols(page), CLIP[:2]
    json.dump([{'type': t, 'group': name_of(n, t), 'src': [round((c[0] - x0) * SCALE, 2), round((c[1] - y0) * SCALE, 2)],
                'sizePt': round(w, 2)} for t, n, c, w in syms], open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
    json.dump([{'seq': 0, 'text': name_of(n, t), 'color': [1, 1, 1], 'font': 'number', 'size': 5,
                'c': [round(v, 1) for v in c], 'pts': [[round(v, 1) for v in c]]} for t, n, c, _w in syms],
              open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    print(f'  {len(syms)} symbols:', ' '.join(
        f"{n}{ {'circle': 'g', 'square': 'b', 'diamond': 'k', 'double-diamond': 'kk'}[t]}" for t, n, _c, _w in syms))
