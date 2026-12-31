"""Cannon Mountain's drawn lines, letters and symbols, found by their ink on the trail map image (every edition is one flattened
picture): a run's line, its symbol and its name stand apart, in one of three inks (tools/trailmap/ink_lines.py).

    python3 tools/trailmap/resorts/cannon/lines.py work/cannon/painting.png --json work/cannon/lines.json

Coordinates are in units of UNIT px of the image, about the size of a PDF's point, which join_names.py and line_tiles.py expect.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

UNIT = 4  # px of the image
INK = {'green': ((10, 178, 150), (39, 153, 131)), 'blue': ((28, 72, 157), (40, 67, 119)), 'black': ((28, 28, 28),)}  # symbols, thin lines
KEY = (80, 225, 695, 1100)  # the legend's box, in px


def marks(png):
    return ink_lines.marks(np.asarray(Image.open(png).convert('RGB')), INK, UNIT, [KEY])


if __name__ == '__main__':
    L, T, Y = marks(sys.argv[1])
    print({k: (len(L[k]), len(T[k]), len(Y[k])) for k in L})
    json.dump([[k, p] for k in L for p in L[k]], open(sys.argv[sys.argv.index('--json') + 1], 'w'))
