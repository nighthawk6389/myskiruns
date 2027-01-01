"""Boyne Mountain: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/boyne-mountain/prepare.py      # regen.sh runs it

- Image: the PDF's picture, cut to the map (resort.CLIP: its key is left off).
- Lines: each group's thin strokes, run on under the name, on the picture by resort.VICOMAP_AFFINE. A name's own stroke (its coloured
  pill) is a line only where no thin one runs under it: Dave's Glade, Ron's Run, Doc's Canal. An end that stops short of its run's
  printed symbol goes on to the symbol's middle. A green or blue line is then moved onto the picture's own, by the
  offset of its ink (on_ink(): at most 1.5 px, on Miller's Time).
  names.LINES are the glades without a stroke and the terrain parks.
- Names: each group's white letters, split where they jump (a name printed twice).
- Symbols: each group's small fills in its line's colour: a circle, a square, a diamond, or two diamonds in one outline.

Writes, in $BOYNE_MOUNTAIN_WORK (default work/boyne-mountain): map.png, pieces.json, printed.json ({labels, symbols}, map px).
"""
import importlib.util
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, T)
from vicomap import dense_pts  # noqa: E402


def module(name):
    spec = importlib.util.spec_from_file_location(f'boyne_{name}', os.path.join(HERE, f'{name}.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


N, R = module('names'), module('resort')
W = os.path.abspath(os.environ.get('BOYNE_MOUNTAIN_WORK', os.path.join(REPO, 'work/boyne-mountain')))
CLS = {'#139470': 'green', '#139570': 'green', '#03946f': 'green', '#29357c': 'blue', '#030404': 'black'}
INK = {'green': (19, 148, 112), 'blue': (41, 53, 124)}  # the lines' colours on the picture
THIN = (5, 7)  # units: a run's line is 5.15 to 6.18 wide, its name's pill 12.88 or more, the lift figures' strokes under 1


def px(p):
    a, b, c, d, e, f = R.VICOMAP_AFFINE
    return (a * p[0] + b * p[1] + c, d * p[0] + e * p[1] + f)


def tool(*args):
    p = subprocess.run(['python3', '-I', *args], capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stdout + p.stderr)
    return p.stdout


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        whole = os.path.join(W, 'page.png')
        tool(os.path.join(T, 'extract_pdf_image.py'), os.path.join(W, 'map_2023-24.pdf'), whole)
        Image.open(whole).convert('RGB').crop(R.CLIP).save(out)
    return np.asarray(Image.open(out).convert('RGB')).astype(float)


def groups():
    print(' ', tool(os.path.join(T, 'vicomap.py'), 'parse', os.path.join(W, 'vicomap'), '--detail').splitlines()[0].split(';')[0])
    G = {t['name']: t for t in json.load(open(os.path.join(W, 'vicomap/trails.json')))['trails']}
    read = {g for _n, g, _a in N.RUNS}
    if read != set(G):
        sys.exit(f'groups not read in names.py: {sorted(set(G) - read)}; gone from the interactive map: {sorted(read - set(G))}')
    return G


def rdp(pts, tol):
    if len(pts) < 3:
        return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    n = math.hypot(bx - ax, by - ay) or 1e-9
    d = [abs((by - ay) * (x - ax) - (bx - ax) * (y - ay)) / n for x, y in pts[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    return [pts[0], pts[-1]] if d[i] <= tol else rdp(pts[:i + 2], tol)[:-1] + rdp(pts[i + 1:], tol)


def on_ink(pts, mask, covered, reach=6):
    """The line moved onto the picture's: at every px along it, the middle of the run of ink across it nearest to it, within reach px
    (none where the line is covered, near a letter or a symbol), the offsets smoothed over 40 px and joined across the gaps."""
    p = np.array(dense_pts(pts, 1.0))
    t = np.gradient(p, axis=0)
    t /= np.maximum(np.hypot(*t.T), 1e-9)[:, None]
    nrm = np.c_[-t[:, 1], t[:, 0]]
    k = np.arange(-reach - 3, reach + 3.5, 0.5)
    h, w = mask.shape
    at = (p[:, None] + nrm[:, None] * k[None, :, None]).round().astype(int)
    hit = mask[at[..., 1].clip(0, h - 1), at[..., 0].clip(0, w - 1)]
    off = np.full(len(p), np.nan)
    for i, row in enumerate(hit):
        edge = np.flatnonzero(np.diff(np.r_[0, row, 0]))
        runs = [((k[a] + k[b - 1]) / 2, k[b - 1] - k[a]) for a, b in zip(edge[::2], edge[1::2])]
        runs = [m for m, size in runs if 2 <= size <= 7 and abs(m) <= reach]
        if runs and np.hypot(*(covered - p[i]).T).min() > 18:
            off[i] = min(runs, key=abs)
    ok = np.flatnonzero(~np.isnan(off))
    if len(ok) < 10:
        return pts, 0.0
    smooth = np.array([np.median(off[ok[abs(ok - i) <= 20]]) if (abs(ok - i) <= 20).any() else np.nan for i in range(len(p))])
    good = ~np.isnan(smooth)
    smooth = np.interp(np.arange(len(p)), np.flatnonzero(good), smooth[good])
    smooth = np.convolve(np.pad(smooth, 10, mode='edge'), np.ones(21) / 21, 'valid')
    return [tuple(q) for q in p + nrm * smooth[:, None]], float(abs(smooth).max())


def symbol(f):
    """A fill that is a run's symbol: its box, 13 to 24 units each way, and its outline of curves (a circle) or straight sides."""
    w, h = f['box'][2] - f['box'][0], f['box'][3] - f['box'][1]
    body = f['cmds'].strip('MZ')
    if CLS.get(f['fill']) is None or not 12 < min(w, h) <= max(w, h) < 24 or body not in ('cccc', 'llll', 'llllllll'):
        return None
    return ('circle' if body == 'cccc' else 'double-diamond' if body == 'llllllll'
            else 'square' if CLS[f['fill']] == 'blue' else 'diamond')


def is_letter(f):
    return f['fill'] == '#fff' and max(f['box'][2] - f['box'][0], f['box'][3] - f['box'][1]) < 16


def middle(box):
    return px(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2))


def printed(G):
    """[(run's name, line colour, its symbols [(shape, middle)], its names [[first letter's middle, last letter's], ...])]."""
    out = []
    for nm, g, _a in N.RUNS:
        t = G[g]
        syms = [(symbol(f), middle(f['box'])) for f in t['fills'] if symbol(f)]
        letters = [middle(f['box']) for f in t['fills'] if is_letter(f)]
        words = [[letters[0]]]
        for a, b in zip(letters, letters[1:]):
            if math.dist(a, b) > 40 and min(math.dist(b, q) for q in words[-1]) > 40:
                words.append([])
            words[-1].append(b)
        spans = [max(((a, b) for a in ws for b in ws), key=lambda ab: (round(math.dist(*ab), 3), ab[0] < ab[1])) for ws in words]
        col = CLS[next(s['stroke'] for s in t['styles'])] if t['styles'] else CLS[next(f['fill'] for f in t['fills'] if symbol(f))]
        out.append((nm, col, syms, [list(s) for s in spans]))
    for nm in N.PARKS:
        ln = N.LINES[nm]
        out.append((nm, 'blue', [], [[ln[len(ln) // 2 - 1], ln[len(ln) // 2]]]))
    return out


def lines(G, P, img):
    """{run's name: its lines, in map px}."""
    masks = {c: np.linalg.norm(img - np.array(rgb), axis=2) < 60 for c, rgb in INK.items()}
    covered = np.array([middle(f['box']) for t in G.values() for f in t['fills'] if symbol(f) or is_letter(f)])
    out, moved = {}, []
    groups_of = {nm: g for nm, g, _a in N.RUNS}
    for nm, col, syms, _names in P:
        if nm in N.LINES:
            out[nm] = [N.LINES[nm]]
            continue
        t = G[groups_of[nm]]
        thin = [[px(q) for q in pl] for pl, s in zip(t['lines'], t['styles']) if THIN[0] <= s['width'] < THIN[1]]
        pill = [[px(q) for q in pl] for pl, s in zip(t['lines'], t['styles']) if s['width'] > 10]
        under = [q for pl in thin for q in dense_pts(pl, 1.0)]
        for pl in pill:
            d = dense_pts(pl, 1.0)
            if not under or sum(min(math.dist(q, u) for u in under) < 5 for q in d) < 0.5 * len(d):
                thin.append(pl)
        mine = []
        for pl in thin:
            far = 0.0
            if col != 'black':  # a black line lies right as it is, and the lights' rims and tree trunks are black too
                pl, far = on_ink(pl, masks[col], covered)
            if far > 1:
                moved.append(f'{nm} {far:.1f}')
            mine.append(rdp(dense_pts(pl, 1.0), 0.5))
        for _shape, c in syms:
            if min(math.dist(c, q) for pl in mine for q in dense_pts(pl, 1.0)) < 4:
                continue
            d, pl, end = min((math.dist(c, pl[e]), i, e) for i, pl in enumerate(mine) for e in (0, -1))
            if d < 20:
                mine[pl] = [c] + mine[pl] if end == 0 else mine[pl] + [c]
        out[nm] = mine
    print('  moved onto the picture by more than 1 px:', ', '.join(moved) or 'none')
    return out


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    img = image()
    G = groups()
    P = printed(G)
    L = lines(G, P, img)
    w, h = R.CLIP[2], R.CLIP[3]
    pieces, labs, syms = [], [], []
    for i, (nm, col, sy, names) in enumerate(P):
        for pl in L[nm]:
            pieces.append({'id': len(pieces), 'cls': col, 'lengthPx': round(sum(map(math.dist, pl, pl[1:]))), 'name': nm,
                           'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in pl]})
        syms += [{'t': t, 'c': [round(v, 2) for v in c], 'group': nm} for t, c in sy]
        for j, span in enumerate(names):
            labs.append({'seq': 100 * i + j, 'text': nm, 'color': col, 'size': 10, 'pts': [[round(v, 2) for v in q] for q in span],
                         'c': [round(sum(q[a] for q in span) / 2, 2) for a in (0, 1)]})
    json.dump({'_source': R.SOURCE, 'polylines': pieces}, open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labs, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(pieces)} lines of {len(L)} runs, {len(labs)} names, {len(syms)} symbols')
