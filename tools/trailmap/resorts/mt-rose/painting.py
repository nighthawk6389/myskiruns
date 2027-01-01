"""Mt. Rose's three map images. Each newest edition is a 1264 to 2000 px picture; each is drawn over the same vector painting as an
earlier PDF, whose page is rendered sharp and, where the newer edition differs, covered with the newer picture's own pixels.

    python3 tools/trailmap/resorts/mt-rose/painting.py work/mt-rose          # <panel>/map.png
    python3 tools/trailmap/resorts/mt-rose/painting.py work/mt-rose bare     # <panel>/bare.png: the painting alone, for the reading
"""
import os
import re
import sys

import cv2
import numpy as np
import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import resort  # noqa: E402

NEW = {'main': 'main_2025-26.webp', 'slide-bowl': 'slide_2023-24.webp', 'beginner': 'beginner_2025-26.jpg'}
# the newer picture's px on the page's points: (scale, x, y), SIFT and RANSAC, over 7000 matches each, median residual 0.08 to 0.22 pt
ON_PAGE = {'main': (1.67708, 0.06, 192.05), 'slide-bowl': (0.85908, -0.11, -0.08), 'beginner': (0.64796, -0.08, -0.08)}
# where the page's drawing operators turn from the painting to what is printed over it: the first of these after the painting's last
OVER = {'main': (b'1 1 1  SCN', 13842809), 'slide-bowl': (b'/Layer /MC11 BDC', 0), 'beginner': (b'0.004 0.651 0.311  SCN', 0)}
CHANGED = {'main': (30, 20), 'slide-bowl': (30, 14), 'beginner': (30, 20)}  # how far a blurred pixel has to be off, and one beside it


def page(folder, panel, bare=False):
    doc = pymupdf.open(os.path.join(folder, resort.PDF[panel]))
    if bare:
        xs = doc[0].get_contents()
        s = b'\n'.join(doc.xref_stream(x) for x in xs)
        s = s[:s.index(*OVER[panel])]
        depth = len(re.findall(rb'(?<![\w/])q(?=\s)', s)) - len(re.findall(rb'(?<![\w/])Q(?=\s)', s))
        marks = len(re.findall(rb'\bBDC\b', s)) - len(re.findall(rb'\bEMC\b', s))
        doc.update_stream(xs[0], s + b'\n' + b'EMC ' * marks + b'Q ' * depth)
        for x in xs[1:]:
            doc.update_stream(x, b' ')
    return doc


def render(doc, panel):
    z = resort.SCALES[panel]
    pm = doc[0].get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(resort.CLIPS[panel]), alpha=False)
    return np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, 3).copy()


def newer(folder, panel, shape):
    """The newer picture in the map image's px."""
    im = np.asarray(Image.open(os.path.join(folder, NEW[panel])).convert('RGB'))
    (s, x, y), z, clip = ON_PAGE[panel], resort.SCALES[panel], resort.CLIPS[panel]
    k = s * z  # px centres: the picture's (0, 0) is half a px in
    m = np.array([[k, 0, (x - clip[0]) * z + (k - 1) / 2], [0, k, (y - clip[1]) * z + (k - 1) / 2]])
    return cv2.warpAffine(im, m, (shape[1], shape[0]), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def changed(old, new, panel):
    """Where the two editions differ: 1 there, 0 elsewhere, softly between. A name moved a little is taken whole."""
    k = ON_PAGE[panel][0] * resort.SCALES[panel]
    blur = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), s)  # noqa: E731
    disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * round(r * k) + 1,) * 2)  # noqa: E731
    d = np.abs(blur(old, 1.6 * k) - blur(new, 1.6 * k)).max(2)
    near = cv2.morphologyEx((d > CHANGED[panel][1]).astype(np.uint8), cv2.MORPH_CLOSE, disc(5))
    _n, part = cv2.connectedComponents(near)
    sure = np.unique(part[d > CHANGED[panel][0]])
    m = np.isin(part, sure[sure > 0]).astype(np.uint8)
    return blur(cv2.dilate(m, disc(3)) * 255, k)[:, :, None] / 255


if __name__ == '__main__':
    W, bare = sys.argv[1], 'bare' in sys.argv[2:]
    for panel in resort.PDF:
        os.makedirs(os.path.join(W, panel), exist_ok=True)
        im = render(page(W, panel, bare), panel)
        if not bare:
            new = newer(W, panel, im.shape)
            m = changed(im, new, panel)
            im = np.clip(im * (1 - m) + new * m, 0, 255).astype(np.uint8)
            Image.fromarray((m[:, :, 0] * 255).astype(np.uint8)).save(os.path.join(W, panel, 'changed.png'))
        Image.fromarray(im).save(os.path.join(W, panel, 'bare.png' if bare else 'map.png'))
        print(panel, im.shape[1], im.shape[0], '' if bare else f'{100 * m.mean():.1f}% of the newer edition')
