"""Red Lodge Mountain's drawn lines, letters and symbols, found by their ink on its flat trail map (tools/trailmap/ink_lines.py). The
boundary's yellow dashes and their black rims are painted out first; the key and the notices are left out.

    python3 tools/trailmap/resorts/red-lodge/lines.py work/red-lodge/painting.png --json work/red-lodge/lines.json

Coordinates are in units of UNIT px of the 5850 px page, about its PDF's points, which join_names.py and line_tiles.py expect.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

UNIT = 4  # px of the page
INK = {'green': ((0, 159, 75),), 'blue': ((22, 137, 202),), 'black': ((33, 30, 31), (0, 0, 0))}  # Headwaters' two lines are pure black
KEY = (4980, 280, 5740, 1710)  # px: the map key
BLANK = [(0, 0, 1760, 2850), (5776, 0, 5850, 2850), (2920, 2558, 5850, 2850), KEY]  # the facts at the left, the frame, the notices


def marks(png):
    A = np.asarray(Image.open(png).convert('RGB')).copy()
    a = A.astype(int)
    yellow = (a[..., 0] > 225) & (a[..., 1] > 190) & (a[..., 2] < 80)
    A[cv2.dilate(yellow.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0] = 255
    return ink_lines.marks(A, INK, UNIT, BLANK)


if __name__ == '__main__':
    L, T, Y = marks(sys.argv[1])
    print({k: (len(L[k]), len(T[k]), len(Y[k])) for k in L})
    json.dump([[k, p] for k in L for p in L[k]], open(sys.argv[sys.argv.index('--json') + 1], 'w'))
