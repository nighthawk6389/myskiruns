"""49 Degrees North: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/49-degrees-north/prepare.py      # regen.sh runs it

- Image: the interactive map as its page draws it, at resort.SCALE_SVG px per unit, cut to resort.VIEW: the painting, the
  SVG's lines (its own style sheet after the page's), the image of names and symbols (tools/trailmap/compose_layers.cjs).
  Boothill's ink (its line, name and diamond) is laid on the painting first, from the downloadable map (names.BOOTHILL).
- Lines: the SVG's groups under "TRAILS", named by names.py; a glade's dotted outline, and the stretch through its name.
- Names and symbols: names.py's.

Writes, in $FORTYNINE_WORK (default work/49-degrees-north): map.svg (cut from the page), map.png, pieces.json, printed.json
({labels, symbols}, map px).
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, T)
import importlib.util  # noqa: E402

from vicomap import NUM, dense_pts, path_lines  # noqa: E402


def module(name):
    spec = importlib.util.spec_from_file_location(f'fortynine_{name}', os.path.join(HERE, f'{name}.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


N, R = module('names'), module('resort')
W = os.path.abspath(os.environ.get('FORTYNINE_WORK', os.path.join(REPO, 'work/49-degrees-north')))
S = R.SCALE_SVG
INK = {'st45': 'green', 'st4': 'blue', 'st00': 'black', 'st3': 'black'}  # st3: the glades' white dots


def px(x, y):
    """A point of the page's map, in map px."""
    return ((x - R.VIEW[0]) * S, (y - R.VIEW[1]) * S)


def download(u, v):
    """A point of the downloadable map (px), in the page's units."""
    a, b, c, d, e, f = R.DOWNLOAD
    return (a * u + b * v + c, d * u + e * v + f)


def page():
    """The map's SVG, and the page's style sheet for it."""
    s = open(os.path.join(W, 'trail-map-stats.html'), encoding='utf-8', errors='replace').read()
    i = s.rindex('<svg', 0, s.index('viewBox="0 0 1097.3 664.2"'))
    svg = s[i:s.index('</svg>', i) + 6]
    open(os.path.join(W, 'map.svg'), 'w', encoding='utf-8').write(svg)
    i = s.index('<style type="text/css">.hide')
    return svg, s[s.index('>', i) + 1:s.index('</style>', i)]


# --- the image ----------------------------------------------------------------------------------------------------

def painting(out):
    """This season's painting at the map's scale, with Boothill's ink from the downloadable map on it."""
    size = tuple(round(v * S) for v in R.UNITS)
    base = Image.open(os.path.join(W, '49N-Map-BG.jpg')).convert('RGB').resize(size, Image.LANCZOS)
    a, b, c, d, e, f = R.DOWNLOAD
    m = np.linalg.inv(np.array([[a * S, b * S, c * S], [d * S, e * S, f * S], [0, 0, 1]]))
    dl = Image.open(os.path.join(W, 'map_2026-27.jpg')).convert('RGB').transform(
        size, Image.AFFINE, tuple(m[0]) + tuple(m[1]), Image.BICUBIC)
    mask = Image.new('L', size, 0)
    dr = ImageDraw.Draw(mask)

    def at(p):
        x, y = download(*p)
        return (x * S, y * S)
    line = [at(p) for p in N.BOOTHILL]
    dr.line(line, fill=255, width=10, joint='curve')
    x0, y0, x1, y1 = N.BOOTHILL_NAME
    dr.rectangle([at((x0, y0)), at((x1, y1))], fill=255)
    (x, y), r = N.BOOTHILL_DIAMOND
    dr.polygon([at(p) for p in ((x, y - r), (x + r, y), (x, y + r), (x - r, y))], fill=255)
    Image.composite(dl, base, mask.filter(ImageFilter.GaussianBlur(1.2))).save(out)


def image(svg, css):
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return
    painting(os.path.join(W, 'painting.png'))
    own = re.search(r'<style>(.*?)</style>', svg, re.S)[1]
    drawn = re.sub(r'<image[^>]*/>', '', svg)  # the painting and the names are laid under and over it
    drawn = drawn.replace('viewBox="0 0 1097.3 664.2"', 'viewBox="0 0 %g %g"' % R.UNITS, 1)  # the images' size: unscaled
    drawn = re.sub(r'<style>.*?</style>', lambda _m: f'<style>{css}{own}</style>', drawn, flags=re.S)
    open(os.path.join(W, 'lines.svg'), 'w', encoding='utf-8').write(drawn)
    Image.open(os.path.join(W, '49N-Map-Overlay.gif')).convert('RGBA').save(os.path.join(W, 'overlay.png'))
    env = dict(os.environ)
    if 'PLAYWRIGHT_PATH' not in env:
        root = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
        env['PLAYWRIGHT_PATH'] = os.path.join(root, 'playwright')
    subprocess.run(['node', os.path.join(T, 'compose_layers.cjs'), '--base', os.path.join(W, 'painting.png'),
                    '--layers', f"{os.path.join(W, 'lines.svg')},{os.path.join(W, 'overlay.png')}",
                    '--units', ','.join(map(str, R.UNITS)), '--view', ','.join(map(str, R.VIEW)), '--scale', str(S),
                    '--out', out], check=True, env=env)


# --- the lines ----------------------------------------------------------------------------------------------------

def groups(svg):
    """{group id: [(class, [(x, y), ...])]} of the runs' groups."""
    t = svg[svg.index('<!-- TRAILS (START)'):svg.index('<!-- TRAILS (END)')]
    out = {}
    for m in re.finditer(r'<g id="([^"]+)"[^>]*>(.*?)</g>', t, re.S):
        els = []
        for e in re.finditer(r'<(\w+)\b([^>]*)/>', m[2]):
            at = dict(re.findall(r'([\w-]+)="([^"]*)"', e[2]))
            if e[1] == 'path':
                pls = path_lines(at['d'])
            elif e[1] == 'polygon':
                v = [float(x) for x in NUM.findall(at['points'])]
                p = list(zip(v[::2], v[1::2]))
                pls = [p + p[:1]]
            else:
                sys.exit(f'{m[1]}: a {e[1]} not handled')
            els += [(at['class'], p) for p in pls]
        out[m[1]] = els
    return out


def rdp(pts, tol):
    if len(pts) < 3:
        return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    n = math.hypot(bx - ax, by - ay)
    d = [abs((by - ay) * (x - ax) - (bx - ax) * (y - ay)) / n if n > 1e-6 else math.hypot(x - ax, y - ay)
         for x, y in pts[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    if d[i] <= tol:
        return [pts[0], pts[-1]]
    return rdp(pts[:i + 2], tol)[:-1] + rdp(pts[i + 1:], tol)


def lines(G):
    used = {g for g, *_ in N.RUNS.values() if g}
    if used != set(G):
        sys.exit(f'groups not read in names.py: {sorted(set(G) - used)}; gone from the page: {sorted(used - set(G))}')
    w, h = R.CLIP[2], R.CLIP[3]
    out, cls = [], {}
    for nm, (g, *_rest) in N.RUNS.items():
        mine = [(INK[c], p) for c, p in G.get(g, [])]
        if nm == 'Boothill':
            mine = [('black', [download(*p) for p in N.BOOTHILL])]
        if nm in N.GLADES:
            mine.append(('black', N.GLADES[nm]))
        cls[nm] = mine[0][0] if mine else 'blue'  # (Hobbit Forest: its name in blue)
        for c, p in mine:
            p = rdp(dense_pts([px(*q) for q in p], 1.0), 0.6)
            out.append({'id': len(out), 'cls': c, 'lengthPx': round(sum(map(math.dist, p, p[1:]))), 'name': nm,
                        'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in p]})
    json.dump({'_source': R.SOURCE, 'polylines': out}, open(os.path.join(W, 'pieces.json'), 'w'))
    print(f"  {len(out)} lines of {len({p['name'] for p in out})} runs")
    return cls


def labels(cls):
    k = R.UNITS[0] / 2286  # names.py's px of the half-size image, in units
    labs, syms = [], []
    for i, (nm, (_g, _basin, sy, ends)) in enumerate(N.RUNS.items()):
        shape = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}[cls[nm]]
        if nm in N.EXPERT:
            sy = [tuple(sum(v) / 2 for v in zip(*sy))]
            shape = 'double-diamond'
        syms += [{'t': shape, 'c': [round(v, 2) for v in px(*c)], 'group': nm} for c in sy]
        # an upper half without a name of its own on the map stands at its symbol
        spans = [[px(x * k, y * k) for x, y in e] for e in ends] or [[px(*sy[0])]]
        for j, p in enumerate(spans):
            p = [[round(v, 2) for v in q] for q in p]
            labs.append({'seq': 100 * i + j, 'text': nm, 'color': cls[nm], 'size': 22, 'pts': p,
                         'c': [round(sum(q[a] for q in p) / len(p), 2) for a in (0, 1)]})
    json.dump({'labels': labs, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(labs)} names, {len(syms)} symbols')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    SVG, CSS = page()
    image(SVG, CSS)
    labels(lines(groups(SVG)))
