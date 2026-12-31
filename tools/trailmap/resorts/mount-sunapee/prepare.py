"""Mount Sunapee: the map image and its runs' lines, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/mount-sunapee/prepare.py      # regen.sh runs it

- Image: this season's picture from the resort's image server, cut to the painting (resort.CLIP), without the columns of lifts, lodges and
  sponsors beside and below it.
- Lines: the map draws none for its runs, and prints its names over the slopes: a run's line is names.py's points down the middle of its
  slope, joined and smoothed (tools/trailmap/slope_trace.py, straight).

Writes in $MOUNT_SUNAPEE_WORK (default work/mount-sunapee): map.png, pieces.json (one line per line of names.py, with its run's name),
printed.json (a label for each run).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import names  # noqa: E402
import resort as R  # noqa: E402
from slope_trace import Slopes  # noqa: E402

W = os.path.abspath(os.environ.get('MOUNT_SUNAPEE_WORK', os.path.join(REPO, 'work/mount-sunapee')))


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        Image.open(os.path.join(W, 'scene7.png')).convert('RGB').crop(R.CLIP).save(out)
    return out


def reading(png):
    slopes = Slopes(png)
    for runs in names.READING.values():
        for nm, (rating, lines) in runs.items():
            yield nm, rating, [[[(x + R.CLIP[0], y + R.CLIP[1]) for x, y in slopes.trace(ln, straight=True)]] for ln in lines]


if __name__ == '__main__':
    join_names.pieces(list(reading(image())), [], lambda c: [], R.CLIP, R.SCALE, W,
                      "Mount Sunapee: the middles of its painted slopes, each with its run's name (prepare.py)", ink={'expert': 'black'})
