"""Saddleback's painting without its overprint, twice as sharp as this season's PDF has it.

The 2026-27 PDF holds James Niehues's painting as an image of its own at 2401 x 1501 px, bare of names and symbols. Last season's map is a
flat picture (7350 x 3150 px) of the same painting at twice that, under its overprint. So: last season's picture where nothing is printed on
it, and the PDF's painting, enlarged and in the picture's colours, under what is (this season's map prints nearly the same things there).

    python3 tools/trailmap/resorts/saddleback/painting.py work/saddleback/map.pdf work/saddleback/map25.png work/saddleback/painting.png
"""
import io
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image

UP = 2
# the PDF's painting (px) on last season's picture (px): by 60 matched points, median 0.19 px off
AFFINE = np.array([[1.99961576, -0.0000421445684, 1273.96660], [-0.000159564290, 1.99900771, 74.8257925]])
PRINT, GROW = 26, 9  # levels off the bare painting where something is printed; px around it


def bare(pdf):
    d = pymupdf.open(pdf)
    im = max(d[1].get_images(), key=lambda i: i[2] * i[3])
    return np.asarray(Image.open(io.BytesIO(d.extract_image(im[0])['image'])).convert('RGB'))


def terms(a):
    r, g, b = (a[..., i].reshape(-1).astype(np.float32) / 255 for i in range(3))
    return np.stack([np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, g * b, r * b], 1)


def painting(pdf, picture):
    P = bare(pdf)
    h, w = P.shape[:2]
    # pixel centres: x of the enlarged painting -> x of the PDF's
    half = np.array([[1 / UP, 0, 0.5 / UP - 0.5], [0, 1 / UP, 0.5 / UP - 0.5], [0, 0, 1]])
    old = cv2.warpAffine(np.asarray(Image.open(picture).convert('RGB')), (np.vstack([AFFINE, (0, 0, 1)]) @ half)[:2], (w * UP, h * UP),
                         flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    new = cv2.resize(P, (w * UP, h * UP), interpolation=cv2.INTER_CUBIC)
    a, b = cv2.GaussianBlur(new, (0, 0), 3), cv2.GaussianBlur(old, (0, 0), 3)
    keep = np.ones(a.shape[:2], bool)
    T = terms(a[::8, ::8])
    for _ in range(4):  # the picture's colours from the PDF's, on what is not printed over
        k = keep[::8, ::8].reshape(-1)
        fit = np.linalg.lstsq(T[k], b[::8, ::8].reshape(-1, 3)[k].astype(np.float32), rcond=None)[0]
        off = np.abs((terms(a) @ fit).reshape(a.shape) - b).max(2)
        keep = off < PRINT
    mask = cv2.dilate((~keep).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * GROW + 1,) * 2))
    soft = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2)[..., None]
    under = np.clip((terms(new) @ fit).reshape(new.shape), 0, 255)
    return np.clip(old * (1 - soft) + under * soft, 0, 255).round().astype(np.uint8), mask


if __name__ == '__main__':
    im, mask = painting(*sys.argv[1:3])
    print(f'{im.shape[1]} x {im.shape[0]} px, {100 * mask.mean():.1f}% under the overprint')
    Image.fromarray(im).save(sys.argv[3])
