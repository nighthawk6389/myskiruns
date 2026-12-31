"""Sunlight Mountain Resort's drawn lines, letters and symbols, found by their ink on its trail map, one JPEG
(tools/trailmap/ink_lines.py). The key, the buildings and the roads at the foot of the map are left out.

    python3 tools/trailmap/resorts/sunlight/lines.py work/sunlight/map.png --json work/sunlight/lines.json

Coordinates are in units of UNIT px of the 3000 px image, about a PDF's points, which join_names.py and line_tiles.py expect.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

UNIT = 3  # px of the image
THIN = 0.7  # the lines are 8 px wide, ink_lines.py's 3 to 6: found on a copy this much smaller
INK = {'green': ((61, 180, 73),), 'blue': ((16, 116, 188),), 'black': ((0, 0, 0),), 'orange': ((246, 146, 30),)}
BLANK = [(2320, 1070, 3000, 1515), (0, 1290, 3000, 1515), (960, 1090, 1290, 1290)]  # px: the key, the roads, the condos


def marks(png):
    A = cv2.resize(np.asarray(Image.open(png).convert('RGB')), None, fx=THIN, fy=THIN, interpolation=cv2.INTER_AREA)
    return ink_lines.marks(A, INK, UNIT * THIN, [tuple(round(v * THIN) for v in box) for box in BLANK])


if __name__ == '__main__':
    L, T, Y = marks(sys.argv[1])
    print({k: (len(L[k]), len(T[k]), len(Y[k])) for k in L})
    json.dump([[k, p] for k in L for p in L[k]], open(sys.argv[sys.argv.index('--json') + 1], 'w'))
