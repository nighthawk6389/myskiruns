"""Cranmore's snow report, https://cranmore.com/snow-report, as report.json: every trail with the difficulty it is listed under.

    curl -sSL -A Mozilla/5.0 https://cranmore.com/snow-report -o work/cranmore/report.html
    python3 -I tools/trailmap/resorts/cranmore/trail_report.py work/cranmore/report.html --source "..." --out tools/trailmap/resorts/cranmore/report.json
"""
import argparse
import html
import json
import re

LEVEL = {'Beginner': 'Green', 'Intermediate': 'Blue', 'Expert': 'Black', 'Glades': 'Glades', 'Terrain Parks': 'Terrain Parks'}


def runs(page):
    level, out = None, []
    for m in re.finditer(r'<h3>(.*?)</h3>|<div class="col">([^<]*)</div>\s*<div class="col"><span class="status', page, re.S):
        if m[1] is not None:
            level = LEVEL.get(html.unescape(m[1]).strip())
        elif level:
            out.append([html.unescape(m[2]).replace('’', "'").strip(), level])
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
    print(len(got), 'trails ->', a.out)


if __name__ == '__main__':
    main()
