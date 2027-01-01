"""Belleayre's map image: the sharper copy of its picture in the 2024-26 PDF (4,757 px wide) with what this season's map changed laid over it from the
December 2026 PDF's own copy (2,283 px).

The two are one drawing, pixel on pixel (found by editions_diff.py's registration: within a tenth of a pixel). CHANGED has the places that differ,
in px of this season's picture; inside each only the pixels that changed are taken, in the older copy's colours (this season's are a printer's four
inks): Deer Run now ends above the skier bridge and Lower Deer Run begins at the Hawk Quad; Iroquois and Lower Deer Run meet; Lower Onteora is blue,
not black; Lower Algonquin runs beside the Overlook Quad, not under it; Cayuga is cut short at Dot Nebel; Area 15's name is blue; the Running Bear
carpet is gone; the legend and a charging station.
"""
import os
import sys

import cv2
import numpy as np
import pymupdf

CHANGED = [(1795, 480, 2040, 712), (1548, 810, 1672, 1000), (1086, 286, 1172, 522), (1176, 262, 1288, 502), (1520, 228, 1758, 286),
           (1135, 716, 1172, 800), (1532, 1044, 1618, 1110), (1776, 1058, 1824, 1104), (0, 792, 510, 1380)]
WHOLE = [(0, 795, 506, 1378)]  # the legend: all of it, or its old letters would show between the new ones


def picture(pdf):
    """The page's widest picture, in RGB."""
    doc = pymupdf.open(pdf)
    xref = max(doc[0].get_image_info(xrefs=True), key=lambda i: i['width'] * (i['xref'] > 0))['xref']
    p = pymupdf.Pixmap(doc, xref)
    if p.colorspace.n != 3:
        p = pymupdf.Pixmap(pymupdf.csRGB, p)
    return np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width, 3)


def terms(rgb):
    """A colour's terms for the fit below: itself, its squares and products."""
    r, g, b = (rgb.reshape(-1, 3).astype(np.float32) / 255).T
    return np.c_[np.ones_like(r), r, g, b, r * r, g * g, b * b, r * g, g * b, r * b]


def compose(now_pdf, older_pdf):
    sharp, now = picture(older_pdf), picture(now_pdf)
    (h, w), (H, W) = now.shape[:2], sharp.shape[:2]
    small = cv2.resize(sharp, (w, h), interpolation=cv2.INTER_AREA)
    far = cv2.GaussianBlur(np.abs(now.astype(np.float32) - small).max(2), (0, 0), 2)
    same = far.ravel() < 12
    fit = np.linalg.lstsq(terms(now)[same][::7], small.reshape(-1, 3)[same][::7].astype(np.float32), rcond=None)[0]
    now = np.clip(terms(now) @ fit, 0, 255).reshape(h, w, 3).astype(np.float32)
    far = cv2.GaussianBlur(np.abs(now - small).max(2), (0, 0), 1.5)
    mask = np.zeros((h, w), np.uint8)
    for x0, y0, x1, y1 in CHANGED:
        mask[y0:y1, x0:x1] = far[y0:y1, x0:x1] > 14
    mask = cv2.dilate(cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), np.ones((7, 7), np.uint8))
    for x0, y0, x1, y1 in WHOLE:
        mask[y0:y1, x0:x1] = 1
    k = np.clip(cv2.GaussianBlur(cv2.resize(mask.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), (0, 0), 2), 0, 1)[..., None]
    new = np.clip(cv2.resize(now, (W, H), interpolation=cv2.INTER_CUBIC), 0, 255)
    return np.round(sharp * (1 - k) + new * k).astype(np.uint8)


if __name__ == '__main__':
    folder = sys.argv[1]
    im = compose(os.path.join(folder, 'map.pdf'), os.path.join(folder, 'older.pdf'))
    cv2.imwrite(os.path.join(folder, 'whole.png'), im[..., ::-1])
    print(im.shape[1], im.shape[0])
