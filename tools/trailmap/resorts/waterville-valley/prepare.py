"""Waterville Valley: the map image and its runs' lines, for tools/trailmap/pdf_resort.py.

    python3 tools/trailmap/resorts/waterville-valley/prepare.py      # regen.sh runs it

- Image: painting.py's picture, put together from three editions of the map, cut to resort.CLIP and reduced to resort.IMAGE.
- Lines: the map draws none for its runs, and prints its names over the slopes: a run's line is names.py's points down the middle of its
  slope, joined and smoothed (tools/trailmap/slope_trace.py, straight).

Writes in $WATERVILLE_WORK (default work/waterville-valley): whole.png, map.png, pieces.json (one line per line of names.py, with its
run's name), printed.json (a label for each run).
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import names  # noqa: E402
import painting  # noqa: E402
import resort as R  # noqa: E402
from slope_trace import Slopes  # noqa: E402

Image.MAX_IMAGE_PIXELS = None
W = os.path.abspath(os.environ.get('WATERVILLE_WORK', os.path.join(REPO, 'work/waterville-valley')))


def image():
    out = os.path.join(W, 'map.png')
    if not os.path.exists(out) or os.environ.get('IMAGES'):
        whole = Image.fromarray(painting.compose(W)[..., ::-1])
        whole.save(os.path.join(W, 'whole.png'), compress_level=1)
        whole.crop(tuple(v * painting.K for v in R.CLIP)).resize(R.IMAGE, Image.LANCZOS).save(out)
    return out


def reading(png):
    slopes = Slopes(png)
    for runs in names.READING.values():
        for nm, (rating, lines) in runs.items():
            yield nm, rating, [ln if join_names.is_marker(ln) else [[tuple(p) for p in slopes.trace(ln, straight=True)]] for ln in lines]


if __name__ == '__main__':
    join_names.pieces(list(reading(image())), [], lambda c: [], R.CLIP, R.SCALE, W,
                      "Waterville Valley: the middles of its painted slopes, each with its run's name (prepare.py)", ink={'expert': 'black'})
