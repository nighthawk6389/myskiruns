"""Silver Mountain Resort's run list, https://silvermt.com/snow-report/trail-status/, as report.json: every run with its chair and sign.

    curl -sSL https://silvermt.com/snow-report/trail-status/ -o work/silver-mountain/status.html
    python3 -I tools/trailmap/resorts/silver-mountain/trail_report.py work/silver-mountain/status.html --source "..." --out tools/trailmap/resorts/silver-mountain/report.json
"""
import argparse
import html
import json
import re

RATING = {'Easy': 'Green', 'More Difficult': 'Blue', 'Difficult': 'Black', 'Expert': 'DoubleBlack', 'Terrain Park': 'TerrainPark'}


def runs(page):
    chair, out = None, []
    for m in re.finditer(r'status-list__name">(.*?)</h2>|status-list__row-name">(.*?)</span>(?:<span[^>]*aria-label="([^"]*)")?', page, re.S):
        if m[1]:
            chair = html.unescape(m[1]).strip()
        else:
            out.append([' '.join(html.unescape(m[2]).replace('’', "'").split()), chair, RATING.get(m[3], m[3])])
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
