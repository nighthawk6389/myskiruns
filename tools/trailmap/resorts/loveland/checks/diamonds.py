"""The black diamonds on Loveland's trail map image (resort.py's SYMBOLS): dark blobs of a diamond's size and fill on the
image four times over, 'D' one diamond, 'DD' two side by side (two diamonds, or the two of an "EX"), with their middles in
the image's px. Each was then looked at on a crop: a tree or a letter can pass, and "EX" is told from a plain pair by eye.

    python3 tools/trailmap/resorts/loveland/checks/diamonds.py     # regen.sh must have fetched the image
"""
import os

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../..'))
W = os.environ.get('LOVELAND_WORK', os.path.join(REPO, 'work/loveland'))
im = Image.open(os.path.join(W, 'loveland_2025-26.jpg')).convert('RGB')
dark = np.asarray(im.resize((im.width * 4, im.height * 4), Image.LANCZOS)).max(2) < 95
lab, n = ndimage.label(dark)
area = ndimage.sum(dark, lab, range(1, n + 1))
for a, s in zip(area, ndimage.find_objects(lab)):
    h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
    x, y = (s[1].start + s[1].stop) / 8, (s[0].start + s[0].stop) / 8
    if a < 500 or not 24 < h < 60 or (y > 680 and x > 380):  # the insets and the key
        continue
    fill = a / (w * h)
    kind = 'D' if 0.38 < fill < 0.72 and 0.75 < w / h < 1.4 else 'DD' if 1.5 < w / h < 2.6 and fill > 0.3 else None
    if kind:
        print(kind, round(x, 1), round(y, 1), 'size', w / 4, h / 4, 'fill', round(fill, 2))
