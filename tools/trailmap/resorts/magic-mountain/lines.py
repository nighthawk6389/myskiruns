"""Magic Mountain's drawn lines and name tags, found on its map picture by their inks. Every run has a thin line in its rating's colour and a tag laid
on it: a white box with pointed ends, outlined in the same colour, with the symbol and the name in it. A line runs from tag to tag.

    python3 tools/trailmap/resorts/magic-mountain/lines.py work/magic-mountain   # lines.json there, for line_tiles.py

Coordinates are in units of UNIT px of the picture, as join_names.py and line_tiles.py expect.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
import pymupdf
from skimage.morphology import skeletonize

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import raster_lines as RL  # noqa: E402

UNIT = 3
# a colour and how far from it, in the picture's JPEG; the black of the lines is darker than any tree
INKS = {'green': ((58, 182, 106), 46), 'blue': ((0, 164, 236), 50), 'black': ((12, 12, 14), 34)}
WHITE = 250  # a tag's inside; the snow is bluer
TAG = (1500, 9000)  # px: a tag's area
WIDE = (18, 44)  # px: across
SHORT, TREE = 14, 60  # px: the shortest line, and the shortest black one that starts at no tag (the rest are trees)
TIP = 16  # px: from a tag's tip to its line
THICK = 5.2  # px: a line's greatest mean width; trees are thicker


def picture(folder):
    d = pymupdf.open(os.path.join(folder, 'map.pdf'))
    (x,) = {i[0] for i in d[0].get_images()}
    p = pymupdf.Pixmap(d, x)
    return np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width, p.n)[:, :, :3]


def near(A, ink):
    rgb, far = ink
    return (np.abs(A.astype(int) - rgb).max(axis=2) <= far).astype(np.uint8)


def tags(A, inks):
    """([(colour, a tag's middle line, tip to tip)], a mask of the tags with their outlines)."""
    white = (A.min(axis=2) >= WHITE).astype(np.uint8)
    n, lab, st, _c = cv2.connectedComponentsWithStats(white, connectivity=4)
    out, mask = [], np.zeros(A.shape[:2], np.uint8)
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if area < 500 or max(w, h) > 260:
            continue
        cs, _h = cv2.findContours((lab[y:y + h, x:x + w] == i).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        c = max(cs, key=cv2.contourArea)
        (cx, cy), (p, q), _a = cv2.minAreaRect(c)
        full = cv2.contourArea(c)
        if not (TAG[0] <= full <= TAG[1] and WIDE[0] <= min(p, q) <= WIDE[1] and full > 0.72 * p * q):
            continue
        one = np.zeros(mask.shape, np.uint8)
        cv2.drawContours(one, [c + (x, y)], -1, 1, -1)
        ring = cv2.dilate(one, np.ones((9, 9), np.uint8)) & (1 - one)
        votes = {k: int((m & ring).sum()) for k, m in inks.items()}
        colour = max(votes, key=votes.get)
        if votes[colour] < 0.2 * ring.sum():
            continue
        mask |= cv2.dilate(one, np.ones((13, 13), np.uint8))
        ys, xs = np.nonzero(one)
        m, way = np.array([xs.mean(), ys.mean()]), np.linalg.eigh(np.cov(np.stack([xs, ys])))[1][:, 1]
        t = (np.stack([xs, ys], 1) - m) @ way
        out.append((colour, [tuple(np.round((m + way * v + 0.5) / UNIT, 1).tolist()) for v in (t.min(), t.max())]))
    return out, mask


def marks(A):
    inks = {k: near(A, v) for k, v in INKS.items()}
    labels, mask = tags(A, inks)
    lines = []
    for colour, m in inks.items():
        m = m & (1 - mask)
        n, lab, st, _c = cv2.connectedComponentsWithStats(m, connectivity=8)
        for i in range(1, n):
            x, y, w, h, area = st[i]
            if max(w, h) < SHORT:
                continue
            c = np.pad(lab[y:y + h, x:x + w] == i, 2)
            sk = skeletonize(cv2.morphologyEx(c.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)))
            adj = RL.prune(RL.graph(sk), 8)
            found = [[(q[1] - 2 + x + 0.5, q[0] - 2 + y + 0.5) for q in ch] for ch in RL.through_pieces(*RL.edges(adj))]
            long = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p in found]
            if not long or area > THICK * sum(long) + 20:
                continue
            for p, size in zip(found, long):
                by = min(math.dist(e, np.multiply(t, UNIT)) for e in (p[0], p[-1]) for k, tip in labels if k == colour for t in tip)
                if size >= (SHORT if colour != 'black' or by < TIP else TREE):
                    lines.append((colour, [(round(a / UNIT, 2), round(b / UNIT, 2)) for a, b in RL.simplify(p, 0.6)]))
    return lines, labels


def read(folder):
    return marks(picture(folder))


if __name__ == '__main__':
    L, T = read(sys.argv[1])
    print(len(L), 'lines', len(T), 'tags')
    json.dump(L + T, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
