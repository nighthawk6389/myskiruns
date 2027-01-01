"""Donner Ski Ranch: the map image and its runs' lines and printed numbers, for tools/trailmap/pdf_resort.py.

- Image: the page's painting, without the key below it.
- Lines: the PDF's outlined strokes (lines.py), picked as names.py says (tools/trailmap/join_names.py). They lie whole under the numbers.
- Checks, which stop the build: every name and its colour as the page's key has them (but names.MISPRINT and KEY_COLOUR), every number printed
  on the map, in its rating's colour, on its own run's line.

Writes in $DONNER_SKI_RANCH_WORK (default work/donner-ski-ranch): map.png, pieces.json (one line per line of names.py, with its run's name),
printed.json (a label where each number is printed).
"""
import json
import os
import re
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
sys.path[:0] = [HERE, os.path.join(REPO, 'tools/trailmap')]
import join_names  # noqa: E402
import lines as drawn  # noqa: E402
import names  # noqa: E402
import resort  # noqa: E402

W = os.path.abspath(os.environ.get('DONNER_SKI_RANCH_WORK', os.path.join(REPO, 'work/donner-ski-ranch')))
X0, Y0, X1, Y1 = resort.CLIP


def image(pdf, png):
    z, size = 2 * resort.SCALE, (round((X1 - X0) * resort.SCALE), round((Y1 - Y0) * resort.SCALE))
    p = pymupdf.open(pdf)[0].get_pixmap(matrix=pymupdf.Matrix(z, z), clip=pymupdf.Rect(*resort.CLIP))
    Image.frombytes('RGB', (p.width, p.height), p.samples).resize(size, Image.LANCZOS).save(png)


def ink(c):
    """A symbol's or the key's text's colour: its strongest part, black where none stands out."""
    r, g, b = c
    return 'black' if max(c) < 0.3 else max((r, 'red'), (g, 'green'), (b, 'blue'))[1]


def key(page):
    """The key below the painting: number -> (name, colour)."""
    out = {}
    for b in page.get_text('dict', clip=pymupdf.Rect(0, Y1, 720, 720))['blocks']:
        for ln in b.get('lines', []):
            m = re.fullmatch(r'(\d+)\. (.+?)\s*', ''.join(s['text'] for s in ln['spans']).replace('\u2019', "'"))
            if m:
                out[int(m[1])] = (m[2], ink([(ln['spans'][0]['color'] >> k & 255) / 255 for k in (16, 8, 0)]))
    return out


def numbers(page):
    """The numbers on the map: [(number, colour, x, y)], without the lifts' own, on red."""
    marks = [(g['rect'], ink(g['fill'])) for g in page.get_drawings() if g.get('fill') and max(g['rect'].width, g['rect'].height) < 14]
    out = []
    for x0, y0, x1, y1, word, *_ in page.get_text('words', clip=pymupdf.Rect(*resort.CLIP)):
        at = pymupdf.Point((x0 + x1) / 2, (y0 + y1) / 2)
        under = [c for r, c in marks if at in r]
        if word.isdigit() and under[-1] != 'red':
            out.append((int(word), under[-1], at.x, at.y))
    return out


if __name__ == '__main__':
    png, pdf = os.path.join(W, 'map.png'), os.path.join(W, 'map.pdf')
    if not os.path.exists(png) or os.environ.get('IMAGES'):
        image(pdf, png)
    page = pymupdf.open(pdf)[0]
    for n, got in key(page).items():
        nm, rating, _l = names.READING[n]
        assert got == (names.MISPRINT.get(n, nm), names.KEY_COLOUR.get(n, rating)), (n, got)
    assert len(key(page)) == len(names.READING)
    join_names.pieces(list(names.READING.values()), drawn.lines(pdf), lambda _colour: [], resort.CLIP, resort.SCALE, W,
                      "Donner Ski Ranch: the PDF's drawn lines, each with its run's name (prepare.py)")
    runs = {}
    for p in json.load(open(os.path.join(W, 'pieces.json')))['polylines']:
        runs.setdefault(p['name'], []).append([(X0 + x * (X1 - X0) / 100, Y0 + y * (Y1 - Y0) / 100) for x, y in p['points']])
    labels, N = [], numbers(page)
    for n, colour, x, y in sorted(N):
        nm, rating, _l = names.READING[n]
        off = {k: min(join_names.away((x, y), q)[0] for q in v) for k, v in runs.items()}
        assert off[nm] < 3.5 and off[nm] <= min(off.values()) + 0.5, (n, nm, off[nm], min(off, key=off.get))
        assert colour == rating or (n, colour) == (38, 'blue'), (n, colour, rating)
        c = [round(x, 1), round(y, 1)]
        labels.append({'seq': 100 * n + len(labels), 'text': nm, 'color': rating, 'pts': [c], 'c': c})
    assert {n for n, *_ in N} == set(names.READING), set(names.READING) - {n for n, *_ in N}
    json.dump({'labels': labels, 'symbols': []}, open(os.path.join(W, 'printed.json'), 'w'), indent=0)
    print(f'  {len(labels)} numbers on the map, each on its run\'s line')
