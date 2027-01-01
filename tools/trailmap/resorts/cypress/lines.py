"""Cypress Mountain's drawn lines and printed letters, for names.py and prepare.py.

- Black Mountain: its PDF's strokes, one per line, in the rating's colour; the names over them are outlined letters in the same colour.
- Mount Strachan: a flat picture (painting.py), its lines found by their ink (tools/trailmap/ink_lines.py), and the orange areas of the
  terrain parks, each as the line down its middle (names.py reads them: a park's line lies between its area's sides).

    python3 tools/trailmap/resorts/cypress/lines.py work/cypress black    # black/lines.json, for tools/trailmap/line_tiles.py

Coordinates are in units: 2 pt of the PDF, 2.5 px of the picture. Both mountains are then some 1,000 units wide, and their letters
about the size of a PDF's, which join_names.py and line_tiles.py expect.
"""
import json
import math
import os
import sys

import numpy as np
import pymupdf
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402

PT, PX = 2, 2.5  # of the PDF, of the picture, per unit
STROKE = {'green': (0.16, 0.67, 0.16), 'blue': (0.04, 0.31, 0.55), 'black': (0, 0, 0)}
WIDTH = 3.66  # pt
INK = {'green': ((27, 167, 57),), 'blue': ((8, 76, 138),), 'black': ((3, 3, 5),)}


def colour(c):
    return next((k for k, v in STROKE.items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.02), None)


def stroke(d):
    """A stroked path's points, some 2 pt apart, in units."""
    out = []
    for it in d['items']:
        q = np.array([(p.x, p.y) for p in it[1:]])
        if it[0] == 'c':
            t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / 2)))[:, None]
            q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
        q = [tuple(p) for p in (q / PT).tolist()]
        assert not out or math.dist(out[-1], q[0]) < 0.1, 'a stroke in parts'
        out += q[1:] if out else q
    return out


def black(pdf, bottom):
    """([(colour, line)], {colour: [a letter's middle]}) of the PDF, above the legend."""
    L, letters = [], {k: [] for k in STROKE}
    for d in pymupdf.open(pdf)[0].get_drawings():
        r = d['rect']
        if r.y1 > bottom:
            continue
        if d['type'] == 's' and abs(d['width'] - WIDTH) < 0.05 and colour(d['color']):
            L.append((colour(d['color']), stroke(d)))
        elif d['type'] == 'f' and max(r.width, r.height) < 24:
            k = next((k for k, v in STROKE.items() if max(abs(a - b) for a, b in zip(d['fill'], v)) < 0.03), None)
            if k:
                letters[k].append(((r.x0 + r.x1) / 2 / PT, (r.y0 + r.y1) / 2 / PT))
    return L, letters


def strachan(png):
    """The same of the picture."""
    ink_lines.TRUE = 30  # the JPEG frays the greens on their pale bands
    L, letters, _symbols = ink_lines.marks(np.asarray(Image.open(png).convert('RGB')), INK, PX)
    return [(c, p) for c in L for p in L[c]], letters


def read(root, panel):
    if panel == 'black':
        return black(os.path.join(root, 'black.pdf'), 1307)
    return strachan(os.path.join(root, 'strachan', 'map.png'))


if __name__ == '__main__':
    lines, letters = read(*sys.argv[1:3])
    print({c: (sum(k == c for k, _p in lines), len(letters[c])) for c in INK})
    with open(os.path.join(*sys.argv[1:3], 'lines.json'), 'w') as f:
        json.dump(lines, f)
