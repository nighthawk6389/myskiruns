"""Sugar Bowl: the map image, line pieces, printed names and symbols, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/sugar-bowl/prepare.py      # regen.sh runs it

The resort's interactive map (sugarbowl.com/interactive-map) is this season's map in layers: a painting (1190 px wide)
under two SVGs, one with the lifts, lodges and signs, one with a group per run, `<g id="run_4004">`, holding the
run's line, its name's outlined letters and its symbol. The conditions page numbers its runs alike (`run_id_4004`:
report.json, read by status_report.py), so a group's name, rating and lift are the resort's own.

- Image: the painting last season's PDF embeds (the same picture, 2431 px wide) under the two SVGs, at resort.SCALE px
  per SVG unit, cut to resort.VIEW (tools/trailmap/compose_layers.cjs; the units are the painting's 1190 x 835).
- Lines: per group, its strokes in a run's colour, and Trolley Lane's (black dashes on yellow); a line drawn as a
  filled outline (Trailblazer, Pioneer Trail, Pine Marten, The Other One) and a terrain park's purple band by its
  middle. Each carries its run's name (resort.GROUPED). Its class is the run's rating, not its ink.
- Symbols: a group's four equal sides (a square in blue, a diamond in black; two diamonds a double) or round green
  fill, 11 to 60 square units.
- Names: a group's other fills in a run's colour (white in a park's band), in drawing order, split where they jump
  ("(Easiest Way Down)" printed on along the run is a second label), each letter on the
  curve its name is set along (smooth()); a name on two lines is marked two_line.

Writes, in $SUGAR_BOWL_WORK (default work/sugar-bowl): map.png, pieces.json, printed.json ({labels, symbols}, map px).
"""
import json
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, HERE)
sys.path.insert(0, T)
from resort import CLIP, NAME_OF, NOTED, RATED, SCALE_SVG, VIEW  # noqa: E402
import raster_lines as RL  # noqa: E402
from vicomap import NUM, dense_pts, path_lines  # noqa: E402

W = os.path.abspath(os.environ.get('SUGAR_BOWL_WORK', os.path.join(REPO, 'work/sugar-bowl')))
NS = '{http://www.w3.org/2000/svg}'
INK = {'#00aeea': 'blue', '#00aee9': 'blue', '#29b050': 'green', '#2ab050': 'green', '#2bb151': 'green',
       '#232728': 'black', '#232829': 'black', '#231f20': 'black', '#000': 'black'}
WHITE = {'#fff', '#ffffff'}
BAND = '#674988'  # a terrain park's band
CLS = {1: 'green', 2: 'blue', 3: 'black', 4: 'black', 5: 'blue'}  # the report's ratings (5: a park)


def painting(out):
    """The PDF's painting, its colours as MuPDF turns its CMYK into RGB."""
    import pymupdf
    d = pymupdf.open(os.path.join(W, 'sugarbowl_2025-26.pdf'))
    xref = next(i[0] for i in d[0].get_images() if i[2] == 2431)
    pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(d, xref)).save(out)


def image():
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return
    base = os.path.join(W, 'painting.png')
    painting(base)
    env = dict(os.environ)
    if 'PLAYWRIGHT_PATH' not in env:
        root = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
        env['PLAYWRIGHT_PATH'] = os.path.join(root, 'playwright')
    subprocess.run(['node', os.path.join(T, 'compose_layers.cjs'), '--base', base,
                    '--layers', f"{os.path.join(W, 'runs.svg')},{os.path.join(W, 'labels.svg')}", '--units', '1190,835',
                    '--view', ','.join(map(str, VIEW)), '--scale', str(SCALE_SVG), '--out', out], check=True, env=env)


# --- the SVG ------------------------------------------------------------------------------------------------------

def rules(root):
    """The style sheet's rules: (group id or None, class, properties), in order."""
    css = re.sub(r'/\*.*?\*/', '', ''.join(e.text or '' for e in root.iter(NS + 'style')), flags=re.S)
    out = []
    for sel, body in re.findall(r'([^{}]+)\{([^{}]*)\}', css):
        props = dict((k.strip(), v.strip()) for k, v in (p.split(':', 1) for p in body.split(';') if ':' in p))
        for q in sel.split(','):
            m = re.fullmatch(r'(?:#([\w-]+) )?\.([\w-]+)', ' '.join(q.split()))
            if not m:
                sys.exit(f'selector {q.strip()!r} not handled')
            out.append((m[1], m[2], props))
    return out


def style(el, ids, sheet):
    st = {k: el.get(k) for k in ('fill', 'stroke', 'stroke-width') if el.get(k)}
    cl = (el.get('class') or '').split()
    for scoped in (False, True):  # an id in the selector outranks a class alone; then the later rule
        for gid, c, props in sheet:
            if c in cl and bool(gid) == scoped and (not gid or gid in ids):
                st.update(props)
    st.update(dict((k.strip(), v.strip()) for k, v in
                   (kv.split(':', 1) for kv in (el.get('style') or '').split(';') if ':' in kv)))
    return st


def matrix(tr):
    m = np.eye(3)
    for f, body in re.findall(r'(\w+)\(([^)]*)\)', tr or ''):
        v = [float(x) for x in NUM.findall(body)]
        if f == 'matrix':
            k = np.array([[v[0], v[2], v[4]], [v[1], v[3], v[5]], [0, 0, 1]])
        elif f == 'translate':
            k = np.array([[1, 0, v[0]], [0, 1, v[1] if len(v) > 1 else 0], [0, 0, 1]])
        elif f == 'rotate' and len(v) == 1:
            c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            k = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        else:
            sys.exit(f'transform {f}({body}) not handled')
        m = m @ k
    return m


def outlines(el):
    t = el.tag.replace(NS, '')
    if t == 'path':
        return path_lines(el.get('d'))
    if t == 'line':
        return [[(float(el.get('x1')), float(el.get('y1'))), (float(el.get('x2')), float(el.get('y2')))]]
    if t in ('polygon', 'polyline'):
        v = [float(x) for x in NUM.findall(el.get('points'))]
        p = list(zip(v[::2], v[1::2]))
        return [p + p[:1] if t == 'polygon' else p]
    x, y, w, h = (float(el.get(k) or 0) for k in ('x', 'y', 'width', 'height'))
    return [[(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]]


def shapes():
    """{group id: [(tag, style, outlines in map px)]} in drawing order."""
    root = ET.parse(os.path.join(W, 'runs.svg')).getroot()
    sheet, out = rules(root), {}

    def walk(el, ids, gid, m):
        i = el.get('id')
        ids = ids + [i] if i else ids
        if i and re.fullmatch(r'run_\d+', i):
            gid = i[4:]
        m = m @ matrix(el.get('transform'))
        tag = el.tag.replace(NS, '')
        if gid and tag in ('path', 'line', 'polygon', 'polyline', 'rect'):
            pls = [[tuple(((m @ (x, y, 1))[:2] - VIEW[:2]) * SCALE_SVG) for x, y in pl] for pl in outlines(el)]
            if pls:
                out.setdefault(gid, []).append((tag, style(el, ids, sheet), pls))
        for c in el:
            walk(c, ids, gid, m)
    walk(root, [], None, np.eye(3))
    return out


# --- geometry -----------------------------------------------------------------------------------------------------

def length(pts):
    return sum(math.dist(u, v) for u, v in zip(pts, pts[1:]))


def area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2


def rdp(pts, tol):
    if len(pts) < 3:
        return pts
    (ax, ay), (bx, by) = pts[0], pts[-1]
    n = math.hypot(bx - ax, by - ay) or 1e-9
    d = [abs((by - ay) * (x - ax) - (bx - ax) * (y - ay)) / n for x, y in pts[1:-1]]
    i = max(range(len(d)), key=d.__getitem__)
    if d[i] <= tol:
        return [pts[0], pts[-1]]
    return rdp(pts[:i + 2], tol)[:-1] + rdp(pts[i + 1:], tol)


def centre_line(o, width):
    """The middle of a long thin outline: split where it turns back (its two farthest-apart points, along the
    outline), each point of one side paired with the nearest of the other; half a width off each end."""
    q = np.array(dense_pts(o, 1.0))
    n = len(q)
    # the ends: the two halves of the outline between them are as long as each other, and lie closest together
    best = None
    for i in range(0, n // 2, 2):
        a, b = q[i:i + n // 2 + 1], np.roll(q, -(i + n // 2), axis=0)[:n // 2 + 1][::-1]
        d = np.linalg.norm(a - b, axis=1).mean()
        if best is None or d < best[0]:
            best = (d, a, b)
    _, a, b = best
    near = b[np.argmin(np.linalg.norm(a[:, None] - b[None], axis=2), axis=1)]
    mid = (a + near) / 2
    k = int(width / 2)
    return [tuple(p) for p in mid[k:len(mid) - k]]


def band_line(o, width):
    """A park band's middle, end to end: its skeleton's longest branch (raster_lines.py), evened out; a rectangle's
    (The Falconry's, its corners rounded) long axis, half a width short of each end."""
    if len(o) == 5:
        q = np.array(o[:4])
        q = q if math.dist(q[0], q[1]) < math.dist(q[1], q[2]) else np.roll(q, 1, axis=0)
        a, b = (q[0] + q[1]) / 2, (q[2] + q[3]) / 2
        u = (b - a) / math.dist(a, b) * width / 2
        return [tuple(a + u), tuple(b - u)]
    from PIL import Image, ImageDraw
    from skimage.morphology import skeletonize
    x0, y0 = (int(min(p[i] for p in o)) - 3 for i in (0, 1))
    w, h = (int(max(p[i] for p in o)) - q + 3 for i, q in ((0, x0), (1, y0)))
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).polygon([(x - x0, y - y0) for x, y in o], fill=255)
    eds, nodes = RL.edges(RL.prune(RL.graph(skeletonize(np.ascontiguousarray(np.asarray(im) > 0))), int(width)))
    p = np.array(max(RL.through_pieces(eds, nodes), key=len), float)[:, ::-1] + (x0, y0)
    k = 15  # px to each side
    return [tuple(p[max(0, i - min(i, len(p) - 1 - i, k)):i + min(i, len(p) - 1 - i, k) + 1].mean(axis=0))
            for i in range(len(p))]


# --- lines, symbols, names ----------------------------------------------------------------------------------------

def paint_of(st):
    return (st.get('fill') or '#000').lower(), (st.get('stroke') or 'none').lower()


def lines(G):
    w, h = CLIP[2], CLIP[3]
    out = []
    for g, els in G.items():
        if g not in NAME_OF:
            sys.exit(f'group run_{g} is not in report.json')
        raw = []
        for tag, st, pls in els:
            fill, stroke = paint_of(st)
            if (fill == 'none' or tag == 'line') and stroke in INK:
                raw += [pl for pl in pls]
            elif stroke == 'none' and len(pls) == 1 and (fill in INK or fill == BAND):
                per = length(pls[0]) / 2
                wide = area(pls[0]) / per
                if fill == BAND or (per > 18 * SCALE_SVG and wide < 1.5 * SCALE_SVG and not shape(tag, st, pls)
                                    and max(np.ptp(np.array(pls[0]), axis=0)) > 12 * SCALE_SVG):
                    raw.append((band_line if fill == BAND else centre_line)(pls[0], wide))
        seen = []
        for pl in raw:
            pl = rdp(dense_pts(pl, 1.0), 0.6)
            if length(pl) < 3 * SCALE_SVG or any(math.dist(pl[0], q[0]) + math.dist(pl[-1], q[-1]) < 2 for q in seen):
                continue  # a speck, or the same line drawn twice
            seen.append(pl)
            out.append({'id': len(out), 'cls': CLS[RATED[g]], 'lengthPx': round(length(pl)), 'name': NAME_OF[g],
                        'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in pl]})
    json.dump({'_source': "Sugar Bowl interactive map's run lines (sugarbowl.com), "
                          'tools/trailmap/resorts/sugar-bowl/prepare.py; percent of the map image',
               'polylines': out}, open(os.path.join(W, 'pieces.json'), 'w'))
    print(f"  wrote pieces.json: {len(out)} pieces of {len({p['name'] for p in out})} runs")


def box(pls):
    a = np.array([q for pl in pls for q in pl])
    return a.min(axis=0), a.max(axis=0)


def centre(pls):
    lo, hi = box(pls)
    return tuple((lo + hi) / 2)


def shape(tag, st, pls):
    """A symbol's fill: 'circle', 'square' or 'diamond', else None (a letter)."""
    fill = paint_of(st)[0]
    if fill not in INK or len(pls) != 1:
        return None
    pl = pls[0]
    a, per = area(pl), length(pl)
    if not 11 * SCALE_SVG ** 2 <= a <= 60 * SCALE_SVG ** 2:  # (a letter I is under 7 square units)
        return None
    if INK[fill] == 'green':
        return 'circle' if 4 * math.pi * a / per ** 2 > 0.95 else None
    c = [p for p, q in zip(pl, pl[1:]) if math.dist(p, q) > 1]
    if len(c) == 4:
        s = [math.dist(c[k], c[(k + 1) % 4]) for k in range(4)]
        if min(s) > 0.85 * max(s):
            return 'square' if INK[fill] == 'blue' else 'diamond'
    return None


def two_lines(pts):
    """A name printed on two or more lines: its letters, in reading order, jump back against the way the text runs."""
    if len(pts) < 4:
        return False
    d = np.diff(np.array(pts), axis=0)
    axis = np.median(d, axis=0)
    axis = axis / (np.linalg.norm(axis) or 1)
    steps = d @ axis
    return bool((steps < -2 * np.median(np.abs(steps))).any())


def smooth(pts, sizes):
    """A one-line name's letters on the gentle curve they are set along (a cubic across the way it runs, a parabola for
    a short name; an apostrophe counts little): the middle of a tall letter lies off it, and a short one's too."""
    if len(pts) < 5:
        return pts
    a = np.array(pts)
    u = a[-1] - a[0]
    u = u / np.linalg.norm(u)
    v = np.array([-u[1], u[0]])
    t, off = (a - a[0]) @ u, (a - a[0]) @ v
    fit = np.polyval(np.polyfit(t / t.max(), off, 3 if len(pts) > 9 else 2, w=sizes), t / t.max())
    return [tuple(a[0] + k * u + o * v) for k, o in zip(t, fit)]


def labels(G):
    labs, syms = [], []
    for n, (g, els) in enumerate(G.items()):
        name = NAME_OF[g]
        park = any(paint_of(st)[0] == BAND for _t, st, _p in els)
        mine, letters = [], []
        for tag, st, pls in els:
            fill, stroke = paint_of(st)
            s = shape(tag, st, pls)
            if s:
                if not any(math.dist(centre(pls), c) < 2 for _s, c in mine):
                    mine.append((s, centre(pls)))
            elif tag == 'path' and stroke == 'none' and fill in (WHITE if park else INK):
                lo, hi = box(pls)
                if max(hi - lo) < 10 * SCALE_SVG:
                    letters.append((centre(pls), max(hi - lo)))
        if g in NOTED:  # its name comes first or last; the rest is a note, or an arrow
            n_letters = len(name.replace(' ', ''))
            letters = letters[:n_letters] if NOTED[g] == 'first' else letters[-n_letters:]
        for s, c in mine:
            twin = [d for t, d in mine if t == 'diamond' and s == 'diamond' and 0 < math.dist(c, d) < 14 * SCALE_SVG]
            if twin and twin[0] < c:
                continue
            at = ((c[0] + twin[0][0]) / 2, (c[1] + twin[0][1]) / 2) if twin else c
            syms.append({'t': 'double-diamond' if twin else s, 'c': [round(v, 2) for v in at], 'group': name})
        runs = []
        for c, size in letters:
            if runs and math.dist(runs[-1][-1][0], c) < 4.5 * max(size, runs[-1][-1][1], 3 * SCALE_SVG):
                runs[-1].append((c, size))
            else:
                runs.append([(c, size)])
        for k, r in enumerate(r for r in runs if len(r) > 1):
            pts = [c for c, _s in r]
            double = park or two_lines(pts)
            pts = pts if double else smooth(pts, [s for _c, s in r])
            labs.append({'seq': 100 * n + k, 'text': name, 'color': CLS[RATED[g]],
                         'size': round(max(s for _c, s in r), 1),
                         **({'two_line': True} if double else {}),
                         'pts': [[round(x, 2), round(y, 2)] for x, y in pts],
                         'c': [round(sum(p[i] for p in pts) / len(pts), 2) for i in (0, 1)]})
    json.dump({'labels': labs, 'symbols': syms}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f"  wrote printed.json: {len(labs)} labels, {len(syms)} symbols; no symbol: "
          + ', '.join(sorted({NAME_OF[g] for g in G} - {s['group'] for s in syms})) + '; on two lines: '
          + ', '.join(la['text'] for la in labs if la.get('two_line')))


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    image()
    G = shapes()
    lines(G)
    labels(G)
