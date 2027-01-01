"""Donner Ski Ranch's drawn lines, from its trail map PDF: [(colour, [(x, y) in pt, ...])]. The artwork's strokes are outlined: each line is a
filled outline in its colour, whole under the numbers on it, read by its centre line (tools/trailmap/pdf_outline_lines.py). Its ends are
round (--caps), its shortest black one is 25 pt long (--dark-min).

    python3 tools/trailmap/resorts/donner-ski-ranch/lines.py work/donner-ski-ranch    # lines.json, for tools/trailmap/line_tiles.py
"""
import json
import math
import os
import subprocess
import sys

T = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
INK = {'blue': '0.18,0.19,0.57', 'green': '0.0,0.65,0.32', 'black': '0,0,0'}
BOX = (0, 0, 720, 486)  # pt: the painting, down to the key


def lines(pdf):
    out = os.path.join(os.path.dirname(pdf), 'outlines.json')
    p = subprocess.run([sys.executable, os.path.join(T, 'pdf_outline_lines.py'), pdf, '--clip', ','.join(map(str, BOX)), '--scale', '4',
                        *(a for k, v in INK.items() for a in ('--color', f'{k}={v}')), '--max-width', '1.6', '--dark', 'black',
                        '--dark-min', '12', '--caps', '--out', out], capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stdout + p.stderr)
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    return [(d['cls'], [(round(BOX[0] + x * w / 100, 2), round(BOX[1] + y * h / 100, 2)) for x, y in d['points']])
            for d in json.load(open(out))['polylines']]


if __name__ == '__main__':
    L = lines(os.path.join(sys.argv[1], 'map.pdf'))
    json.dump(L, open(os.path.join(sys.argv[1], 'lines.json'), 'w'))
    print(len(L), {k: sum(c == k for c, _p in L) for k in INK})
    for i, (c, p) in enumerate(L):
        print(i, c, [round(v) for v in p[0]], '->', [round(v) for v in p[-1]], round(sum(math.dist(a, b) for a, b in zip(p, p[1:]))))
