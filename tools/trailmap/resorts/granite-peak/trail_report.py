"""Granite Peak's mountain report: its runs, as report.json.

    curl -sSL -A 'Mozilla/5.0' -o work/granite-peak/report.html https://www.skigranitepeak.com/mountain-info/mountain-report
    python3 -I tools/trailmap/resorts/granite-peak/trail_report.py work/granite-peak/report.html \\
        --source "..." --out tools/trailmap/resorts/granite-peak/report.json

The page (plain curl) lists each lift with its trails, a trail as a 'node--type-trail' element: its rating as an icon's title, then
its name. Rows: [name, lift, rating], ratings as feed_trails.py writes them (Beginner: Green, Intermediate: Blue, Advanced: Black,
Expert: DoubleBlack; Terrain Park as it is, a rating reports/compare.py passes over).
"""
import argparse
import html
import json
import re

RATING = {'Beginner': 'Green', 'Intermediate': 'Blue', 'Advanced': 'Black', 'Expert': 'DoubleBlack'}


def rows(page):
    out, lift = [], None
    for m in re.finditer(r'<summary.*?</summary>|<div [^>]*node--type-trail.*?<div class="cell icon-cell status">', page, re.S):
        s = m[0]
        name = html.unescape(re.sub(r'<div class="cell f-icon level.*?</div>|<[^>]+>', '', s, flags=re.S)).strip()
        if s.startswith('<summary'):
            lift = name
        else:
            title = re.search(r'level icon-[^>]*?title="([^"]+)"', s, re.S)
            out.append([name, lift, RATING.get(title[1], title[1]) if title else None])
    return out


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
