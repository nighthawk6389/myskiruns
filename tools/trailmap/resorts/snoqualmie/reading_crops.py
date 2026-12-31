"""The crops names.py was read on: a panel of this season's maps, or its bare painting, under a grid in the panel's px.

    python3 tools/trailmap/resorts/snoqualmie/reading_crops.py PANEL now|bare ZOOM NAME:x0,y0,x1,y1 ...   # after prepare.py

Bare paintings: three older PDFs of the resort's on skimap.org hold Ron Bomba's paintings of West, Central and Alpental as images without
any lines, symbols or names, which their vectors lay over them. This season's flat JPEGs show the same paintings, so the slopes under the
names can be seen. BARE carries each one's px to the panel's (SIFT matches and RANSAC, half of them within 0.4 px, 95% within 1.1);
West's left edge is on Central's painting. East and Hidden Valley were painted new for 2026: no bare copy. check_lines.py reads the
bare.png this writes.
Writes $SNOQUALMIE_WORK/PANEL/bare.png (at K times the panel's size) and crop_NAME.png.
"""
import os
import subprocess
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.abspath(os.environ.get('SNOQUALMIE_WORK', os.path.join(HERE, '../../../../work/snoqualmie')))
K = 2  # px of the crops' source per panel px
# panel -> [(skimap.org's number, the image in its PDF, (x scale, y scale), (x, y) of its corner)], the later ones laid over the earlier
BARE = {'west': [(40863, 76, (1.3644, 1.3657), (-2792.2292, -1342.8929)), (40864, 66, (1.3644, 1.3652), (693.9733, -1342.3428))],
        'central': [(40863, 76, (1.0687, 1.0674), (-226.6788, -930.891))],
        'alpental': [(40865, 24, (0.9892, 0.9886), (-84.5342, -108.1624))],
        'edelweiss': [(40865, 25, (0.6881, 0.6877), (-293.9523, -48.5311))]}


def painting(number, xref):
    pdf = os.path.join(W, f'skimap-{number}.pdf')
    if not os.path.exists(pdf):
        subprocess.run(['curl', '-sSfL', '-A', 'Mozilla/5.0', '-o', pdf, f'https://skimap.org/skimaps/view/{number}'], check=True)
    pix = pymupdf.Pixmap(pymupdf.open(pdf), xref)
    if pix.n - pix.alpha != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    return np.asarray(Image.frombytes('RGBA' if pix.alpha else 'RGB', (pix.width, pix.height), pix.samples).convert('RGB'))


def bare(panel, size):
    out = np.full((size[1], size[0], 3), 255, np.uint8)
    for number, xref, (sx, sy), (x, y) in BARE[panel]:
        old, m = painting(number, xref), np.array([[sx, 0, x], [0, sy, y]]) * K
        on = cv2.warpAffine(np.full(old.shape[:2], 255, np.uint8), m, size) > 254
        out[on] = cv2.warpAffine(old, m, size, flags=cv2.INTER_CUBIC)[on]
    return Image.fromarray(out)


if __name__ == '__main__':
    panel, which, zoom = sys.argv[1], sys.argv[2], float(sys.argv[3])
    now = Image.open(os.path.join(W, panel, 'map.png')).convert('RGB')
    size = (now.width * K, now.height * K)
    im = now.resize(size, Image.LANCZOS) if which == 'now' else bare(panel, size)
    if which == 'bare':
        im.save(os.path.join(W, panel, 'bare.png'))
    font = ImageFont.load_default(14)
    for a in sys.argv[4:]:
        name, box = a.split(':')
        x0, y0, x1, y1 = map(int, box.split(','))
        crop = im.crop([v * K for v in (x0, y0, x1, y1)]).resize((int((x1 - x0) * zoom), int((y1 - y0) * zoom)), Image.LANCZOS)
        d = ImageDraw.Draw(crop, 'RGBA')
        for lo, hi, across in ((x0, x1, True), (y0, y1, False)):
            for v in range(-(-lo // 50) * 50, hi, 50):
                p = (v - lo) * zoom
                d.line([(p, 0), (p, crop.height)] if across else [(0, p), (crop.width, p)], fill=(255, 0, 255, 90 if v % 100 else 160))
                d.text((p + 2, 1) if across else (1, p + 1), str(v), fill=(200, 0, 0), font=font, stroke_width=2, stroke_fill='white')
        crop.save(os.path.join(W, panel, f'crop_{name}.png'))
        print(name, crop.size)
