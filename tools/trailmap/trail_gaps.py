"""Gaps between the parts of each trail's overlay, longest first: a line cut by its name, a bridge or another run's
line is a trace to add (decisions.py: TRACED), two parts far apart a wrong piece or a run printed in two places.

    python3 tools/trailmap/trail_gaps.py killington [--panel main] [--over 30]

Prints trail, number of parts, and each gap: length in map px, its two ends.
"""
import argparse
import json
import math
import os

from PIL import Image

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('resort')
ap.add_argument('--panel')
ap.add_argument('--over', type=float, default=30, help='list gaps longer than this many map px (30)')
a = ap.parse_args()
Image.MAX_IMAGE_PIXELS = None
W, H = Image.open(f"{REPO}/public/maps/{a.resort}{'-' + a.panel if a.panel else ''}.jpg").size
data = f'{REPO}/src/data/resorts/{a.resort}' + (f'/panels/{a.panel}' if a.panel else '')
rows = []
for t, v in json.load(open(f'{data}/trailPaths.json'))['trails'].items():
    parts = [[(x * W / 100, y * H / 100) for x, y in s] for s in v.get('segments', [])]
    # the parts joined by their shortest gaps (a minimum spanning tree over ends and every point)
    done, gaps = {0}, []
    while len(done) < len(parts):
        g = min((math.dist(p, q), j, p, q) for i in done for j in range(len(parts)) if j not in done
                for p in parts[i] for q in parts[j])
        done.add(g[1])
        gaps.append((round(g[0]), tuple(map(round, g[2])), tuple(map(round, g[3]))))
    gaps = sorted((g for g in gaps if g[0] > a.over), reverse=True)
    if gaps:
        rows.append((gaps[0][0], t, len(parts), gaps))
for _d, t, n, gaps in sorted(rows, reverse=True):
    print(f'{t} ({n} parts): ' + ', '.join(f'{d} px {p} -> {q}' for d, p, q in gaps))
