"""Contact sheets of a carried-over review against the new edition's overlays: each trail's reviewed line (red, wide)
under its new overlay (blue), on the new map (tools/trailmap/carry_review.py; after its apply).

    python3 tools/trailmap/review_diff.py killington --trails bear-claw,the-jug --out work/killington/diff.jpg
"""
import argparse
import json
import os

from PIL import Image, ImageDraw

import carry_review as cr

ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('resort')
ap.add_argument('--trails', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--tile', type=int, default=460)
ap.add_argument('--cols', type=int, default=4)
a = ap.parse_args()
data, folder, w = cr.paths(a.resort)
Image.MAX_IMAGE_PIXELS = None
im = Image.open(f'{w}/map.png').convert('RGB')
W, H = im.size
R = json.load(open(f'{folder}/review.json'))['reviews']
P = json.load(open(f'{data}/trailPaths.json'))['trails']
ids = a.trails.split(',')
rows = -(-len(ids) // a.cols)
sheet = Image.new('RGB', (a.cols * a.tile, rows * (a.tile + 18)), 'white')
for k, t in enumerate(ids):
    old = R.get(t, {}).get('line', [])
    new = [[(x * W / 100, y * H / 100) for x, y in s] for s in P.get(t, {}).get('segments', [])]
    pts = [q for s in old + new for q in s]
    if not pts:
        continue
    x0, y0 = min(p[0] for p in pts) - 40, min(p[1] for p in pts) - 40
    x1, y1 = max(p[0] for p in pts) + 40, max(p[1] for p in pts) + 40
    side = max(x1 - x0, y1 - y0)
    x0, y0 = (x0 + x1 - side) / 2, (y0 + y1 - side) / 2
    z = a.tile / side
    c = im.crop((round(x0), round(y0), round(x0 + side), round(y0 + side))).resize((a.tile, a.tile), Image.LANCZOS)
    d = ImageDraw.Draw(c, 'RGBA')
    f = lambda q: ((q[0] - x0) * z, (q[1] - y0) * z)  # noqa: E731
    for s in old:
        d.line([f(q) for q in s], fill=(255, 0, 0, 120), width=9)
    for s in new:
        d.line([f(q) for q in s], fill=(0, 60, 255, 255), width=3)
    x, y = k % a.cols * a.tile, k // a.cols * (a.tile + 18)
    sheet.paste(c, (x, y + 18))
    ImageDraw.Draw(sheet).text((x + 4, y + 3), f"{t} ({R.get(t, {}).get('status', 'new')})", fill='black')
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
sheet.save(a.out, quality=85)
print(sheet.size, a.out)
