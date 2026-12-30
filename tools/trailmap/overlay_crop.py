"""One box of a committed map with its overlays drawn on it, each trail in its own colour with its id: the quickest
look at what the app shows (region_audit.py makes the full audit sheets).

    python3 tools/trailmap/overlay_crop.py big-sky/bowl 0,1400,2900,2900 --out crop.jpg [--zoom 0.6] [--ids mr-k,lobo]

The box is in map px (the image in public/maps/). Writes the crop and prints its size and how many trails show.
"""
import argparse
import json

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
COLOURS = ['#ff00ff', '#00e5ff', '#ff3030', '#ffd000', '#50ff50', '#ff9020', '#b070ff']

ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('resort', help='<id> or <id>/<panel>')
ap.add_argument('box', help='x0,y0,x1,y1, map px')
ap.add_argument('--out', required=True)
ap.add_argument('--zoom', type=float, default=1.0)
ap.add_argument('--ids', help='only these trails, comma-separated')
a = ap.parse_args()
only = set(a.ids.split(',')) if a.ids else None
r, _, p = a.resort.partition('/')
data = f'src/data/resorts/{r}' + (f'/panels/{p}' if p else '')
im = Image.open(f'public/maps/{r}{"-" + p if p else ""}.jpg').convert('RGB')
W, H = im.size
x0, y0, x1, y1 = map(int, a.box.split(','))
z = a.zoom
c = im.crop((x0, y0, x1, y1))
c = c.resize((round(c.width * z), round(c.height * z)), Image.LANCZOS)
d = ImageDraw.Draw(c)
font = ImageFont.load_default(13)


def inside(q):
    return 0 <= q[0] < c.width and 0 <= q[1] < c.height


tags = []
for t, v in json.load(open(f'{data}/trailPaths.json'))['trails'].items():
    if only and t not in only:
        continue
    col, hit = COLOURS[len(tags) % len(COLOURS)], []
    for s in v.get('segments') or []:
        q = [((x * W / 100 - x0) * z, (y * H / 100 - y0) * z) for x, y in s]
        if any(map(inside, q)):
            d.line(q, fill=col, width=3)
            hit += [e for e in q if inside(e)]
            for e in (q[0], q[-1]):
                d.ellipse([e[0] - 4, e[1] - 4, e[0] + 4, e[1] + 4], outline=col, width=2)
    if hit:
        tags.append((hit[len(hit) // 2], t, col))
for m, t, col in tags:
    d.text(m, t, fill=col, font=font, stroke_width=3, stroke_fill='black')
c.save(a.out, quality=88)
print(c.size, len(tags), 'trails')
