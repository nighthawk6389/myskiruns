"""Powderhorn: the map image and its runs' lines and printed names, for tools/trailmap/pdf_resort.py.

- Image: the 2022-23 PDF's page, last season's sharper copy of the same painting under it (painting.py).
- Lines: that PDF's strokes (lines.py), picked as names.py says and joined through the printed names
  (tools/trailmap/join_names.py).

Writes in $POWDERHORN_WORK (default work/powderhorn): map.png, pieces.json (one line per line of names.py, with its run's
name), printed.json (a label where each name is printed).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
sys.path[:0] = [HERE, T]
import join_names  # noqa: E402
import lines as drawn  # noqa: E402
import names  # noqa: E402
import painting  # noqa: E402
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('POWDERHORN_WORK', os.path.join(REPO, 'work/powderhorn')))


def image(pdf, png):
    subprocess.run([sys.executable, os.path.join(HERE, 'painting.py'), W], check=True)
    subprocess.run([sys.executable, f'{T}/matte_pdf_layer.py', '--pdf', pdf, '--out', png, '--scale', str(resort.SCALE),
                    '--replace', f'{painting.XREF}={os.path.join(W, "painting.png")}'], check=True)


if __name__ == '__main__':
    png, pdf = os.path.join(W, 'map.png'), os.path.join(W, 'map_2022-23.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(pdf, png)
    L, letters = drawn.lines(pdf), drawn.letters(pdf)
    read = [(nm, *v) for area in names.READING.values() for nm, v in area.items()]
    assert len(L) == sum(len(line) for _n, _r, ls in read for line in ls), 'a drawn line no run is read for'
    join_names.pieces(read, L, lambda k: letters[k], resort.CLIP, resort.SCALE, W,
                      "Powderhorn: the 2022-23 PDF's drawn lines, joined through their printed names (prepare.py)",
                      ink={'expert': 'black'})
