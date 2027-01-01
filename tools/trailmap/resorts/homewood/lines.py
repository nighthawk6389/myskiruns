"""Homewood's drawn lines and its names' letters: strokes and outlines of its 2017 trail map's PDF, laid on the 2026-27 map, a flat
picture of the same drawing (register_pages.py: REG).

    python3 tools/trailmap/resorts/homewood/lines.py work/homewood --json work/homewood/lines.json

Drawn anew since (check_lines.py finds such places): Chute, The Face, Upper Homeward Bound, the lower part of Rainbow Ridge, the upper end of
Kolby's, and a link below it. Those come from the picture, by their ink (tools/trailmap/ink_lines.py).

Coordinates are in units of UNIT px of the picture, about the page's points, which join_names.py and line_tiles.py expect.
"""
import json
import os
import sys

import numpy as np
import pymupdf
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import ink_lines  # noqa: E402
from extract_pdf_vectors import bezier  # noqa: E402
from join_names import away  # noqa: E402

UNIT = 3  # px of the picture
# the 2017 PDF's points, as the page is shown, on the picture: x = a*X + b*Y + c, y = d*X + e*Y + f (7777 features, half within 0.1 px)
REG = (2.7726131, 0.0000003, -771.9109, -0.0000069, 2.7722116, -422.5713)
INK = {'green': (0, .65, .31), 'blue': (0, .61, .86), 'black': (.14, .12, .13)}  # the runs' lines, 1.5 pt wide
ON_PICTURE = {'green': ((36, 155, 74),), 'blue': ((38, 148, 195),), 'black': ((0, 3, 5),)}
# a point (px of the picture) of each line that is not the PDF's any more, and of each that is drawn instead or new
GONE = [(1688, 2388), (1795, 2284), (1453, 2619), (1424, 2852), (2774, 1303), (2409, 1699), (2027, 1975)]
NEW = [('blue', (2700, 1247)), ('blue', (2952, 1672)), ('blue', (1800, 2250)), ('blue', (1674, 2343)), ('black', (1447, 2610)), ('black', (1383, 2862)),
       ('green', (2402, 1625)), ('green', (2149, 1922)), ('green', (1957, 2011))]


def smooth(p, step=1.0, reach=4):
    """A line without its pixels' steps: points a unit apart, each the mean of its neighbours."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(p, float), axis=0).T))]
    t = np.linspace(0, s[-1], max(2, round(s[-1] / step) + 1))
    q = np.c_[np.interp(t, s, [a[0] for a in p]), np.interp(t, s, [a[1] for a in p])]
    out = [q[max(0, i - k):i + k + 1].mean(0) for i, k in ((i, min(i, len(q) - 1 - i, reach)) for i in range(len(q)))]
    return [tuple(np.round(a, 2).tolist()) for a in out]


def nearest(at, among):
    """The one of the lines that runs through the point."""
    far, line = min((away((at[0] / UNIT, at[1] / UNIT), p)[0], p) for p in among)
    if far > 2:
        raise ValueError(f'no line at {at}: the nearest is {far:.1f} units away')
    return line


def lines(folder):
    """[(colour, [(x, y), ...]), ...] and the letters' middles."""
    page = pymupdf.open(os.path.join(folder, 'map_2017.pdf'))[0]
    a, b, c, d, e, f = REG
    turned = page.rotation_matrix  # the page is drawn lying on its side

    def put(q):
        q = pymupdf.Point(q) * turned
        return round((a * q.x + b * q.y + c) / UNIT, 2), round((d * q.x + e * q.y + f) / UNIT, 2)

    out, letters = [], set()
    for g in page.get_drawings():
        near = [k for k, v in INK.items() if max(abs(u - w) for u, w in zip(v, g['color'] or g['fill'] or v)) < 0.02]
        if g['type'] == 's' and abs(g['width'] - 1.5) < 0.05 and near and g['dashes'] == '[] 0':  # the dashed one: the beginners' area
            line = []
            for it in g['items']:
                if line and abs(it[1] - last) > 0.01:
                    raise ValueError('a stroke in parts')
                line = line or [put(it[1])]
                line += [put(it[2])] if it[0] == 'l' else [put(q) for q in bezier(*it[1:5])]
                last = it[-1]
            out.append((near[0], line))
        elif g['type'] == 'f' and near == ['black'] and 3 < max(g['rect'].width, g['rect'].height) < 12:
            letters.add(put((g['rect'].tl + g['rect'].br) / 2))
    old = [nearest(at, [p for _k, p in out]) for at in GONE]
    A = np.asarray(Image.open(os.path.join(folder, 'map_2026-27.jpg')).convert('RGB'))
    drawn, _letters, _symbols = ink_lines.marks(A, ON_PICTURE, UNIT, ())
    return [v for v in out if v[1] not in old] + [(k, smooth(nearest(at, drawn[k]))) for k, at in NEW], sorted(letters)


if __name__ == '__main__':
    L, T = lines(sys.argv[1])
    print(len(L), 'lines', len(T), 'letters')
    out = sys.argv[sys.argv.index('--json') + 1]
    json.dump(L, open(out, 'w'))
    json.dump({'letters': T}, open(out.replace('.json', '-marks.json'), 'w'))
