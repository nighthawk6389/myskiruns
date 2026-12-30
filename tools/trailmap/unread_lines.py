"""Trail-coloured drawings of a PDF page with no line piece on them: what the extraction left out (a line thinner or
wider than its flags take, a filled ribbon, a dash), and what only looks like a line (icons, legends).

    python3 tools/trailmap/unread_lines.py map.pdf work/<id>/pieces.json --image-size 4224x3152 --clip 40,165,1360,1150 \\
        --color green=0.22,0.71,0.29 --color blue=0,0.58,0.85 --color black=0.14,0.12,0.13

--clip: the page area of the map image, PDF points. Prints colour, type, width, length, dashes and box (map px) of each
drawing at least half of which is 6 px or more from every piece. Give untrusted PDFs to python3 -I.
"""
import argparse
import json
import math

import pymupdf

ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('pdf')
ap.add_argument('pieces')
ap.add_argument('--image-size', required=True, help='WxH, px')
ap.add_argument('--clip', required=True, help='x0,y0,x1,y1, PDF points')
ap.add_argument('--color', action='append', required=True, help='name=r,g,b (0-1); repeat')
ap.add_argument('--min-length', type=float, default=4, help='PDF points')
a = ap.parse_args()
W, H = map(int, a.image_size.split('x'))
cx0, cy0, cx1, cy1 = map(float, a.clip.split(','))
sx, sy = W / (cx1 - cx0), H / (cy1 - cy0)
COLOURS = {k: tuple(map(float, v.split(','))) for k, v in (c.split('=') for c in a.color)}
grid = set()
for p in json.load(open(a.pieces))['polylines']:
    q = [(x * W / 100, y * H / 100) for x, y in p['points']]
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 3))
        grid |= {(int((ax + (bx - ax) * i / n) // 6), int((ay + (by - ay) * i / n) // 6)) for i in range(n + 1)}


def near(x, y):
    return any((int(x // 6) + i, int(y // 6) + j) in grid for i in (-1, 0, 1) for j in (-1, 0, 1))


for g in pymupdf.open(a.pdf)[0].get_drawings():
    col = g.get('color') if g['type'] in ('s', 'fs') else g.get('fill')
    name = next((k for k, v in COLOURS.items() if col and max(abs(p - q) for p, q in zip(col, v)) < 0.06), None)
    r = g['rect']
    size = math.hypot(r.width, r.height)
    if not name or size < a.min_length:
        continue
    pts = [((it[1].x + it[2].x) / 2, (it[1].y + it[2].y) / 2) for it in g['items'] if it[0] == 'l']
    pts += [(sum(p.x for p in it[1:5]) / 4, sum(p.y for p in it[1:5]) / 4) for it in g['items'] if it[0] == 'c']
    q = [((x - cx0) * sx, (y - cy0) * sy) for x, y in pts]
    q = [(x, y) for x, y in q if 0 < x < W and 0 < y < H]
    if q and sum(not near(*p) for p in q) >= max(1, len(q) * 0.5):
        print(name, g['type'], round(g.get('width') or 0, 2), 'pt wide,', round(size, 1), 'pt long, dashes', g.get('dashes'),
              len(g['items']), 'items at', [round(v) for v in ((r.x0 - cx0) * sx, (r.y0 - cy0) * sy, (r.x1 - cx0) * sx, (r.y1 - cy0) * sy)])
