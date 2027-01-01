"""Dodge Ridge's map image: the sharp 2023 copy of its painting (skimap.org's map 25430, 7500 px wide) with what this season's map changed laid
over it from the resort's own copy (2560 px wide, the picture under its interactive trail map).

The two are one drawing to a hundredth of a px once the big one is scaled down; they differ in the spots below (CHANGED, px of the resort's
copy): the heights printed in the sky, the ski patrols' red crosses, the parks' pills, lettered now and fewer, and with them the squares of Center Bowl
and Lower Gold Nugget; a diamond below Stagecoach; Diamond Back, black now. The key at the right is left off.
"""
import os

import cv2
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
CUT = 2272  # px of the resort's copy: the key begins here
SIZE = (4256, 2331)  # px of the app's image
K = SIZE[0] / CUT
CHANGED = [(449, 52, 241, 72), (718, 95, 108, 150), (850, 190, 70, 50), (920, 288, 62, 60), (1952, 392, 242, 68), (1850, 390, 82, 82),
           (1040, 480, 50, 50), (1560, 535, 116, 180), (1540, 728, 168, 190), (1870, 748, 55, 60), (1990, 792, 52, 60), (1802, 836, 86, 60),
           (66, 944, 50, 50), (2124, 1050, 54, 56), (1952, 1070, 85, 82)]


def compose(now_jpg, sharp_jpg):
    now = Image.open(now_jpg).convert('RGB')
    sharp = Image.open(sharp_jpg).convert('RGB')
    w = round(SIZE[0] * now.width / CUT)  # the whole picture's width, its key too
    big = np.asarray(sharp.resize((w, round(now.height * K)), Image.LANCZOS))[:, :SIZE[0]]
    new = np.asarray(now.resize((w, round(now.height * K)), Image.LANCZOS))[:, :SIZE[0]]
    d = np.abs(cv2.GaussianBlur(big, (0, 0), 4).astype(int) - cv2.GaussianBlur(new, (0, 0), 4)).max(2)
    mask = np.zeros(d.shape, np.uint8)
    for x, y, bw, bh in CHANGED:
        box = np.s_[round(y * K):round((y + bh) * K), round(x * K):round((x + bw) * K)]
        mask[box] = d[box] > 22
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((15, 15)))
    a = cv2.GaussianBlur(cv2.dilate(mask, np.ones((13, 13))).astype(np.float32), (0, 0), 2)[..., None]
    return Image.fromarray(np.round(big * (1 - a) + new * a).astype(np.uint8))


if __name__ == '__main__':
    W = os.environ.get('DODGE_RIDGE_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../work/dodge-ridge'))
    im = compose(os.path.join(W, 'map_now.jpg'), os.path.join(W, 'map_2023.jpg'))
    im.save(os.path.join(W, 'map.png'))
    print(im.size)
