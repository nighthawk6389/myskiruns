"""Lines one edition of a trail map draws and the other doesn't: the runs' ink on the new image with none of its colour
near it on last season's PDF, and the reverse. For a map whose lines come from an older PDF of the same artwork laid on
a new image (Fernie: its new map no longer draws one branch of Black Cloud).

    python3 -I tools/trailmap/line_ink_diff.py --image work/fernie/fernie_2026-27.jpg --pdf work/fernie/fernie_2025-26.pdf \\
        --scale 2.77778 --offset=-5.3,-1.3 --box 118,40,3668,2196 --out work/fernie/line_ink.png \\
        --color blue=10,135,200 --color green=10,155,83 --color black=32,32,34

--scale, --offset: image px = PDF pt * scale + offset. Prints each stretch of ink that is long and thin and draws them
side by side in --out (new left, old right). Text, boundaries and lift lines of a colour show too: look at each.

Requires: pip install "pymupdf<2" pillow numpy scipy
"""
import argparse

import numpy as np
import pymupdf
from PIL import Image, ImageDraw
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--image', required=True)
    ap.add_argument('--pdf', required=True)
    ap.add_argument('--scale', type=float, required=True)
    ap.add_argument('--offset', default='0,0')
    ap.add_argument('--color', action='append', required=True, help='name=r,g,b')
    ap.add_argument('--box', help='the part to compare, image px')
    ap.add_argument('--tol', type=int, default=34, help='how far a channel may be from the colour')
    ap.add_argument('--reach', type=int, default=5, help='px within which the other edition has the same ink')
    ap.add_argument('--min', type=int, default=32, help='px a stretch must be long')
    ap.add_argument('--out')
    a = ap.parse_args()
    dx, dy = (float(v) for v in a.offset.split(','))
    new = Image.open(a.image).convert('RGB')
    page = pymupdf.open(a.pdf)[0]
    pix = page.get_pixmap(matrix=pymupdf.Matrix(a.scale, a.scale), alpha=False)
    old = Image.new('RGB', new.size, 'white')
    old.paste(Image.frombytes('RGB', (pix.width, pix.height), pix.samples), (round(dx), round(dy)))
    box = tuple(int(v) for v in a.box.split(',')) if a.box else (0, 0, *new.size)
    N, O = (np.asarray(im).astype(int) for im in (new, old))
    found = []
    for spec in a.color:
        name, rgb = spec.split('=')
        c = np.array([int(v) for v in rgb.split(',')])
        ink = [np.abs(x - c).max(2) < a.tol for x in (N, O)]
        for which, x, y in (('new only', *ink), ('old only', *ink[::-1])):
            left = ndimage.binary_closing(x & ~ndimage.binary_dilation(y, iterations=a.reach), iterations=2)
            lab, _n = ndimage.label(left, np.ones((3, 3)))
            for i, s in enumerate(ndimage.find_objects(lab), 1):
                (y0, y1), (x0, x1) = ((v.start, v.stop) for v in s)
                px, across = int((lab[s] == i).sum()), np.hypot(y1 - y0, x1 - x0)
                if (max(y1 - y0, x1 - x0) >= a.min and 2 * across < px < 9 * across
                        and box[0] < x0 and box[1] < y0 and x1 < box[2] and y1 < box[3]):
                    found.append((name, which, (x0, y0, x1, y1), px))
                    print(f'{len(found):4} {name:8}{which}  {x0},{y0} to {x1},{y1}  {px} px')
    if a.out and found:
        w, cols = 200, 4
        sheet = Image.new('RGB', (cols * (2 * w + 10), -(-len(found) // cols) * (w + 10)), 'white')
        for k, (name, which, (x0, y0, x1, y1), _px) in enumerate(found):
            r = max(60, (max(x1 - x0, y1 - y0) + 30) // 2)
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            for j, im in enumerate((new, old)):
                t = im.crop((cx - r, cy - r, cx + r, cy + r)).resize((w, w), Image.LANCZOS)
                if not j:
                    ImageDraw.Draw(t).text((3, 3), f'{k + 1} {name} {which}', fill='red')
                sheet.paste(t, ((k % cols) * (2 * w + 10) + j * w, (k // cols) * (w + 10)))
        sheet.save(a.out)


if __name__ == '__main__':
    main()
