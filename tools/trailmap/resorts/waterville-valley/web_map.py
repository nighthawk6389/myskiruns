"""Waterville Valley's own interactive map, as web.json keeps it: each run's name, class and line (an SVG path and its transform, in px of the page's
2000 x 1389 painting, the 2018 edition of the map), read from the page's source. The page carries the day's snow report too, so it changes daily: only the map is compared.

    curl -sSfL -A 'Mozilla/5.0' -o work/waterville-valley/propmaps.html https://features.waterville.com/propmaps/
    python3 tools/trailmap/resorts/waterville-valley/web_map.py work/waterville-valley/propmaps.html            # what has changed since web.json
    python3 tools/trailmap/resorts/waterville-valley/web_map.py work/waterville-valley/propmaps.html --write    # a new season's: rewrite web.json
"""
import html
import json
import os
import re
import sys

import numpy as np

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web.json')
RUNS = {'easiest', 'more-difficult', 'most-difficult', 'expert-only', 'terrain'}  # the other classes are lifts and uphill routes


def read(page):
    lines = {i: (t, d) for i, t, d in re.findall(r'<path class="[^"]*" id="trailmap-1-\d-path-(\w+)" transform="([^"]*)" d="([^"]*)"', page)}
    rows = re.findall(r'data-path-id="#trailmap-1-\d-path-(\w+)"\s+data-name="([^"]*)"[^>]*?data-item-class="([^"]*)"', page)
    runs = {i: {'name': html.unescape(n), 'class': c, 'transform': lines[i][0], 'd': lines[i][1]} for i, n, c in rows if c in RUNS}
    return sorted(runs.values(), key=lambda r: r['name'])


def points(run, n=16):
    """The run's line as points, px of the web map's painting: M, L and C commands, a curve in n steps."""
    a, b, c, d, e, f = (float(v) for v in re.findall(r'-?[\d.]+', run['transform']))
    tok = re.findall(r'[A-Z]|-?\d*\.?\d+', run['d'])
    out, at, cmd, i = [], None, None, 0
    while i < len(tok):
        if tok[i].isalpha():
            cmd, i = tok[i], i + 1
        k = {'M': 1, 'L': 1, 'C': 3}[cmd]  # another command: a KeyError
        p = np.array(tok[i:i + 2 * k], float).reshape(k, 2)
        i += 2 * k
        if cmd == 'C':
            out += [(1 - u) ** 3 * at + 3 * (1 - u) ** 2 * u * p[0] + 3 * (1 - u) * u * u * p[1] + u ** 3 * p[2] for u in np.arange(1, n + 1) / n]
        else:
            out.append(p[0])
        at = p[-1]
    return [(a * x + c * y + e, b * x + d * y + f) for x, y in out]


def kept():
    with open(FILE) as f:
        return json.load(f)['runs']


if __name__ == '__main__':
    with open(sys.argv[1]) as f:
        new = read(f.read())
    if '--write' in sys.argv:
        with open(FILE, 'w') as f:
            f.write('{"_source": "features.waterville.com/propmaps: its interactive map\'s runs, px of its 2000 x 1389 painting, the 2018 edition of the map (web_map.py)",\n "runs": [\n'
                    + ',\n'.join('  ' + json.dumps(r) for r in new) + '\n]}\n')
    old = {r['name']: r for r in kept()}
    now = {r['name']: r for r in new}
    print(len(now), 'runs; gone:', sorted(set(old) - set(now)), 'new:', sorted(set(now) - set(old)),
          'changed:', sorted(n for n in set(old) & set(now) if old[n] != now[n]))
