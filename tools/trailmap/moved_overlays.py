"""How far a rebuild moved a resort's overlays: the working tree's trailPaths.json against the committed one (or
--rev's), per trail, and a sheet of crops of those that moved (the old overlay magenta, the new one cyan, on the
map). For a source that only came re-encoded, a new season's map, or a changed shared tool: each moved overlay is
looked at, not just counted.

    python3 tools/trailmap/moved_overlays.py --resort steamboat [--panel <panel>] [--map <image>] [--rev HEAD] \\
        [--affine a,b,c,d,e,f [--box x0,y0,x1,y1]] [--over 3] [--out work/moved/steamboat]

The distance is the farthest any point of one overlay lies from the other (Hausdorff, map px). --affine takes the
old map's px to the new one's (editions_diff.py prints it), where the new image is cropped or scaled otherwise; with
--box only in that box of the old map (one panel of it moved, as convert_points.py). A trail that gained or lost its
overlay, or went from a line to a marker, is listed first. Writes sheet_NN.jpg (trails moved over --over px), prints
them all.
"""
import argparse
import io
import json
import math
import os
import subprocess

import numpy as np
from PIL import Image, ImageDraw
from scipy.spatial import cKDTree

Image.MAX_IMAGE_PIXELS = None


def show(rev, path):
    return subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, check=True).stdout


def px(q, size):
    return q[0] * size[0] / 100, q[1] * size[1] / 100


def dense(segs):
    out = []
    for s in segs:
        out += s[:1]
        for p, q in zip(s, s[1:]):
            n = max(1, int(math.dist(p, q) / 2))
            out += [(p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n) for k in range(1, n + 1)]
    return np.array(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--resort', required=True)
    ap.add_argument('--panel')
    ap.add_argument('--map', help='the image to draw on (default public/maps/<resort>[-<panel>].jpg)')
    ap.add_argument('--rev', default='HEAD')
    ap.add_argument('--affine', help="a,b,c,d,e,f: the old map's px to the new one's")
    ap.add_argument('--box', help='x0,y0,x1,y1 of the old map: --affine only there')
    ap.add_argument('--over', type=float, default=3.0, help='px: draw the trails that moved farther')
    ap.add_argument('--out')
    a = ap.parse_args()
    base = f'src/data/resorts/{a.resort}' + (f'/panels/{a.panel}' if a.panel else '')
    tag = a.resort + (f'-{a.panel}' if a.panel else '')
    image = a.map or f'public/maps/{tag}.jpg'
    out = a.out or f'work/moved/{tag}'
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith('sheet_') and f.endswith('.jpg'):
            os.remove(os.path.join(out, f))
    im = Image.open(image).convert('RGB')
    osize = Image.open(io.BytesIO(show(a.rev, f'public/maps/{tag}.jpg'))).size
    A = [float(v) for v in a.affine.split(',')] if a.affine else [im.size[0] / osize[0], 0, 0, 0, im.size[1] / osize[1], 0]
    box = [float(v) for v in a.box.split(',')] if a.box else None
    old = json.loads(show(a.rev, f'{base}/trailPaths.json'))['trails']
    new = json.load(open(f'{base}/trailPaths.json'))['trails']

    def geo(v, conv):
        return [[conv(q) for q in s] for s in v['segments']], conv(v['label']) if v.get('label') else None

    def conv_old(q):
        x, y = px(q, osize)
        if box and not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
            return x * im.size[0] / osize[0], y * im.size[1] / osize[1]
        return A[0] * x + A[1] * y + A[2], A[3] * x + A[4] * y + A[5]
    rows = []
    for k in sorted(set(old) | set(new)):
        o = geo(old[k], conv_old) if k in old else ([], None)
        n = geo(new[k], lambda q: px(q, im.size)) if k in new else ([], None)
        if (k in old) != (k in new) or bool(o[0]) != bool(n[0]):
            kind = lambda g, has: 'none' if not has else 'line' if g[0] else 'marker'  # noqa: E731
            rows.append((math.inf, k, f'{kind(o, k in old)} -> {kind(n, k in new)}', o, n))
        elif o[0]:
            P, Q = dense(o[0]), dense(n[0])
            d = max(cKDTree(P).query(Q)[0].max(), cKDTree(Q).query(P)[0].max())
            rows.append((float(d), k, f'line, {len(o[0])} -> {len(n[0])} segments', o, n))
        elif o[1] and n[1]:
            rows.append((math.dist(o[1], n[1]), k, 'marker', o, n))
    rows.sort(key=lambda r: (-r[0], r[1]))
    moved = [r for r in rows if r[0] > 0.05]
    print(f'{tag}: {len(rows)} trails, {len(moved)} moved at all, {sum(r[0] > a.over for r in rows)} over {a.over:g} px')
    for d, k, t, _o, _n in moved[:80]:
        print(f'  {d:7.1f} px  {k}  ({t})')
    cells = []
    for d, k, t, o, n in [r for r in rows if r[0] > a.over]:
        pts = [q for g in (o, n) for s in g[0] for q in s] + [g[1] for g in (o, n) if g[1]]
        if d < math.inf and o[0]:  # the part that moved, with some room
            P, Q = dense(o[0]), dense(n[0])
            far = [q for q, e in zip(P, cKDTree(Q).query(P)[0]) if e > 1.5] + [q for q, e in zip(Q, cKDTree(P).query(Q)[0]) if e > 1.5]
            pts = far or pts
        x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
        x1, y1 = max(p[0] for p in pts), max(p[1] for p in pts)
        h = max(60, (x1 - x0) / 2 + 30, (y1 - y0) / 2 + 30)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        z = 440 / (2 * h)
        crop = im.crop((int(cx - h), int(cy - h), int(cx + h), int(cy + h))).resize((440, 440), 3)
        cell = Image.new('RGB', (890, 462), (70, 70, 70))
        for i, g in enumerate((o, n)):
            c = crop.copy()
            dr = ImageDraw.Draw(c)
            col = ((255, 0, 255), (0, 215, 235))[i]
            at = lambda q: ((q[0] - int(cx - h)) * z, (q[1] - int(cy - h)) * z)  # noqa: E731
            for s in g[0]:
                dr.line([at(q) for q in s], fill=col, width=2)
            if g[1]:
                x, y = at(g[1])
                dr.ellipse((x - 7, y - 7, x + 7, y + 7), outline=col, width=3)
            cell.paste(c, (i * 450, 22))
        ImageDraw.Draw(cell).text((4, 4), f'{k}: {d:.1f} px, {t}   (old | new)', fill='white')
        cells.append(cell)
    for i in range(0, len(cells), 6):
        part = cells[i:i + 6]
        sheet = Image.new('RGB', (1790, 470 * math.ceil(len(part) / 2)), 'black')
        for j, c in enumerate(part):
            sheet.paste(c, ((j % 2) * 900, (j // 2) * 470))
        sheet.save(os.path.join(out, f'sheet_{i // 6:02d}.jpg'), quality=88)
    print(f'{math.ceil(len(cells) / 6)} sheets -> {out}')


if __name__ == '__main__':
    main()
