"""One box of two editions of a trail-map PDF, one above the other (or side by side), the new one with a ruler in PDF
points: to see what a new season changed there.

    python3 tools/trailmap/two_editions.py old.pdf new.pdf 620,560,940,840 --out both.jpg [--zoom 4] [--shift dx,dy] [--beside]

The box is in the new page's points; --shift is what to add to an old point to get the new one.
"""
import argparse

import pymupdf
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('old')
ap.add_argument('new')
ap.add_argument('box', help="x0,y0,x1,y1, the new page's points")
ap.add_argument('--out', required=True)
ap.add_argument('--zoom', type=float, default=4)
ap.add_argument('--shift', default='0,0')
ap.add_argument('--beside', action='store_true')
a = ap.parse_args()
x0, y0, x1, y1 = map(float, a.box.split(','))
dx, dy = map(float, a.shift.split(','))
z = a.zoom


def crop(f, ox, oy):
    clip = pymupdf.Rect(x0 - ox, y0 - oy, x1 - ox, y1 - oy)
    p = pymupdf.open(f)[0].get_pixmap(matrix=pymupdf.Matrix(z, z), clip=clip)
    return Image.frombytes('RGB', (p.width, p.height), p.samples)


A, B = crop(a.old, dx, dy), crop(a.new, 0, 0)
d = ImageDraw.Draw(B)
for g in range(int(x0 // 20 * 20), int(x1) + 1, 20):
    d.line([((g - x0) * z, 0), ((g - x0) * z, 7)], fill='red', width=2)
    d.text(((g - x0) * z + 2, 6), str(g), fill='red')
for g in range(int(y0 // 20 * 20), int(y1) + 1, 20):
    d.line([(0, (g - y0) * z), (7, (g - y0) * z)], fill='red', width=2)
    d.text((9, (g - y0) * z - 5), str(g), fill='red')
out = Image.new('RGB', (A.width * 2 + 6, A.height) if a.beside else (A.width, A.height * 2 + 6), 'red')
out.paste(A, (0, 0))
out.paste(B, (A.width + 6, 0) if a.beside else (0, A.height + 6))
out.save(a.out, quality=88)
print(out.size)
