"""Whitewater's drawn lines and name labels, found on its map images by their exact inks: every line and every label is printed in one
of three flat colours, unblurred. A label is a pill of its run's colour with white letters, laid on the run's line; a line is a thin mark
that runs from pill to pill and stops short of the chairs and of lines it passes under.

    python3 tools/trailmap/resorts/whitewater/lines.py raven work/whitewater /tmp/raven.json   # for line_tiles.py

Coordinates are in units of UNIT px of a panel's picture (PANELS), as join_names.py and line_tiles.py expect.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image
from skimage.morphology import skeletonize

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import raster_lines as RL  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
UNIT = 2
INKS = {'green': ((0, 164, 86), 8), 'blue': ((45, 165, 222), 9), 'black': ((2, 3, 4), 6)}  # colour, how far from it
# per panel: the file, the picture's box in it, the px of the file to one here (the Short Side map is drawn far larger), and how many
# times the other pictures' size its labels then are
PANELS = {'raven': ('map.png', (0, 1350, 2400, 2700), 1, 1), 'summit': ('map.png', (1200, 2700, 3600, 4050), 1, 1),
          'glory': ('map.png', (0, 4050, 2400, 5400), 1, 1), 'short-side': ('short.png', (81, 1587, 6591, 6585), 3, 2)}
PILL = 19  # px: thicker than any line, thinner than any label
CORE = 11  # px: from a label's edge to its middle strip, a little under half its width
SPECK, LETTER = 250, 400  # px: smaller marks are no label; smaller holes in one are its letters
DASH = 14  # px: the longest dash read as a label's own end
SHORT, TREE = 5, 22  # px: the shortest line beside a label, and the shortest anywhere else


def picture(folder, panel):
    file, box, _k, _big = PANELS[panel]
    return Image.open(os.path.join(folder, file)).convert('RGB').crop(box)


def marks(A, big=1):
    """([(colour, line)], [(colour, a label's middle line, end to end)]) in units."""
    lines, labels = [], []
    for colour, (rgb, far) in INKS.items():
        m = (np.abs(A.astype(int) - rgb).max(axis=2) <= far).astype(np.uint8)
        n, lab, st, _cen = cv2.connectedComponentsWithStats(m, connectivity=8)
        mark = np.isin(lab, [i for i in range(1, n) if st[i, 4] >= SPECK * big ** 2]).astype(np.uint8)  # not the photograph's own blacks
        n, lab, st, _cen = cv2.connectedComponentsWithStats(np.pad(1 - mark, 1, constant_values=1), connectivity=4)
        full = mark | np.isin(lab, [i for i in range(1, n) if st[i, 4] < LETTER * big ** 2])[1:-1, 1:-1].astype(np.uint8)  # its letters filled in
        solid = cv2.morphologyEx(full, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (PILL * big,) * 2))
        # labels touch side by side: each one's middle strip stands alone
        core = (cv2.distanceTransform(np.pad(solid, 1), cv2.DIST_L2, 5)[1:-1, 1:-1] > CORE * big).astype(np.uint8)
        n, lab, st, _cen = cv2.connectedComponentsWithStats(core, connectivity=8)
        own = []
        for i in range(1, n):
            if st[i, 4] < 12:
                continue
            ys, xs = np.nonzero(lab == i)
            c, way = np.array([xs.mean(), ys.mean()]), np.linalg.eigh(np.cov(np.stack([xs, ys])))[1][:, 1]
            t = (np.stack([xs, ys], 1) - c) @ way
            own.append([tuple(np.round((c + way * v + 0.5) / UNIT, 1).tolist()) for v in (t.min() - CORE * big, t.max() + CORE * big)])
        whole = m
        m = m & (1 - cv2.dilate(solid, np.ones((5, 5), np.uint8)))
        n, lab, st, _cen = cv2.connectedComponentsWithStats(m, connectivity=8)
        for i in range(1, n):
            x, y, w, h, area = st[i]
            if area < 12:
                continue
            c = np.pad(lab[y:y + h, x:x + w] == i, 2)
            sk = skeletonize(cv2.morphologyEx(c.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)))
            adj = RL.prune(RL.graph(sk), 6)
            found = [[(q[1] - 2 + x + 0.5, q[0] - 2 + y + 0.5) for q in ch] for ch in RL.through_pieces(*RL.edges(adj))]
            long = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p in found]
            if area > 7 * sum(long) + 30:  # a patch of shadow
                continue
            for p, size in zip(found, long):
                by = min((math.dist(e, np.multiply(f, UNIT)) for e in (p[0], p[-1]) for t in own for f in t), default=99)
                if size >= (SHORT if by < 28 * big else TREE):
                    lines.append((colour, [(round(a / UNIT, 2), round(b / UNIT, 2)) for a, b in RL.simplify(p, 0.6)]))
        ends = [np.multiply(e, UNIT) for c, p in lines if c == colour for e in (p[0], p[-1])]
        for a, b in own:  # and the dash that some labels have at an end, too short to be found by itself
            labels.append((colour, [dashed(whole, b, a, ends)[1], dashed(whole, a, b, ends)[1]]))
    return lines, labels


def dashed(m, a, b, ends):
    """The label's middle line from a to b, on along the dash that follows it where no line does."""
    p, q = np.multiply(a, UNIT) - 0.5, np.multiply(b, UNIT) - 0.5
    if min((np.hypot(*(e - q)) for e in ends), default=99) < DASH:
        return [a, b]
    way = (q - p) / np.hypot(*(q - p))
    last, t = q, 0
    while t < DASH:
        t += 1
        x, y = np.round(q + way * t).astype(int)
        ys, xs = np.nonzero(m[max(y - 2, 0):y + 3, max(x - 2, 0):x + 3])
        if not len(xs):
            break
        last = np.array([xs.mean() + max(x - 2, 0), ys.mean() + max(y - 2, 0)])
    return [a, tuple(np.round((last + 0.5) / UNIT, 1).tolist())]


def read(folder, panel):
    _file, _box, k, big = PANELS[panel]
    return marks(np.asarray(picture(folder, panel))[k // 2::k, k // 2::k], big)  # one pixel in k: the inks stay exact


if __name__ == '__main__':
    L, T = read(sys.argv[2], sys.argv[1])
    print(sys.argv[1], len(L), 'lines', len(T), 'labels')
    json.dump(L + T, open(sys.argv[3], 'w'))
