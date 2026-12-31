"""Sunlight Mountain Resort's trail list, https://sunlightmtn.com/explore/mountain-status/, as report.json: every run under its level. (The
page heads its black diamonds "MORE DIFFICULT" like its blue squares: the level is the group's own mark, data-level.)

    curl -sSL https://sunlightmtn.com/explore/mountain-status/ -o work/sunlight/status.html
    python3 -I tools/trailmap/resorts/sunlight/trail_report.py work/sunlight/status.html --source "..." --out tools/trailmap/resorts/sunlight/report.json
"""
import argparse
import html
import json
import re

RATING = {'GREEN_CIRCLE': 'Green', 'BLUE_SQUARE': 'Blue', 'BLACK_DIAMOND': 'Black', 'DOUBLE_BLACK_DIAMOND': 'DoubleBlack', 'TERRAIN_PARKS': 'TerrainPark'}


def runs(page):
    level, out = None, []
    for m in re.finditer(r'data-level="(\w+)"|<div class="trl_nm">(.*?)<span', page, re.S):
        if m[1]:
            level = m[1]
        elif level in RATING:  # not the uphill routes
            out.append([' '.join(html.unescape(m[2]).replace('’', "'").split()), None, RATING[level]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    got = runs(open(a.page, encoding='utf-8', errors='replace').read())
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in got) + '\n ]\n}\n')
    print(len(got), 'runs ->', a.out)


if __name__ == '__main__':
    main()
