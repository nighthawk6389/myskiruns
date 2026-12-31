"""Bogus Basin's trail report: the trails its trails-and-grooming page counts, as report.json.

    curl -sSL -A 'Mozilla/5.0' -o work/bogus-basin/trails.html https://bogusbasin.org/your-mountain/trails-grooming/
    python3 -I tools/trailmap/resorts/bogus-basin/trail_report.py work/bogus-basin/trails.html \\
        --source "..." --out tools/trailmap/resorts/bogus-basin/report.json

The page (plain curl) has the list as JSON in an attribute: every lift with the trails it serves. Rows: [name, the first lift
it is listed under, rating], ratings as feed_trails.py writes them (Green, Blue, Black, DoubleBlack). The trails the page
leaves out of its count (terrain parks, uphill routes) are left out.
"""
import argparse
import html
import json
import re

RATING = {'GREEN_CIRCLE': 'Green', 'BLUE_SQUARE': 'Blue', 'BLACK_DIAMOND': 'Black', 'DOUBLE_BLACK_DIAMOND': 'DoubleBlack'}


def rows(page):
    data = json.loads(html.unescape(re.search(r"<x-filterable-lift-trail-status data-data='([^']*)'", page).group(1)))
    out = {}
    for lift in data['lifts']:
        for t in lift['trails']:
            if not t['doNotCountInTotals']:
                out.setdefault(t['title'], [t['title'], lift['title'], RATING[t['trailLevel']]])
    return list(out.values())


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page', help='the page as curl saved it')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    got = rows(open(a.page, encoding='utf-8').read())
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in got) + '\n ]\n}\n')
    print(len(got), 'trails ->', a.out)


if __name__ == '__main__':
    main()
