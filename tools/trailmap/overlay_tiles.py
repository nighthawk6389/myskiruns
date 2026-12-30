"""The whole map in tiles, every overlay on it in a colour of its own with its trail's id beside it: read each tile
against the names, numbers and lines printed under the overlays. overlay_audit.py's companion: that one goes trail by
trail, this one place by place, so a line with no overlay, or two on one line, shows as well.

    python3 tools/trailmap/overlay_tiles.py --resort bromont --panel main --size 950,760 --zoom 1.6 --out work/bromont/t_
    python3 tools/trailmap/overlay_tiles.py --resort gore --size 900,700 --zoom 1.6 --only 3,4 --out work/gore/t_

Tiles are numbered row by row from 1 and overlap by 20 px; red dots are the ends of an overlay's parts, a ring a
trail's marker (a trail with no line on this panel).

Requires: pip install pillow
"""
import argparse
import colorsys
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from resort_files import resort_files  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
PAD = 20
Image.MAX_IMAGE_PIXELS = None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--resort', required=True)
    ap.add_argument('--panel')
    ap.add_argument('--size', default='950,760', help='a tile, map px')
    ap.add_argument('--zoom', type=float, default=1.6)
    ap.add_argument('--only', help='tile numbers')
    ap.add_argument('--out', required=True, help="the files' prefix")
    a = ap.parse_args()
    tw, th = map(int, a.size.split(','))
    only = {int(i) for i in a.only.split(',')} if a.only else None
    im = Image.open(os.path.join(REPO, 'public/maps', f'{a.resort}{"-" + a.panel if a.panel else ""}.jpg')).convert('RGB')
    trails = sorted(json.load(open(resort_files(a.resort, a.panel)['paths']))['trails'].items())
    (W, H), z, font = im.size, a.zoom, ImageFont.truetype(FONT, 14)
    nx, ny = math.ceil(W / tw), math.ceil(H / th)
    for n in range(nx * ny):
        if only and n + 1 not in only:
            continue
        x0, y0 = min(n % nx * tw, max(0, W - tw)) - PAD, min(n // nx * th, max(0, H - th)) - PAD
        c = im.crop((x0, y0, x0 + tw + 2 * PAD, y0 + th + 2 * PAD))
        c = c.resize((int(c.width * z), int(c.height * z)), Image.LANCZOS)
        o = c.copy()
        d, tags = ImageDraw.Draw(o), []

        def at(q):
            return ((q[0] * W / 100 - x0) * z, (q[1] * H / 100 - y0) * z)

        def shown(q):
            return 0 <= q[0] < o.width and 0 <= q[1] < o.height
        for h, (tid, t) in enumerate(trails):
            col = tuple(int(255 * v) for v in colorsys.hsv_to_rgb((h * 0.381966) % 1, 1, 0.95))
            for s in t['segments']:
                p = [at(q) for q in s]
                d.line(p, fill=col, width=5)
                for x, y in (p[0], p[-1]):
                    d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='red')
                seen = [q for q in p if shown(q)]
                if seen and sum(math.dist(u, v) for u, v in zip(p, p[1:])) > 25 * z:
                    tags.append((seen[len(seen) // 2], tid, col))
            if not t['segments'] and t.get('label') and shown(at(t['label'])):
                x, y = at(t['label'])
                d.ellipse((x - 22, y - 22, x + 22, y + 22), outline=col, width=4)
                tags.append(((x + 18, y - 18), tid, col))
        o = Image.blend(c, o, 0.72)
        d = ImageDraw.Draw(o)
        for (x, y), tid, col in tags:
            q = (min(x, o.width - 9 * len(tid)) + 7, y - 8)
            d.rectangle(d.textbbox(q, tid, font=font), fill='white')
            d.text(q, tid, fill=tuple(v * 3 // 5 for v in col), font=font)
        o.save(f'{a.out}{n + 1:02d}.png')
    print(f'{nx} x {ny} tiles of {tw} x {th} px: {a.out}NN.png')


if __name__ == '__main__':
    main()
