"""Bridger Bowl's own grooming map, https://bridgerbowl.com/weather/grooming-report: its runs and ratings as report.json, and its lines
for tools/trailmap/mountain_live.py's comparison. The map is an SVG over the same painting as the print's, with a path and a name
behind a symbol for every run it has; grooming_map.cjs saves it.

    python3 tools/trailmap/resorts/bridger-bowl/grooming_map.py work/bridger-bowl/grooming.svg --source "..." \\
        --out tools/trailmap/resorts/bridger-bowl/report.json          # and mountain_live.json beside the SVG
    python3 tools/trailmap/mountain_live.py check bridger-bowl --same "Montagne's Meadow=Montagne Meadow"
"""
import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')))
from vicomap import path_lines  # noqa: E402

SYMBOL = {'●': ('Green', 'GREEN_CIRCLE'), '■': ('Blue', 'BLUE_SQUARE'), '♦': ('Black', 'BLACK_DIAMOND'), '♦♦': ('DoubleBlack', 'DOUBLE_BLACK_DIAMOND')}


def points(d):
    """The path as one line; an arc (Sunnyside's and Pierre's Return's have one each) as its chord."""
    arc = r'([Aa])' + r'[\s,]*(-?[\d.]+)' * 7
    return [q for part in path_lines(re.sub(arc, lambda m: f"{'L' if m[1] == 'A' else 'l'} {m[7]} {m[8]} ", d)) for q in part]


def runs(svg):
    out = {}
    for g in re.split(r'(?=<g data-trail-name=)', svg)[1:]:
        name = html.unescape(re.match(r'<g data-trail-name="([^"]+)"', g)[1])
        d, text = re.search(r'<path id="trail_path_[^"]*" d="([^"]*)"', g), re.search(r'<text.*?</text>', g, re.S)
        if d and name not in out:
            out[name] = (html.unescape(re.sub(r'<[^>]+>', '', text[0])).split()[0], points(d[1]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('svg')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    svg = open(a.svg, encoding='utf-8').read()
    got = runs(svg)
    w, h = [float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()]
    items = [{'type': 'TRAIL', 'name': n, 'trailLevel': SYMBOL[s][1], 'paths': [{'points': [{'x': x / w, 'y': y / h} for x, y in p]}]}
             for n, (s, p) in got.items()]
    json.dump({'size': [w, h], 'items': items}, open(os.path.join(os.path.dirname(a.svg), 'mountain_live.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps([n, None, SYMBOL[s][0]], ensure_ascii=False) for n, (s, _p) in got.items()) + '\n ]\n}\n')
    print(len(got), 'runs ->', a.out)


if __name__ == '__main__':
    main()
