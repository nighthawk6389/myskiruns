"""Mt. Rose: its three map images and their runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Images: each PDF's page with its newer edition's changes (painting.py).
- Lines: that PDF's strokes (lines.py), picked as names.py says and joined through the printed names (tools/trailmap/join_names.py); where the
  map only names a run, points read down the middle of its slope, joined and smoothed (tools/trailmap/slope_trace.py, straight).

Writes, per panel, in $MT_ROSE_WORK/<panel> (default work/mt-rose/<panel>): map.png, pieces.json (one line per line of names.py, with its run's
name), printed.json (a label where each name is printed).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import lines as drawn  # noqa: E402
import names  # noqa: E402
import resort  # noqa: E402
from slope_trace import Slopes  # noqa: E402

W = os.path.abspath(os.environ.get('MT_ROSE_WORK', os.path.join(REPO, 'work/mt-rose')))


def smoothed(slopes, points, box, scale):
    """Points read down a slope (pt), as slope_trace.py's smoothed line through them."""
    px = [((x - box[0]) * scale, (y - box[1]) * scale) for x, y in points]
    return [(x / scale + box[0], y / scale + box[1]) for x, y in slopes.trace(px, straight=True)]


def panel(name):
    box, scale, folder = resort.CLIPS[name], resort.SCALES[name], os.path.join(W, name)
    L, slopes = drawn.lines(W, name), Slopes(os.path.join(folder, 'map.png'))
    used = sum(not isinstance(v, list) for _n, _r, ls in names.READING[name] for line in ls for v in line)
    assert used + names.UNNAMED.get(name, 0) == len(L), f'{name}: {len(L)} drawn lines, {used} read'
    runs = [(nm, rating, [[smoothed(slopes, line[0], box, scale)] if isinstance(line[0], list) and len(line[0]) > 1 else line for line in ls])
            for nm, rating, ls in names.READING[name]]
    join_names.pieces(runs, L, lambda k: [], box, scale, folder,
                      f"Mt. Rose, {name}: its PDF's drawn lines and the middles of the slopes it only names (prepare.py)", ink={'expert': 'black'})


if __name__ == '__main__':
    if os.environ.get('IMAGES') or not all(os.path.exists(os.path.join(W, p, 'map.png')) for p in resort.CLIPS):
        subprocess.run([sys.executable, os.path.join(HERE, 'painting.py'), W], check=True)
    for p in resort.CLIPS:
        panel(p)
