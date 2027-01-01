"""Welch Village's drawn lines, letters and symbols, found by their inks on its two flat trail maps (tools/trailmap/ink_lines.py): a run's line,
its symbol and its name stand apart. The front map's lines are 3 px wide, so they are looked for on a copy twice the size; the Back Bowl's are 7.

    python3 tools/trailmap/resorts/welch-village/lines.py work/welch-village front --json work/welch-village/front/lines.json

Coordinates are in units of UNIT px of the copy, about the size of a PDF's point, which join_names.py and line_tiles.py expect.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

UNIT = 3
ZOOM = {'front': 2, 'back': 1}
# thin lines print in several shades of an ink in the front map's JPEG
INK = {'front': {'green': ((78, 166, 72), (66, 150, 64), (82, 156, 76), (92, 166, 88)), 'blue': ((72, 138, 200), (84, 144, 190), (92, 152, 202)),
                 'black': ((12, 10, 10),), 'orange': ((240, 108, 36), (238, 130, 60))},
       'back': {'blue': ((84, 154, 205),), 'black': ((8, 8, 8),)}}
# px of the picture where nothing is a run's: the code of conduct, the legend and the road; the Back Bowl's sign
BLANK = {'front': [(0, 656, 1500, 1000), (20, 70, 212, 258)], 'back': []}


def read(root, panel):
    """[(colour, line)], {colour: [a letter's middle]}, {colour: [a symbol's middle]} of a panel's picture."""
    A, z = np.asarray(Image.open(os.path.join(root, panel, 'map.png')).convert('RGB')), ZOOM[panel]
    A = cv2.resize(A, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC) if z > 1 else A
    L, letters, symbols = ink_lines.marks(A, INK[panel], UNIT, [[z * v for v in b] for b in BLANK[panel]])
    return [(c, p) for c in L for p in L[c]], letters, symbols


if __name__ == '__main__':
    lines, letters, symbols = read(*sys.argv[1:3])
    print({c: (sum(k == c for k, _p in lines), len(letters[c]), len(symbols[c])) for c in letters})
    json.dump(lines, open(sys.argv[sys.argv.index('--json') + 1], 'w'))
