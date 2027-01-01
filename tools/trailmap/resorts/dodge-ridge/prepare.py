"""Dodge Ridge: the map image and its runs' lines, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/dodge-ridge/prepare.py      # regen.sh runs it

- Image: this season's map in the detail of its 2023 copy (painting.py), without the key at its right.
- Lines: the map draws none for its runs, and prints its names over the slopes: a run's line is names.py's points down the middle of its
  slope, joined and smoothed (tools/trailmap/slope_trace.py, straight).

Writes in $DODGE_RIDGE_WORK (default work/dodge-ridge): map.png, pieces.json (one line per line of names.py, with its run's name),
printed.json (a label for each run).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import names  # noqa: E402
import painting  # noqa: E402
import resort as R  # noqa: E402
from slope_trace import Slopes  # noqa: E402

W = os.path.abspath(os.environ.get('DODGE_RIDGE_WORK', os.path.join(REPO, 'work/dodge-ridge')))


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        im = painting.compose(os.path.join(W, 'map_now.jpg'), os.path.join(W, 'map_2023.jpg'))
        assert im.size == R.IMAGE, im.size
        im.save(out)
    return out


def reading(png):
    slopes = Slopes(png)
    for runs in names.READING.values():
        for nm, (rating, lines) in runs.items():
            yield nm, rating, [[slopes.trace(ln, straight=True)] for ln in lines]


if __name__ == '__main__':
    join_names.pieces(list(reading(image())), [], lambda c: [], R.CLIP, R.SCALE, W,
                      "Dodge Ridge: the middles of its painted slopes, each with its run's name (prepare.py)", ink={'expert': 'black'})
