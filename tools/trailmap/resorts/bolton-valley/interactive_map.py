"""Bolton Valley's own interactive map, https://snow.boltonvalley.com/alpine-map/ (this season's trail report is the same list): its runs
and ratings as report.json, and its lines for tools/trailmap/mountain_live.py's comparison. The page is an SVG of a line per run and lift
over a bare copy of the print's artwork, with a list of them. The site's robots.txt asks for ten seconds between requests.

    curl -sSL -A Mozilla/5.0 https://snow.boltonvalley.com/alpine-map/ -o work/bolton-valley/live_map.html
    python3 tools/trailmap/resorts/bolton-valley/interactive_map.py work/bolton-valley/live_map.html --source "..." \\
        --out tools/trailmap/resorts/bolton-valley/report.json          # and mountain_live.json beside the page
    python3 tools/trailmap/mountain_live.py check bolton-valley
"""
import argparse
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')))
from vicomap import path_lines  # noqa: E402

RATING = {'easiest': ('Green', 'GREEN_CIRCLE'), 'more-difficult': ('Blue', 'BLUE_SQUARE'), 'most-difficult': ('Black', 'BLACK_DIAMOND'),
          'expert-only': ('DoubleBlack', 'DOUBLE_BLACK_DIAMOND'), 'terrain': ('TerrainPark', 'TERRAIN_PARK')}
SIZE = (2000, 1477)  # px: the SVG's painting, the print's whole page


def runs(page):
    path = {i: ([float(v) for v in m.split(',')], d) for i, m, d in re.findall(
        r'<path class="[^"]*" id="trailmap-[\d-]+-path-(\d+)" transform="matrix\(([^)]*)\)" d="([^"]*)"', page)}
    out = {}
    for i, name, kind, rating in re.findall(r'data-path-id="#trailmap-[\d-]+-path-(\d+)"\s+data-name="([^"]*)"[\s\S]{0,400}?'
                                            r'data-item-class="([^"]*)"[\s\S]{0,300}?data-difficulty="([^"]*)"', page):
        if rating not in RATING:  # a lift
            continue
        (a, b, c, d, x, y), line = path[i]
        assert (a, b, c, d) == (1, 0, 0, 1), name
        out[html.unescape(name)] = (rating, [(u + x, v + y) for part in path_lines(line) for u, v in part])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    got = runs(open(a.page, encoding='utf-8').read())
    w, h = SIZE
    items = [{'type': 'TRAIL', 'name': n, 'trailLevel': RATING[r][1], 'paths': [{'points': [{'x': x / w, 'y': y / h} for x, y in p]}]}
             for n, (r, p) in got.items()]
    json.dump({'size': [w, h], 'items': items}, open(os.path.join(os.path.dirname(a.page), 'mountain_live.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps([n, None, RATING[r][0]], ensure_ascii=False) for n, (r, _p) in got.items()) + '\n ]\n}\n')
    print(len(got), 'runs ->', a.out)


if __name__ == '__main__':
    main()
