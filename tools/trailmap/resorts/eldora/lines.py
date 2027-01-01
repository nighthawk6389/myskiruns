"""Eldora's drawn lines, from its 2025-26 trail map PDF: [(colour, [(x, y) in pt, ...])]. The artwork's strokes are outlined: each run is a
filled outline in its colour, read by its centre line (tools/trailmap/pdf_outline_lines.py).

    python3 tools/trailmap/resorts/eldora/lines.py work/eldora    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '../..'))
sys.path.insert(0, T)
import join_names  # noqa: E402

INK = {'blue': '0.0,0.63,0.78', 'green': '0.03,0.54,0.26', 'black': '0,0,0'}
BOX = (0, 122, 1296, 848)  # pt: the painting, without the logo above it and the legend below

CUTS = {  # a line that carries two names is cut here: the lower one's first place on it
    'blue': [(334.5, 520.0)],  # Jolly Jug | Bonanza, where Summer Road leaves
}


def is_symbol(colour, p):
    """A square's or a diamond's outline, read as a line that turns back on itself, or one side of a diamond."""
    length = sum(math.dist(a, b) for a, b in zip(p, p[1:]))
    return colour == 'black' and length < 12.5 or length < 40 and length > 1.6 * math.dist([min(v) for v in zip(*p)], [max(v) for v in zip(*p)])


def lines(pdf):
    out = os.path.join(os.path.dirname(pdf), 'outlines.json')
    p = subprocess.run([sys.executable, os.path.join(T, 'pdf_outline_lines.py'), pdf, '--clip', ','.join(map(str, BOX)), '--scale', '4',
                        *(a for k, v in INK.items() for a in ('--color', f'{k}={v}')), '--max-width', '1.6', '--dark', 'black', '--dark-min', '9',
                        '--out', out], capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stdout + p.stderr)
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    L = [(d['cls'], [(BOX[0] + x * w / 100, BOX[1] + y * h / 100) for x, y in d['points']]) for d in json.load(open(out))['polylines']]
    L = [(c, p) for c, p in L if not is_symbol(c, p)]
    for colour, places in CUTS.items():
        for q in places:  # the line that runs on through the place, not one that ends there
            on = [(i, *join_names.away(q, p), join_names.along(p)[1][-1]) for i, (c, p) in enumerate(L) if c == colour]
            far, i, s, end = min((far, i, s, end) for i, far, s, end in on if 3 < s < end - 3)
            assert far < 2.5, (q, far)
            p = L[i][1]
            L[i:i + 1] = [(colour, join_names.cut(p, 0, s)), (colour, join_names.cut(p, s, end))]
    return [(c, [(round(x, 2), round(y, 2)) for x, y in p]) for c, p in L]


if __name__ == '__main__':
    L = lines(os.path.join(sys.argv[1], 'map.pdf'))
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK})
    for i, (c, p) in enumerate(L):
        print(i, c, [round(v) for v in p[0]], '->', [round(v) for v in p[-1]], round(sum(math.dist(a, b) for a, b in zip(p, p[1:]))))
