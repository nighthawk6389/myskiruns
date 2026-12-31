"""The crops names.py was read on: this season's map, or the 2019-20 one laid on it, under a grid in map px.

    python3 tools/trailmap/resorts/mount-sunapee/reading_crops.py now|2019 ZOOM NAME:x0,y0,x1,y1 ...   # after prepare.py

The 2019-20 map (a PDF of one flat picture, 3750 px wide: https://skimap.org/skimaps/view/15772, fetched to map19.pdf) has the same
painting of James Niehues's, sharper, with its names printed without a white halo and without the slow zones' yellow hatching: the slopes
show between the letters. OLD_AFFINE carries its px to the map's (SIFT matches and RANSAC, 2,164 matches, half of them within 0.33 px,
95% within 0.8). Writes $MOUNT_SUNAPEE_WORK/crop_NAME.png.
"""
import io
import os
import subprocess
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.abspath(os.environ.get('MOUNT_SUNAPEE_WORK', os.path.join(HERE, '../../../../work/mount-sunapee')))
OLD_AFFINE = [[0.66296, 0, -6.153], [0, 0.67187, -51.966]]
K = 2  # px of the crops' source per map px


def source(which):
    now = Image.open(os.path.join(W, 'map.png')).convert('RGB')
    size = (now.width * K, now.height * K)
    if which == 'now':
        return now.resize(size, Image.LANCZOS)
    pdf = os.path.join(W, 'map19.pdf')
    if not os.path.exists(pdf):
        subprocess.run(['curl', '-sSfL', '-A', 'Mozilla/5.0', '-o', pdf, 'https://skimap.org/skimaps/view/15772'], check=True)
    doc = pymupdf.open(pdf)
    old = Image.open(io.BytesIO(doc.extract_image(doc[0].get_images()[0][0])['image'])).convert('RGB')
    return Image.fromarray(cv2.warpAffine(np.asarray(old), np.array(OLD_AFFINE) * K, size, flags=cv2.INTER_CUBIC))


if __name__ == '__main__':
    im, zoom = source(sys.argv[1]), float(sys.argv[2])
    font = ImageFont.load_default(14)
    for a in sys.argv[3:]:
        name, box = a.split(':')
        x0, y0, x1, y1 = map(int, box.split(','))
        crop = im.crop([v * K for v in (x0, y0, x1, y1)]).resize((int((x1 - x0) * zoom), int((y1 - y0) * zoom)), Image.LANCZOS)
        d = ImageDraw.Draw(crop, 'RGBA')
        for lo, hi, across in ((x0, x1, True), (y0, y1, False)):
            for v in range(-(-lo // 50) * 50, hi, 50):
                p = (v - lo) * zoom
                d.line([(p, 0), (p, crop.height)] if across else [(0, p), (crop.width, p)], fill=(255, 0, 255, 90 if v % 100 else 160))
                d.text((p + 2, 1) if across else (1, p + 1), str(v), fill=(200, 0, 0), font=font, stroke_width=2, stroke_fill='white')
        crop.save(os.path.join(W, f'crop_{name}.png'))
        print(name, crop.size)
