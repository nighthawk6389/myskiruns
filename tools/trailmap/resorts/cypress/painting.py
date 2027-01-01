"""Mount Strachan's map image: the large 2024-25 copy of the resort's picture (skimap.org's map 30089, 5,000 px wide) with what this season's
changed laid over it from the resort's own copy (3,000 px wide).

The two are one drawing; they differ in two spots on this mountain (CHANGED, px of the app's image): Midway Park, new, and the shape of Collins Park.
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
BOX = (2514, 0, 4999, 1625)  # the mountain's painting on the 2024-25 picture, px
NOW = (0.5998, 0, 1508.31, 0, 0.5998, -0.08)  # a px of the app's image on this season's picture (tools/trailmap/editions_diff.py)
CHANGED = [[(1538, 1176), (1574, 1176), (1596, 1246), (1614, 1300), (1634, 1408), (1634, 1426), (1606, 1428), (1570, 1346), (1512, 1332), (1512, 1290)],
           [(1746, 1384), (1766, 1362), (1882, 1344), (1900, 1352), (1900, 1378), (1862, 1424), (1822, 1478), (1790, 1480), (1700, 1552), (1684, 1552), (1684, 1516)]]


def compose(big, now):
    sharp = np.asarray(Image.open(big).convert('RGB').crop(BOX))
    h, w = sharp.shape[:2]
    new = cv2.warpAffine(np.asarray(Image.open(now).convert('RGB')), np.float64(NOW).reshape(2, 3), (w, h),
                         flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    mask = np.zeros((h, w), np.float32)
    for corners in CHANGED:
        cv2.fillPoly(mask, [np.int32(corners)], 1)
    k = cv2.GaussianBlur(mask, (0, 0), 1)[..., None]
    return Image.fromarray(np.round(sharp * (1 - k) + new * k).astype(np.uint8)), new


if __name__ == '__main__':
    W = sys.argv[1]
    im, _new = compose(os.path.join(W, 'map-2024.jpg'), os.path.join(W, 'map-2026.jpg'))
    im.save(os.path.join(W, 'strachan', 'map.png'))
    print(im.size)
