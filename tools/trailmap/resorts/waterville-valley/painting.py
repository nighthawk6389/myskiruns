"""Waterville Valley's map image: one painting of James Niehues's, put together from three of the resort's editions of it.

- sharp.jpg, the 2024 edition (4,500 px wide), gives most of it: this season's picture is the same drawing at half the size.
- now.jpg, this season's (2,250 px), is laid over it in the places CHANGED, where the two differ: the Tecumseh Express's line, the night
  skiing terrain around the Exhibition T-Bar with its park and NASTAR's sign, the World Cup T-Bar gone, the legend.
- bare.jpg, the 2016 edition (3,750 px), fills in what is under BOXES: the resort's name, the boxes of statistics, amenities and parking lots
  (one hides a bend of Governor's Run) and a stray number over the trees.

Places are px of this season's picture. Each layer's colours are fitted to the first one's where they show the same.
"""
import os
import sys

import cv2
import numpy as np

SIZE = (2250, 1726)  # px: this season's picture
K = 2  # the sharp one's px to one of this season's
CHANGED = [(1370, 380, 1760, 1310), (1560, 1230, 2170, 1520)]
WHOLE = [(1584, 1258, 2166, 1496)]  # the legend's boxes: all of them
BOXES = [(500, 50, 660, 165), (500, 165, 1135, 552), (500, 660, 590, 945), (500, 895, 816, 1460), (560, 790, 712, 832)]
BARE = [[0.60031, -0.0002, 0.36967], [-0.0002, 0.59992, 1.50034]]  # bare.jpg's px to this season's (SIFT matches, half within 0.5 px)


def terms(im):
    """A colour's terms for a fit: itself, its squares and products."""
    a, b, c = (im.reshape(-1, 3).astype(np.float32) / 255).T
    return np.c_[np.ones_like(a), a, b, c, a * a, b * b, c * c, a * b, b * c, a * c]


def fitted(im, to, far=14):
    """im in to's colours, learnt where the two show the same thing."""
    small, ref = (cv2.resize(x, SIZE, interpolation=cv2.INTER_AREA) for x in (im, to))
    same = (cv2.GaussianBlur(np.abs(small.astype(np.float32) - ref).max(2), (0, 0), 2) < far).ravel()
    fit = np.linalg.lstsq(terms(small)[same][::7], ref.reshape(-1, 3)[same][::7].astype(np.float32), rcond=None)[0]
    return np.clip(terms(im) @ fit, 0, 255).reshape(im.shape).astype(np.float32)


def laid(under, over, mask, soft):
    k = np.clip(cv2.GaussianBlur(mask.astype(np.float32), (0, 0), soft), 0, 1)[..., None]
    return under * (1 - k) + over * k


def compose(folder):
    sharp, now, bare = (cv2.imread(os.path.join(folder, n)) for n in ('sharp.jpg', 'now.jpg', 'bare.jpg'))
    assert now.shape[1::-1] == SIZE and sharp.shape[1] == K * SIZE[0], (now.shape, sharp.shape)
    size = (SIZE[0] * K, SIZE[1] * K)
    sharp = sharp[:size[1]] if sharp.shape[0] >= size[1] else cv2.copyMakeBorder(sharp, 0, size[1] - sharp.shape[0], 0, 0, cv2.BORDER_REPLICATE)
    small = cv2.resize(sharp, SIZE, interpolation=cv2.INTER_AREA).astype(np.float32)
    far = cv2.GaussianBlur(np.abs(now.astype(np.float32) - small).max(2), (0, 0), 1.5)
    mask = np.zeros(SIZE[::-1], np.uint8)
    for x0, y0, x1, y1 in CHANGED:
        mask[y0:y1, x0:x1] = far[y0:y1, x0:x1] > 20
    mask = cv2.dilate(cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((11, 11), np.uint8))
    for x0, y0, x1, y1 in WHOLE:
        mask[y0:y1, x0:x1] = 1
    up = cv2.resize(now, size, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    im = laid(sharp.astype(np.float32), up, cv2.resize(mask, size, interpolation=cv2.INTER_NEAREST), 2)
    bare = fitted(cv2.warpAffine(bare, np.array(BARE) * K, size, flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), sharp)
    mask = np.zeros(size[::-1], np.uint8)
    for x0, y0, x1, y1 in BOXES:
        mask[y0 * K:y1 * K, x0 * K:x1 * K] = 1
    return np.round(np.clip(laid(im, bare, mask, 1.5), 0, 255)).astype(np.uint8)


if __name__ == '__main__':
    cv2.imwrite(os.path.join(sys.argv[1], 'whole.png'), compose(sys.argv[1]))
