"""The front side's map image: the sharper copy of its painting on the 2021-22 sheet (skimap.org's map 22145, where it is 1666 px wide) with what
this season's map changed laid over it from the resort's own copy (1170 px wide, and compressed hard).

The two are one drawing; they differ in three spots (CHANGED, px of the app's image), none of them a run: the cross-country sign "Upper Orange Loop",
new; the carpet's name, The Space Worm (Big Time Carpet before); the Orange Lift's sign, a quad's now.
"""
import os

import cv2
import numpy as np
from PIL import Image

BOX = (67, 366, 1733, 1451)  # the front's painting on the 2021-22 sheet, px
NOW = (0.7265192, 8.2e-05, -36.4146386, 2.14e-05, 0.7268345, 88.1628591)  # a px of the app's image on this season's picture (editions_diff.py)
CHANGED = [  # corners, px of the app's image
    [(789, 960), (818, 960), (818, 989), (789, 989)], [(823, 960), (831, 960), (817, 1029), (808, 1029)],
    [(833, 966), (888, 966), (893, 1002), (884, 1024), (836, 1024), (826, 1002)],  # the sign's square, arrow and words
    [(936, 914), (1030, 910), (1031, 923), (937, 927)],  # the carpet's name
    [(1317, 442), (1352, 442), (1352, 469), (1317, 469)]]  # the quad's sign


def compose(now_jpg, sheet_jpg):
    sharp = np.asarray(Image.open(sheet_jpg).convert('RGB').crop(BOX))
    h, w = sharp.shape[:2]
    a, b, c, d, e, f = NOW
    new = cv2.warpAffine(np.asarray(Image.open(now_jpg).convert('RGB')), np.float64([[a, b, c], [d, e, f]]), (w, h),
                         flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    mask = np.zeros((h, w), np.float32)
    for corners in CHANGED:
        cv2.fillPoly(mask, [np.int32(corners)], 1)
    k = cv2.GaussianBlur(mask, (0, 0), 1)[..., None]
    return Image.fromarray(np.round(sharp * (1 - k) + new * k).astype(np.uint8))


if __name__ == '__main__':
    W = os.environ.get('NUBS_NOB_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../work/nubs-nob'))
    im = compose(os.path.join(W, 'front-2026.jpg'), os.path.join(W, 'map-2021.jpg'))
    im.save(os.path.join(W, 'front.png'))
    print(im.size)
