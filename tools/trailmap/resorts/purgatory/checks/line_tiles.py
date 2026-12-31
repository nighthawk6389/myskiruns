"""Overlapping tiles of a map's page with its drawn lines (lines.py) numbered over it and a grid in the page's points:
what the runs in names.py were read from.

    python3 tools/trailmap/resorts/purgatory/checks/line_tiles.py main|couloir --size 200,150 --zoom 7 --out work/purgatory/tiles/m
        [--box x0,y0,x1,y1] [--plain] [--work work/purgatory]
"""
import argparse
import math
import os
import sys

import pymupdf
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lines import lines  # noqa: E402
from resort import PAGE  # noqa: E402

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
INKS = [(255, 0, 255), (255, 130, 0), (0, 220, 220), (255, 50, 50), (150, 60, 255)]


def starts(a, b, size):
    n = max(1, math.ceil((b - a - size) / (size * .88)) + 1)
    return [a + (b - a - size) * i / max(1, n - 1) for i in range(n)]


def floats(s):
    return [float(v) for v in s.split(',')]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('panel', choices=PAGE)
    ap.add_argument('--size', type=floats, required=True)
    ap.add_argument('--zoom', type=float, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--box', type=floats)
    ap.add_argument('--plain', action='store_true')
    ap.add_argument('--work', default='work/purgatory')
    a = ap.parse_args()
    pdf, box, _scale = PAGE[a.panel]
    pdf, box, (w, h), z = os.path.join(a.work, pdf), a.box or box, a.size, a.zoom
    page, drawn = pymupdf.open(pdf)[0], [] if a.plain else lines(pdf, a.panel)
    big, small = ImageFont.truetype(FONT, 15), ImageFont.truetype(FONT, 12)
    grid = 20 if a.panel == 'main' else 50
    os.makedirs(os.path.dirname(a.out) or '.', exist_ok=True)
    k = 0
    for y0 in starts(box[1], box[3], h):
        for x0 in starts(box[0], box[2], w):
            k += 1
            px = page.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(x0, y0, x0 + w, y0 + h))
            im = Image.frombytes('RGB', (px.width, px.height), px.samples)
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
