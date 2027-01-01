"""Sunrise Park's drawn lines and letters, found by their ink on its trail map, one flat picture: a run's line, its symbol and its name stand
apart, in one of three inks (tools/trailmap/ink_lines.py). The key and the logo are left out.

    python3 tools/trailmap/resorts/sunrise-park/lines.py work/sunrise-park/map.jpg --json work/sunrise-park/lines.json

No name is green or blue, so those two inks' lines are looked for down to short ones; a black one that short could be a letter. What is
shorter still, between a symbol and a name or a junction, is read off the map (STUBS). Coordinates are in units of UNIT px of the image, about the size of a
PDF's point, which join_names.py and line_tiles.py expect.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

UNIT = 2.5  # px of the image
INK = {'green': ((2, 164, 78),), 'blue': ((10, 152, 219),), 'black': ((35, 31, 32), (10, 8, 8))}  # black: the symbols' and the lines'
STUB = 9  # px: the shortest green or blue line
BLANK = [(1655, 935, 2470, 1406), (0, 0, 720, 370)]  # px: the key, the logo
STUBS = [  # short lines beside a symbol or a name, and three that run into each other: read off zoomed crops
    ('green', [(377.2, 279), (379.3, 281.5)]), ('green', [(404, 291.9), (407.5, 291.9), (410.4, 292.3)]), ('black', [(482.7, 165.4), (479.8, 167.2)]),
    ('black', [(452, 187.6), (449.5, 189.9)]), ('blue', [(382.3, 237.1), (376.9, 238.6)]), ('blue', [(488.5, 267.3), (488.5, 272.6)]),
    ('blue', [(403.6, 332.6), (401.9, 338.4)]), ('blue', [(483.3, 187.4), (476.8, 192.2)]), ('black', [(680.8, 176.4), (677.4, 178.7)]),
    ('black', [(637.4, 206.5), (632.2, 207)]), ('blue', [(708.6, 69.5), (706.5, 76.3)]), ('blue', [(648.5, 104.5), (650.9, 109.2)]),
    ('black', [(654.3, 78.6), (652.7, 80.1)]), ('green', [(640.6, 169.2), (638.1, 170.3)]), ('blue', [(758.9, 115.6), (758.4, 119.5)]),
    ('blue', [(736, 134.6), (735.4, 136.6), (734.4, 138)]), ('blue', [(657.3, 68.6), (657.9, 71.9)]), ('blue', [(582.8, 250.9), (587.9, 256.6)]),
    ('blue', [(823.7, 112.9), (818.3, 115.3)]), ('black', [(761.4, 169.6), (755.4, 175)]), ('black', [(777.5, 172.5), (773, 174.6)]),
    ('black', [(749.6, 201), (736.4, 205.7), (726.8, 209.6), (720.7, 213.6)]), ('black', [(779.6, 183), (774.9, 186.6)]),
    ('black', [(759.1, 198.6), (753.6, 201.4), (743.6, 205), (732.9, 207.9), (726.8, 211.1), (722.1, 213.9)]),
    ('black', [(775.9, 199.1), (768.2, 201.4)]), ('black', [(748, 207.6), (738.6, 209.3), (727.9, 212.1), (720, 214.6)]),
]


def letters(A):
    """The middles of the names' letters: black marks of a letter's size in the white of a name's band, as a tree is not."""
    m, white = (A.max(2) < 110).astype(np.uint8), A.min(2) > 185
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, connectivity=4)
    out = []
    for i in range(1, n):
        x, y, w, h, area = st[i]
        if 18 < area < 400 and 7 < max(w, h) < 40:
            box = np.s_[max(0, y - 2):y + h + 2, max(0, x - 2):x + w + 2]
            mark = lab[box] == i
            inner, outer = (cv2.dilate(mark.astype(np.uint8), np.ones((k, k), np.uint8)).astype(bool) for k in (3, 5))
            if white[box][outer & ~inner].mean() > 0.5:
                out.append(tuple(np.round((cen[i] + 0.5) / UNIT, 1).tolist()))
    return out


def marks(jpg):
    """{colour: [line, ...]}, [a letter's middle, ...]"""
    A = np.asarray(Image.open(jpg).convert('RGB')).copy()
    for x0, y0, x1, y1 in BLANK:
        A[y0:y1, x0:x1] = 255
    lines, short = ink_lines.marks(A, {'black': INK['black']}, UNIT)[0], ink_lines.SHORT
    ink_lines.SHORT = STUB
    lines = {**ink_lines.marks(A, {k: INK[k] for k in ('green', 'blue')}, UNIT)[0], **lines}
    ink_lines.SHORT = short
    for colour, p in STUBS:
        lines[colour].append(p)
    return lines, letters(A)


if __name__ == '__main__':
    L, T = marks(sys.argv[1])
    print({k: len(L[k]) for k in L}, len(T), 'letters')
    json.dump([[k, p] for k in L for p in L[k]], open(sys.argv[sys.argv.index('--json') + 1], 'w'))
