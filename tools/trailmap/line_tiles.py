"""Overlapping tiles of a map with its drawn lines numbered over it and a grid in its page's points: what a reading for
join_names.py is made from. The lines, in the page's points, come from the resort's own lines.py (`lines.py ... --json`).

    python3 tools/trailmap/line_tiles.py --map work/<id>/map.png --lines work/<id>/lines.json --clip x0,y0,x1,y1 \\
        --size 200,150 --zoom 5 --out work/<id>/tiles/t [--box x0,y0,x1,y1] [--grid 20] [--plain]

--clip is the page box the map image shows (resort.py's), --size and --box in points, --zoom the tile's px per point;
--plain leaves the lines out. A line's number is its place in lines.json.
"""
import argparse
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

Image.MAX_IMAGE_PIXELS = None
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INKS = [(255, 0, 255), (255, 130, 0), (0, 220, 220), (255, 50, 50), (150, 60, 255)]


def starts(a, b, size):
    n = max(1, math.ceil((b - a - size) / (size * .88)) + 1)
    return [a + (b - a - size) * i / max(1, n - 1) for i in range(n)]


def floats(s):
    return [float(v) for v in s.split(',')]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--map', required=True)
    ap.add_argument('--lines', required=True)
    ap.add_argument('--clip', type=floats, required=True)
    ap.add_argument('--size', type=floats, required=True)
    ap.add_argument('--zoom', type=float, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--box', type=floats)
    ap.add_argument('--grid', type=int, default=20)
    ap.add_argument('--plain', action='store_true')
    a = ap.parse_args()
    image, clip, box, (w, h), z, grid = Image.open(a.map).convert('RGB'), a.clip, a.box or a.clip, a.size, a.zoom, a.grid
    scale = image.width / (clip[2] - clip[0])
    drawn = [] if a.plain else json.load(open(a.lines))
    big, small = ImageFont.truetype(FONT, 15), ImageFont.truetype(FONT, 12)
    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    k = 0
    for y0 in starts(box[1], box[3], h):
        for x0 in starts(box[0], box[2], w):
            k += 1
            part = [(v - o) * scale for v, o in zip((x0, y0, x0 + w, y0 + h), (clip[0], clip[1]) * 2)]
            im = image.crop([round(v) for v in part]).resize((round(w * z), round(h * z)), Image.LANCZOS)
            d = ImageDraw.Draw(im)
            for i, (_colour, p) in enumerate(drawn):
                s, ink = [((x - x0) * z, (y - y0) * z) for x, y in p], INKS[i % 5]
                d.line(s, fill=ink, width=2)
                for e in (s[0], s[-1]):
                    d.ellipse([e[0] - 3, e[1] - 3, e[0] + 3, e[1] + 3], outline=ink, width=2)
                seen = [q for q in s if 5 < q[0] < im.width - 30 and 5 < q[1] < im.height - 15]
                if seen:
                    m = seen[len(seen) // 2]
                    d.text((m[0] + 5, m[1] - 8), str(i), fill=ink, font=big, stroke_width=2, stroke_fill='white')
            for gx in range(int(x0 // grid + 1) * grid, int(x0 + w) + 1, grid):
                d.line([((gx - x0) * z, 0), ((gx - x0) * z, 8)], fill='red', width=2)
                d.text(((gx - x0) * z + 2, 0), str(gx), fill='red', font=small, stroke_width=1, stroke_fill='white')
            for gy in range(int(y0 // grid + 1) * grid, int(y0 + h) + 1, grid):
                d.line([(0, (gy - y0) * z), (8, (gy - y0) * z)], fill='red', width=2)
                d.text((10, (gy - y0) * z - 6), str(gy), fill='red', font=small, stroke_width=1, stroke_fill='white')
            im.save(f'{a.out}{k:02d}.png')
            print(k, round(x0), round(y0), im.size)


if __name__ == '__main__':
    main()
