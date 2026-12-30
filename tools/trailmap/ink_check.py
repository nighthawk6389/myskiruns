"""Whether each line piece lies on ink of its own colour on the map image, and which ink no piece covers: for lines
taken from another export of the map (an older edition's strokes, an interactive map's SVG, a web copy) and laid on the
image the app shows. Finds what slipped, moved or is no longer drawn (Deer Valley 2026-27: one stub off its place on
the web export).

    python3 tools/trailmap/ink_check.py deer-valley [--under 0.6] [--reach 3] [--out work/ink.jpg]
    python3 tools/trailmap/ink_check.py deer-valley --extra [--classes green,blue] [--min 25] [--out work/extra.jpg]

Per piece of the resort's last build (work/<id>/pieces_cut.json, names.json), every 3 px along it: is a pixel of the
piece's class colour within --reach px? Prints the pieces with less than --under of their points on ink, longest
bare stretch first; --out draws each on a crop, the bare stretch marked. A line printed under a lift, a name or an
icon is bare there and right: read the crops (the stretches along names are left out). The class colours are the
medians of the image under the pieces.
--extra: the other way round: ink of the class colours farther than 7 px from every piece, stretch and symbol, as
clusters --min px long or more (lines the image draws that the vectors lack: Deer Valley 2026-27, the lower ends of
Homeward Bound and Gemini). Black is off by default: the painting's tree shadows match it.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdf_resort as pr  # noqa: E402

Image.MAX_IMAGE_PIXELS = None


def dense(p, step):
    out = []
    for u, v in zip(p, p[1:]):
        k = max(1, int(math.dist(u, v) / step))
        out += [(u[0] + (v[0] - u[0]) * i / k, u[1] + (v[1] - u[1]) * i / k) for i in range(k)]
    return out + [p[-1]]


def extra(a, R, im, near):
    """Clusters of line ink on no piece, stretch or symbol."""
    W, H = im.size
    cover = Image.new('1', im.size)
    d = ImageDraw.Draw(cover)
    for p in R.load('pieces_cut.json')['polylines']:
        d.line([(x * W / 100, y * H / 100) for x, y in p['points']], fill=1, width=15, joint='curve')
    for s in R.load('named_syms.json'):
        d.ellipse([s['c'][0] - 16, s['c'][1] - 16, s['c'][0] + 16, s['c'][1] + 16], fill=1)
    left = np.zeros((H, W), bool)
    for cls in a.classes.split(','):
        left |= near[cls]
    lab, n = ndimage.label(left & ~np.asarray(cover), structure=np.ones((3, 3)))
    rows = []
    for i, (sy, sx) in enumerate(ndimage.find_objects(lab), 1):
        w, h = sx.stop - sx.start, sy.stop - sy.start
        area = int((lab[sy, sx] == i).sum())
        if math.hypot(w, h) >= a.min and area >= 2 * math.hypot(w, h):
            rows.append((math.hypot(w, h), area, (sx.start, sy.start, sx.stop, sy.stop)))
    rows.sort(reverse=True)
    crops = []
    for k, (size, area, (x0, y0, x1, y1)) in enumerate(rows):
        print(f'  {k:3} {area} px of line ink at {x0},{y0} to {x1},{y1} on no piece')
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, max(70, (x1 - x0) / 2 + 30, ((y1 - y0) / 2 + 30) * 4 / 3)
        c = im.crop((int(cx - r), int(cy - r * 3 / 4), int(cx + r), int(cy + r * 3 / 4))).resize((400, 300), 3)
        d, z = ImageDraw.Draw(c), 200 / r
        d.rectangle([200 + (x0 - cx) * z - 3, 150 + (y0 - cy) * z - 3, 200 + (x1 - cx) * z + 3, 150 + (y1 - cy) * z + 3],
                    outline=(255, 0, 255))
        d.text((4, 4), f'{k}: {x0},{y0}', fill=(255, 0, 0))
        crops.append(c)
    print(f'{len(rows)} clusters')
    sheet(a.out, crops)


def sheet(out, crops):
    if out and crops:
        o = Image.new('RGB', (404 * 5, 304 * math.ceil(len(crops) / 5)), 'white')
        for i, c in enumerate(crops):
            o.paste(c, (404 * (i % 5), 304 * (i // 5)))
        o.save(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('resort')
    ap.add_argument('--under', type=float, default=0.6)
    ap.add_argument('--reach', type=int, default=3)
    ap.add_argument('--tol', type=int, default=60, help='how far a channel may be from the class colour')
    ap.add_argument('--out')
    ap.add_argument('--extra', action='store_true')
    ap.add_argument('--classes', default='green,blue')
    ap.add_argument('--min', type=int, default=25)
    a = ap.parse_args()
    R = pr.Resort(a.resort)
    im = Image.open(R.work('map.png')).convert('RGB')
    px = np.asarray(im).astype(int)
    H, W = px.shape[:2]
    names = R.load('names.json')
    # the stretches along printed names (marked ~) have no line under them
    pieces = [p for p in R.load('pieces_cut.json')['polylines'] if not names.get(str(p['id']), '').endswith('~')]
    pts = {p['id']: dense([(x * W / 100, y * H / 100) for x, y in p['points']], 3) for p in pieces}
    ink, near = {}, {}
    for cls in {p['cls'] for p in pieces}:
        under = np.array([px[min(H - 1, max(0, round(y))), min(W - 1, max(0, round(x)))]
                          for p in pieces if p['cls'] == cls for x, y in pts[p['id']]])
        c = np.median(under, axis=0)
        near[cls] = np.abs(px - c).max(axis=2) <= a.tol
        ink[cls] = ndimage.binary_dilation(near[cls], iterations=a.reach)
        print(f'{cls}: colour {tuple(map(int, c))}')
    if a.extra:
        return extra(a, R, im, near)
    rows = []
    for p in pieces:
        on = [bool(ink[p['cls']][min(H - 1, max(0, round(y))), min(W - 1, max(0, round(x)))]) for x, y in pts[p['id']]]
        share = sum(on) / len(on)
        run = best = 0
        for v in on:
            run = 0 if v else run + 1
            best = max(best, run)
        if share < a.under:
            rows.append((best * 3, share, p, on))
    rows.sort(key=lambda r: -r[0])
    crops = []
    for bare, share, p, on in rows:
        q = pts[p['id']]
        print(f"  {p['id']:4} {names.get(str(p['id']), '?'):26} {p['cls']:6} {share:4.0%} on ink, {bare} px bare, "
              f"{tuple(map(round, q[0]))} -> {tuple(map(round, q[-1]))}")
        b = [q[i] for i, v in enumerate(on) if not v]
        cx, cy = b[len(b) // 2]
        x0, y0 = int(min(max(0, cx - 100), W - 200)), int(min(max(0, cy - 75), H - 150))
        c = im.crop((x0, y0, x0 + 200, y0 + 150)).resize((400, 300), 3)
        d = ImageDraw.Draw(c)
        for (x, y), v in zip(q, on):
            X, Y = (x - x0) * 2, (y - y0) * 2
            d.ellipse([X - 1.5, Y - 1.5, X + 1.5, Y + 1.5], fill=(0, 220, 0) if v else (255, 0, 255))
        d.text((4, 4), f"{p['id']} {names.get(str(p['id']), '?')}", fill=(255, 0, 0))
        crops.append(c)
    print(f'{len(rows)} of {len(pieces)} pieces under {a.under:.0%}')
    sheet(a.out, crops)


if __name__ == '__main__':
    main()
