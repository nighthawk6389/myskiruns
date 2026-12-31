"""Angel Fire: the map image, line pieces and printed names, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/angel-fire/prepare.py      # regen.sh runs it

- Image: the 2026-27 map as skimap.org publishes it, a 2560 x 1695 px JPEG: the grid everything else is on.
- Lines: the November 2024 PDF's (the same artwork) 1.5 and 2 pt strokes in the runs' green, blue and near-black, laid
  on the image by resort.REG (tools/trailmap/register_pages.py). This season's map draws them where that one did but for
  a few: resort.GONE's are left out, resort.NEW's (the runs it redrew or added, and the two that PDF draws as filled
  outlines) follow the image's own line: the way of least cost along the middle of its colour between points read on
  crops, straight where a lift or a label covers it.
- Names: the PDF's live text, set letter by letter in white along each name's coloured bar (a 6.6 pt stroke with round
  ends): the letters on a bar, in order along it, are a name in the bar's colour, the run's rating. Names this season's
  map changed: resort.RENAME_AT, GONE_NAMES and EXTRA.

Writes, in $ANGEL_FIRE_WORK (default work/angel-fire): map.png, pieces.json, printed.json ({labels, symbols}, map px).
"""
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image
from skimage.graph import MCP_Geometric

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path.insert(0, HERE)
sys.path.insert(1, T)
from resort import GONE, GONE_NAMES, NEW, REG, SIZE  # noqa: E402
from route_trace import simplify  # noqa: E402

W = os.path.abspath(os.environ.get('ANGEL_FIRE_WORK', os.path.join(REPO, 'work/angel-fire')))
PDF = os.path.join(W, 'map_2024.pdf')
JPG = os.path.join(W, 'map_2026-27.jpg')

COLOURS = {'green': (0, 0.67, 0.31), 'blue': (0, 0.68, 0.94), 'black': (0.14, 0.12, 0.13)}
INK = {'green': (0, 171, 79), 'blue': (0, 174, 239), 'black': (35, 31, 32)}  # the same on the image
LEGEND = (0, 0, 1314, 150)  # PDF points: the sky, with the legend in it


def rgb(c):
    return ','.join(str(v) for v in c)


def reg(x, y):
    """PDF points -> map px."""
    a, b, c, d, e, f = REG
    return a * x + b * y + c, d * x + e * y + f


def lines():
    """The PDF's strokes on the image, in map px: [(colour, points)]."""
    f = os.path.join(W, 'pdf_pieces.json')
    args = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', '0,0,1314,864', '--scale', '4',
            '--min-width', '1.4', '--max-width', '2.1', '--min-length', '1',
            '--exclude', ','.join(map(str, LEGEND)), '--out', f]
    for cls, c in COLOURS.items():
        args += ['--color', f'{cls}={rgb(c)}']
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(args)} failed:\n{p.stdout}{p.stderr}')
    out = [(q['cls'], [reg(x * 13.14, y * 8.64) for x, y in q['points']]) for q in json.load(open(f))['polylines']]
    os.remove(f)
    for cls, a, b in GONE:
        i = min((i for i, (c, _p) in enumerate(out) if c == cls),
                key=lambda i: math.dist(out[i][1][0], a) + math.dist(out[i][1][-1], b))
        assert math.dist(out[i][1][0], a) + math.dist(out[i][1][-1], b) < 6, (cls, a, b, 'no line with these ends')
        del out[i]
    return out


class Way:
    """Lines along the image's own: least cost along the middle of a colour, the letters on its bars filled in."""

    def __init__(self, image):
        a = np.asarray(Image.open(image).convert('RGB')).astype(int)
        self.mid, self.cost = {}, {}
        disc = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
        for cls, c in INK.items():
            m = (np.abs(a - np.array(c)).sum(2) < 130).astype(np.uint8)
            bars = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_CLOSE, disc), cv2.MORPH_OPEN, disc)
            d = cv2.distanceTransform(m | bars, cv2.DIST_L2, 5)
            self.mid[cls] = d
            self.cost[cls] = np.where(d > 0, 1 + 12 / np.maximum(d, 0.5) ** 2, 80.0)

    def snap(self, cls, q, r=6):
        """The middle of the line at q: the point deepest in its colour within r px (the nearest of equals)."""
        x, y = round(q[0]), round(q[1])
        w = self.mid[cls][y - r:y + r + 1, x - r:x + r + 1]
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        i = np.unravel_index(np.argmax(w - 0.05 * np.hypot(xx, yy)), w.shape)
        return x - r + int(i[1]), y - r + int(i[0])

    def route(self, cls, way):
        """way: points in map px; one of three numbers is reached straight (the line hidden, or another's bar beside
        it, on the way there) and taken as read."""
        q = way[0]
        path = [q[:2] if len(q) == 3 else self.snap(cls, q)]
        for q in way[1:]:
            if len(q) == 3:
                path.append(q[:2])
                continue
            a, b = tuple(round(v) for v in path[-1]), self.snap(cls, q)
            x0, y0 = min(a[0], b[0]) - 60, min(a[1], b[1]) - 60
            c = self.cost[cls][y0:max(a[1], b[1]) + 60, x0:max(a[0], b[0]) + 60]
            m = MCP_Geometric(c)
            m.find_costs([(a[1] - y0, a[0] - x0)], [(b[1] - y0, b[0] - x0)])
            seg = [(x + x0, y + y0) for y, x in m.traceback((b[1] - y0, b[0] - x0))]
            # smoothed: a pixel path steps from side to side
            seg = [seg[0]] + [tuple(sum(p[k] for p in w) / len(w) for k in (0, 1)) for w in (
                seg[max(0, i - 4):i + 5] for i in range(1, len(seg) - 1))] + [seg[-1]]
            path += seg[1:]
        return simplify(path, 0.6)


def on_bar(q, path):
    """(distance to a bar's middle line, how far along it) of point q."""
    best, run = (1e9, 0), 0
    for u, v in zip(path, path[1:]):
        n = math.dist(u, v)
        t = max(0, min(1, ((q[0] - u[0]) * (v[0] - u[0]) + (q[1] - u[1]) * (v[1] - u[1])) / (n * n))) if n else 0
        d = math.dist(q, (u[0] + t * (v[0] - u[0]), u[1] + t * (v[1] - u[1])))
        best = min(best, (d, run + t * n))
        run += n
    return best


def names():
    """The PDF's names, letter by letter on their bars, in map px."""
    page = pymupdf.open(PDF)[0]
    bars = []
    for d in page.get_drawings():
        if d['type'] != 's' or not 6 < d['width'] < 8:
            continue
        cls = next((k for k, c in COLOURS.items() if max(abs(a - b) for a, b in zip(c, d['color'])) < 0.15), None)
        if not cls:
            continue  # a lift's
        path = []
        for it in d['items']:
            if it[0] == 'l':
                path += [tuple(it[1]), tuple(it[2])]
            else:
                a, b, c, e = it[1:]
                path += [tuple(a * (1 - t) ** 3 + b * (3 * t * (1 - t) ** 2) + c * (3 * t * t * (1 - t)) + e * t ** 3)
                         for t in (k / 16 for k in range(17))]
        bars.append({'cls': cls, 'path': path, 'seq': d['seqno'], 'ch': []})
    f = os.path.join(W, 'text_labels.json')
    p = subprocess.run(['python3', '-I', f'{T}/pdf_labels.py', PDF, '--out', f], capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stdout + p.stderr)
    for lab in json.load(open(f)):
        if min(lab['color']) < 0.95 or lab['c'][1] < LEGEND[3] or lab['size'] < 5:
            continue
        for ch, q in zip(lab['text'].replace(' ', ''), lab['pts']):
            hits = [(on_bar(q, b['path']), i) for i, b in enumerate(bars) if b['seq'] < lab['seq']]
            (d, s), i = min(hits, default=((9, 0), 0))
            if d < 2.6:
                bars[i]['ch'].append((s, ch, q))
    os.remove(f)
    out = []
    for b in bars:
        ch = b['ch']
        if len(ch) > 1 and ch[0][0] > ch[-1][0]:  # a bar drawn from its name's last letter to its first
            ch = [(-s, c, q) for s, c, q in ch]
        ch.sort(key=lambda t: t[0])
        text = ''.join(c for _s, c, _q in ch).replace('’', "'").replace('‘', "'")
        pts = [[round(v, 2) for v in reg(*q)] for _s, _c, q in ch]
        if not text:
            continue
        c = [round(sum(p[k] for p in pts) / len(pts), 1) for k in (0, 1)]
        if any(t == text and math.dist(q, c) < 30 for t, q in GONE_NAMES):
            continue
        out.append({'text': text, 'font': 'bar', 'color': b['cls'], 'pts': pts, 'c': c, 'seq': b['seq']})
    return out


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        im = Image.open(JPG).convert('RGB')
        assert im.size == SIZE, im.size
        im.save(out)
    P = lines()
    n = len(P)
    way = Way(out)
    P += [(cls, way.route(cls, w)) for cls, w in NEW]
    json.dump({'polylines': [{
        'id': i, 'cls': cls, 'lengthPx': round(sum(math.dist(u, v) for u, v in zip(p, p[1:]))),
        'points': [[round(100 * x / SIZE[0], 3), round(100 * y / SIZE[1], 3)] for x, y in p],
    } for i, (cls, p) in enumerate(P)]}, open(os.path.join(W, 'pieces.json'), 'w'))
    labs = names()
    json.dump({'labels': labs, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f"  {n} of the PDF's lines, {len(NEW)} along this season's; {len(labs)} names on their bars")
