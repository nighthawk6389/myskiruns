"""Gunstock: the map image, its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/gunstock/prepare.py      # regen.sh runs it

The image is the 2024 print of the map, cut to the mountain, with the one slope painted since (Toboggan Chute's) laid on it from the web
map's bare 2027 painting, half as fine: the two are one painting (resort.WEB_TO_PRINT). The same painting fills the corner the footer covers.

The print is one flat picture. A line it draws is routed between the points read on it (names.py) over a cost that rises with a pixel's
distance from the line's ink (INK), and never more than CORRIDOR px from the straight way between two points; what stands in a gap of the line
(its name, its symbol) is joined straight. As Holiday Valley's. A run it doesn't draw is the web map's line (web_map.py), or points
read on the painting.

Writes in $GUNSTOCK_WORK (default work/gunstock): map.png, pieces.json (one line per line of names.py, with its run's name),
printed.json ({labels, symbols}, in names.py's px).
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import names  # noqa: E402
import resort  # noqa: E402
import web_map  # noqa: E402
from route_trace import OFF, Router  # noqa: E402

W = os.path.abspath(os.environ.get('GUNSTOCK_WORK', os.path.join(REPO, 'work/gunstock')))
X0, Y0, X1, Y1 = resort.CLIP
INK = {'green': (62, 164, 74), 'blue': (33, 135, 196), 'black': (12, 12, 12), 'orange': (243, 126, 32)}
CLS = {'green': 'green', 'blue': 'blue', 'black': 'black', 'expert': 'black'}  # a run's rating -> its line's colour
SOFT = 45  # colour distance from the ink that doubles a pixel's cost
SNAP = 4  # px: how far a point read on a crop is moved onto its line
CORRIDOR = 7  # px, round the straight way between two points


def distance(R, ink):
    """Each pixel's distance from the ink: 0 to about 200, lowest along the middle of a line."""
    return cv2.GaussianBlur(np.abs(R.A.astype(np.int16) - ink).max(axis=2).astype(np.float32), (5, 5), 1.2)


def snap(d, q, r):
    """The point moved to the pixel nearest the ink within r px, a far one having to be the clearer line."""
    x, y = q
    x0, y0 = max(0, x - r), max(0, y - r)
    win = d[y0:y + r + 1, x0:x + r + 1]
    ys, xs = np.mgrid[y0:y0 + win.shape[0], x0:x0 + win.shape[1]]
    i = np.unravel_index(int(np.argmin(win + 9 * np.hypot(xs - x, ys - y))), win.shape)
    return int(xs[i]), int(ys[i])


def spread(pts, pitch):
    """Points along the polyline through pts, about pitch px apart."""
    out = [tuple(pts[0])]
    for a, b in zip(pts, pts[1:]):
        n = max(1, round(math.dist(a, b) / pitch))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(1, n + 1)]
    return out


def smoothed(pts):
    """The routed line without its pixel steps, its ends where they are."""
    p = np.array(spread(pts, 1.5), float)
    if len(p) > 9:
        w = np.exp(-0.5 * (np.arange(-4, 5) / 2) ** 2)
        for ax in (0, 1):
            q = np.r_[2 * p[0, ax] - p[4:0:-1, ax], p[:, ax], 2 * p[-1, ax] - p[-2:-6:-1, ax]]
            p[:, ax] = np.convolve(q, w / w.sum(), mode='valid')
    return cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), 0.6, False).reshape(-1, 2).tolist()


def traced(R, d, cls, line):
    """names.py's line as points: routed between single points, straight along a list of them and across a None."""
    out, run = [], []

    def flush():
        if len(run) > 1:
            near = np.zeros(d.shape, np.uint8)
            cv2.polylines(near, [np.array(run, np.int32)], False, 1, 2 * CORRIDOR + 1)
            R.costs[(cls, False)] = np.where(near > 0, np.minimum(1 + (d / SOFT) ** 2, OFF), 10 * OFF)
            out.extend(R.route(cls, run))
        else:
            out.extend(list(q) for q in run)
        run.clear()
    for p in line:
        if p is None or isinstance(p, list):
            flush()
            out.extend(list(q) for q in p or ())
        else:
            run.append(snap(d, p, SNAP))
    flush()
    return out


def on_image(p):
    return p and ([on_image(q) for q in p] if isinstance(p, list) else (p[0] - X0, p[1] - Y0))


def on_print(pts):
    """The web map's points on the print."""
    k, dx, dy = resort.WEB_TO_PRINT
    return [(k * x + dx, k * y + dy) for x, y in pts]


# what is taken from the web map's painting, px of the print: the slope cut for Toboggan Chute since the print, up to Stonebar's printed name,
# its colours matched on the trees round it; and the corner under the footer's red hill
NEW_SLOPE = [(1321, 560), (1332, 552), (1360, 536), (1395, 526), (1427, 522), (1424, 535), (1415, 542), (1405, 550), (1394, 558), (1378, 568),
             (1345, 590), (1321, 597)]
FOOTER = [(320, 925), (350, 944), (420, 990), (480, 1026), (500, 1040), (500, 1060), (320, 1060)]


def image():
    out = os.path.join(W, 'map.png')
    if os.path.exists(out) and not os.environ.get('IMAGES'):
        return out
    im = Image.open(os.path.join(W, 'skimap-32450.png')).convert('RGB')
    web = Image.open(os.path.join(W, 'alpine_map-blank-2027.jpg')).convert('RGB')
    assert (im.size, web.size) == (resort.PRINT, resort.WEB), (im.size, web.size)
    k, dx, dy = resort.WEB_TO_PRINT
    web = web.transform(im.size, Image.Transform.AFFINE, (1 / k, 0, -dx / k, 0, 1 / k, -dy / k), Image.Resampling.BICUBIC)
    for poly, soft, grow in ((NEW_SLOPE, 2, 25), (FOOTER, 1, 0)):
        mask = Image.new('L', im.size)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        new = np.asarray(web).astype(float)
        if grow:  # the means of the two round the slope
            near = np.asarray(mask.filter(ImageFilter.MaxFilter(2 * grow + 1))) > np.asarray(mask.filter(ImageFilter.MaxFilter(7)))
            old = np.asarray(im).astype(float)
            near &= np.abs(new - old).max(axis=2) < 60  # the painting, not what is printed over it
            new += old[near].mean(0) - new[near].mean(0)
        im.paste(Image.fromarray(np.clip(new, 0, 255).round().astype(np.uint8)), (0, 0), mask.filter(ImageFilter.GaussianBlur(soft)))
    im.crop(resort.CLIP).save(out)
    return out


if __name__ == '__main__':
    png = image()
    R = Router(png, 'vail')
    on_web = {r['name']: on_print(web_map.points(r)) for r in web_map.kept()}
    R.snap = lambda cls, q, r=0: q  # the points are moved onto their lines here
    dist = {c: distance(R, ink) for c, ink in INK.items()}
    h, w = R.A.shape[:2]
    lines, labels, seq = [], [], 0
    for rows in names.READING.values():
        for nm, rating, runs, *colour in rows:
            cls = CLS[rating]
            ink = colour[0] if colour else cls
            at = []
            for ln in runs:
                if isinstance(ln, dict):
                    ln = [ln.get('line') or on_web[ln['web']]]
                at += [p for p in ln if isinstance(p, list) and len(p) > 1][:1] or [[p for p in ln if isinstance(p, tuple)]]
            for j, lab in enumerate(at):
                pts = [[round(x, 1), round(y, 1)] for x, y in spread(lab, 6)]
                labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': pts,
                               'c': [round(sum(p[i] for p in pts) / len(pts), 1) for i in (0, 1)]})
            seq += 1
            for ln in runs:
                if isinstance(ln, dict):
                    pts = smoothed(on_image(list(ln.get('line') or on_web[ln['web']])))
                else:
                    pts = smoothed(traced(R, dist[ink], ink, on_image(ln)))
                lines.append({'id': len(lines), 'cls': cls, 'name': nm, 'lengthPx': round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))),
                              'points': [[round(100 * x / w, 3), round(100 * y / h, 3)] for x, y in pts]})
    json.dump({'_source': "Gunstock: its print's drawn lines, and its web map's for the runs it doesn't draw (prepare.py)", 'polylines': lines},
              open(os.path.join(W, 'pieces.json'), 'w'))
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {seq} names, {len(lines)} lines, {len(labels)} labels')
