"""Mont Orford: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the 2021-22 PDF's page with this season's changes (painting.py).
- Lines: that PDF's strokes (lines.py), picked as names.py says and joined through the printed names
  (tools/trailmap/join_names.py).

Writes in $MONT_ORFORD_WORK (default work/mont-orford): map.png, pieces.json (one line per line of names.py, with its run's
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

W = os.path.abspath(os.environ.get('MONT_ORFORD_WORK', os.path.join(REPO, 'work/mont-orford')))

if __name__ == '__main__':
    if not os.path.exists(os.path.join(W, 'map.png')) or os.environ.get('IMAGES'):
        subprocess.run([sys.executable, os.path.join(HERE, 'painting.py'), W], check=True)
    pdf = os.path.join(W, 'map_2021-22.pdf')
    L, letters = drawn.lines(pdf), drawn.letters(pdf)
    read = [(nm, rating, ls) for runs in names.READING.values() for nm, (_no, rating, ls) in runs.items()]
    parts = [v for _n, _r, ls in read for line in ls for v in line if not isinstance(v, list)]
    assert len(L) == len(parts), f'{len(L)} drawn lines, {len(parts)} read'
    join_names.pieces(read, L, lambda k: letters, resort.CLIP, resort.SCALE, W,
                      "Mont Orford: the 2021-22 PDF's drawn lines, joined through their printed names (prepare.py)",
                      ink={'expert': 'black'})
