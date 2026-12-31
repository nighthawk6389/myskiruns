"""Bear Valley's list of runs, from the status page its mountain report shows (https://app.calipassresorts.com/embed/BV/status),
as report.json: every run with its level.

    curl -sSL https://app.calipassresorts.com/embed/BV/status -o work/bear-valley/status.html
    python3 -I tools/trailmap/resorts/bear-valley/trail_report.py work/bear-valley/status.html --source "..." --out tools/trailmap/resorts/bear-valley/report.json
"""
import argparse
import html
import json
import re

LEVEL = {'Beginner': 'Green', 'Intermediate': 'Blue', 'Advanced': 'Black', 'Expert': 'DoubleBlack', 'Terrain park': 'TerrainPark'}


def runs(page):
    out = []
    for cell in re.findall(r'<tr class="row[^"]*\brd-[^"]*">\s*<td>(.*?)</td>', page, re.S):
        level = re.search(r'title="([^"]*)"', cell)
        name = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', cell)).replace('’', "'").split())
        out.append([name, None, LEVEL.get(level[1], level[1]) if level else ''])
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
