"""Alyeska's drawn lines, from its December 2024 winter trail map PDF: [(colour, [(x, y) in pt, ...])]. The artwork's strokes are
outlined: each run is a filled outline in its colour, whole under its name, read by its centre line (tools/trailmap/pdf_outline_lines.py).
A line that carries one name after another is cut where the next begins (CUTS). The parks' outlines and the bus stops are left out.

    python3 tools/trailmap/resorts/alyeska/lines.py work/alyeska    # lines.json, for tools/trailmap/line_tiles.py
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

INK = {'blue': '0.0,0.68,0.94', 'green': '0.0,0.65,0.32', 'black': '0.14,0.12,0.13'}
BOX = (10, 9, 1269, 789)  # pt: the painting down to the roads and houses
PARK = [(640, 645, 668, 696), (398, 668, 466, 718), (440, 684, 524, 728), (703, 652, 735, 681)]  # the orange pills' black outlines

# Where a line goes from one name to the next: a fork, or another run's end, beside the second name's symbol. OpenStreetMap has the same places
# (osm_check.py topo), but for Main Street's end, which is nearer the lift there
CUTS = {'blue': [(691.5, 297.4),  # Silvertip | Silvertip Face, below Peel Off's foot
                 (583.8, 322.0), (681.0, 350.0), (715.3, 364.0),  # Main Street | Champagne | Weir | Runway
                 (827.0, 396.6), (852.4, 438.0), (856.9, 510.0),  # Ego Flats | Corkscrew | Switchback | Klondike, at Waterfall's two ends
                 (625.8, 551.8),  # Upper | Lower Von Imhof, where Sourdough leaves
                 (838.5, 611.0)],  # Upper | Lower Race Trail, where Klondike Cut-Off leaves
        'black': [(876.3, 333.8),  # High Traverse | Max's Traverse, at the access gate
                  (308.0, 569.5),  # Gun Barrel | Jim's Branch
                  (320.3, 657.6)]}  # Autobahn | Home Stretch, where Jim's Branch joins


def lines(pdf):
    out = os.path.join(os.path.dirname(pdf), 'outlines.json')
    p = subprocess.run([sys.executable, os.path.join(T, 'pdf_outline_lines.py'), pdf, '--clip', ','.join(map(str, BOX)), '--scale', '4',
                        *(a for k, v in INK.items() for a in ('--color', f'{k}={v}')), '--max-width', '1.6', '--dark', 'black',
                        '--out', out], capture_output=True, text=True)
    if p.returncode:
        sys.exit(p.stdout + p.stderr)
    w, h = BOX[2] - BOX[0], BOX[3] - BOX[1]
    L = [(d['cls'], [(BOX[0] + x * w / 100, BOX[1] + y * h / 100) for x, y in d['points']]) for d in json.load(open(out))['polylines']]
    L = [(c, p) for c, p in L if not (c == 'blue' and p[0][1] > 750) and not any(
        all(x0 <= x <= x1 and y0 <= y <= y1 for x, y in p) for x0, y0, x1, y1 in PARK)]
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
