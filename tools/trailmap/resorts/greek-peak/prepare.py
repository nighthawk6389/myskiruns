"""Greek Peak: the map image and its runs' lines, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/greek-peak/prepare.py      # regen.sh runs it

- Image: the resort's winter map PNG, cut to the mountain; its sky is transparent, and is taken from the full page's PNG, the same drawing
  px for px with the key, the roads and the lake below it.
- Lines: the map draws none for its runs: they are names.py's points, read down the middle of each painted slope, joined and smoothed
  (tools/trailmap/slope_trace.py), or, for the winding paths of the glades, a curve through them: smoothing would cut their turns.

Writes in $GREEK_PEAK_WORK (default work/greek-peak): map.png, pieces.json (one line per line of names.py, with its run's name),
printed.json (a label for each run).
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import names  # noqa: E402
import resort as R  # noqa: E402
from pdf_outline_lines import simplify  # noqa: E402
from slope_trace import Slopes  # noqa: E402

W = os.path.abspath(os.environ.get('GREEK_PEAK_WORK', os.path.join(REPO, 'work/greek-peak')))


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        top, page = (Image.open(os.path.join(W, f)).convert('RGBA') for f in ('GPwintertrailmap26-27.png', 'GPwintertrailmap26-27_full.png'))
        assert top.size == R.IMAGE, top.size
        Image.alpha_composite(page.crop((0, 0, *R.IMAGE)), top).convert('RGB').save(out)
    return out


def curve(points):
    """A centripetal Catmull-Rom curve through the points."""
    p = np.array(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = [tuple(p[1])]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t1 = np.hypot(*(b - a)) ** 0.5
        t2 = t1 + np.hypot(*(c - b)) ** 0.5
        t3 = t2 + np.hypot(*(d - c)) ** 0.5
        for t in np.linspace(t1, t2, 9)[1:]:
            a1, a2, a3 = a + (b - a) * t / t1, b + (c - b) * (t - t1) / (t2 - t1), c + (d - c) * (t - t2) / (t3 - t2)
            b1, b2 = a1 + (a2 - a1) * t / t2, a2 + (a3 - a2) * (t - t1) / (t3 - t1)
            out.append(tuple(b1 + (b2 - b1) * (t - t1) / (t2 - t1)))
    return [(round(float(x), 1), round(float(y), 1)) for x, y in simplify(out, 0.25)]


def reading(png):
    """names.py's runs: (name, rating, lines), the lines in the image's px."""
    slopes = Slopes(png)
    for runs in names.READING.values():
        for nm, (rating, lines) in runs.items():
            yield nm, rating, [[curve(pts) if how == 'curve' else [(float(x), float(y)) for x, y in slopes.trace(pts, straight=True)]]
                               for how, pts in lines]


if __name__ == '__main__':
    join_names.pieces(list(reading(image())), [], lambda c: [], R.CLIP, R.SCALE, W,
                      "Greek Peak: the middles of its painted slopes, each with its run's name (prepare.py)", ink={'expert': 'black'})
