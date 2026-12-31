"""Monarch Mountain's drawn lines, letters and symbols, found by their inks on its three flat trail maps (tools/trailmap/ink_lines.py):
a run's line, its symbol and its name stand apart. The lines are 2 to 3 px wide, so they are looked for on a copy twice the size.
The easiest way down from the Panorama chair is green arrows and no line: arrows() strings them together.

    python3 tools/trailmap/resorts/monarch/lines.py work/monarch front --json work/monarch/front/lines.json

Coordinates are in units of UNIT px of each picture, about the size of a PDF's point, which join_names.py and line_tiles.py expect.
"""
import json
import math
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

UNIT = 3  # px of the picture
ZOOM = 2
ARROWS = {'front': [(565.5, 75.1), (499.5, 84.7), (441.0, 87.5), (348.8, 148.7), (434.2, 178.7), (519.2, 293.2)]}  # where a row of them begins
ASIDE = [(286.4, 156.9), (290.0, 156.3)]  # two small ones of the way up to it from the Garfield chair
INK = {'green': ((2, 166, 80),), 'blue': ((2, 156, 220),), 'black': ((34, 31, 32),)}


def arrows(marks, starts):
    """The green marks a step apart (5.5 units, 11 past a skier's sign), from each start on, as lines."""
    left = [m for m in marks if min(math.dist(m, a) for a in ASIDE) > 1]
    rows = []
    for at in starts:
        row = [min(left, key=lambda m: math.dist(m, at))]
        while True:
            left.remove(row[-1])
            at = min(left, key=lambda m: math.dist(m, row[-1]))
            if math.dist(at, row[-1]) > 12:
                break
            row.append(at)
        rows.append(row)
    return rows


def read(root, panel):
    """[(colour, line)], {colour: [a letter's middle]}, {colour: [a symbol's middle]} of a panel's picture."""
    A = np.asarray(Image.open(os.path.join(root, panel + '.jpg')).convert('RGB'))
    A = cv2.resize(A, None, fx=ZOOM, fy=ZOOM, interpolation=cv2.INTER_CUBIC)
    L, letters, symbols = ink_lines.marks(A, INK, UNIT * ZOOM)
    found = [(c, p) for c in L for p in L[c]]
    return found + [('green', p) for p in arrows(symbols['green'] + letters['green'], ARROWS.get(panel, []))], letters, symbols


if __name__ == '__main__':
    lines, letters, symbols = read(*sys.argv[1:3])
    print({c: (sum(k == c for k, _p in lines), len(letters[c]), len(symbols[c])) for c in INK})
    json.dump(lines, open(sys.argv[sys.argv.index('--json') + 1], 'w'))
