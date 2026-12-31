"""Cannon Mountain's drawn lines, letters and symbols, found by their ink on the trail map image (every edition is one flattened
picture): a run's line, its symbol and its name stand apart, in one of three inks (INK), so each connected mark is one or the other.
A line is a thin mark at least SHORT px long; it is read by the middle of its stroke (raster_lines.py's skeleton).

    python3 tools/trailmap/resorts/cannon/lines.py work/cannon/painting.png --json work/cannon/lines.json

Coordinates are in units of UNIT px of the image, about the size of a PDF's point, which join_names.py and line_tiles.py expect.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from skimage.morphology import skeletonize

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../..')]
import raster_lines as RL  # noqa: E402

UNIT = 4  # px of the image
INK = {'green': ((10, 178, 150), (39, 153, 131)), 'blue': ((28, 72, 157), (40, 67, 119)), 'black': ((28, 28, 28),)}  # symbols, thin lines
NEAR, FAR = 32, 58  # colour distance from the ink: surely the ink, and its edge where that touches it
TRUE = 24  # the same, along the middle of a line
SHORT = 22  # px: the shortest line
KEY = (80, 225, 695, 1100)  # the legend's box, in px


def ink(A, colour):
    """The pixels of an ink with their blurred edges, small gaps closed."""
    d = np.min([np.abs(A.astype(np.int16) - c).max(axis=2) for c in INK[colour]], axis=0)
    if colour == 'black':  # not the trees' dark greens, nor the names' grey shadows
        grey = A.max(axis=2).astype(np.int16) - A.min(axis=2) < 26
        d = np.where(grey, d, 255)
    near, far = d < NEAR, d < FAR
    n, lab = cv2.connectedComponents(far.astype(np.uint8), connectivity=8)
    m = np.isin(lab, np.unique(lab[near & (lab > 0)]))
    m[KEY[1]:KEY[3], KEY[0]:KEY[2]] = False
    return cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)), d


def unhooked(p, end=10, body=14):
    """The line without a last turn aside at either end, where the skeleton runs into a tree that touches it."""
    for _ in range(2):
        p = p[::-1]
        for cut in range(3, end + 1):
            if len(p) < cut + body + 8:
                break
            a, b = np.subtract(p[0], p[cut]), np.subtract(p[cut], p[cut + body])
            if np.dot(a, b) < 0.5 * np.hypot(*a) * np.hypot(*b):
                p = p[cut:]
                break
    return p


def centred(p, off, reach=4):
    """The skeleton moved onto the middle of the ink across it, to a fraction of a pixel."""
    p = np.array(p, float)
    if len(p) < 12:
        return p + 0.5
    k = np.arange(len(p))
    a, b = p[np.minimum(k + 5, len(p) - 1)], p[np.maximum(k - 5, 0)]
    way = (a - b) / np.maximum(np.hypot(*(a - b).T), 1e-9)[:, None]
    across = np.c_[-way[:, 1], way[:, 0]]
    o = np.arange(-reach, reach + .1, .5)
    at = p[:, None] + across[:, None] * o[None, :, None]
    ink_at = cv2.remap(off.astype(np.float32), at[..., 0].astype(np.float32), at[..., 1].astype(np.float32), cv2.INTER_LINEAR)
    w = np.clip(90 - ink_at, 0, None)
    move = np.clip((w * o).sum(1) / np.maximum(w.sum(1), 1), -2, 2)
    move = np.convolve(np.pad(move, 6, mode='edge'), np.ones(13) / 13, mode='valid')
    return p + across * move[:, None] + 0.5  # and from a pixel's number to its middle


def marks(png):
    """({colour: [line, ...]}, {colour: [a letter's middle, ...]}, {colour: [a symbol's middle, ...]}), in units."""
    A = np.asarray(Image.open(png).convert('RGB'))
    lines, letters, symbols = {}, {}, {}
    for colour in INK:
        m, off = ink(A, colour)
        solid = cv2.dilate(cv2.erode(m, np.ones((9, 9), np.uint8)), np.ones((13, 13), np.uint8))  # a symbol, wherever a line meets it
        n, _lab, st, cen = cv2.connectedComponentsWithStats(solid, connectivity=8)
        symbols[colour] = [tuple(np.round(cen[i] / UNIT, 1).tolist()) for i in range(1, n) if st[i, 4] < 1500]
        m = m & (1 - solid)
        n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
        lines[colour], letters[colour] = [], []
        for i in range(1, n):
            x, y, w, h, area = st[i]
            if area < 25:
                continue
            c = np.pad((lab[y:y + h, x:x + w] == i), 2)
            sk = skeletonize(c)
            adj = RL.prune(RL.graph(sk), 9)
            found = []
            for ch in RL.through_pieces(*RL.edges(adj)):
                p = unhooked([(q[1] - 2 + x, q[0] - 2 + y) for q in ch])
                long = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
                if long >= 9:
                    found.append((long, p))
            reach = math.hypot(w, h)
            # a line: as dark as the ink along its middle (a tree's shadow is not), and straighter than a letter
            good = [p for long, p in found if long >= SHORT and np.median([off[b, a] for a, b in p]) < TRUE
                    and (long > 75 or reach > 75 or math.dist(p[0], p[-1]) > (0.6 if long > 30 else 0.88) * long)]
            if reach >= SHORT and good and (reach > 75 or len(found) == 1):
                lines[colour] += [[(round(a / UNIT, 2), round(b / UNIT, 2)) for a, b in RL.simplify(centred(p, off).tolist(), 0.4)] for p in good]
            if reach < (40 if good else 75) and off[y:y + h, x:x + w][lab[y:y + h, x:x + w] == i].min() < TRUE:
                letters[colour].append(tuple(np.round(cen[i] / UNIT, 1).tolist()))
    return lines, letters, symbols


if __name__ == '__main__':
    L, T, Y = marks(sys.argv[1])
    print({k: (len(L[k]), len(T[k]), len(Y[k])) for k in L})
    json.dump([[k, p] for k in L for p in L[k]], open(sys.argv[sys.argv.index('--json') + 1], 'w'))
