"""Wolf Creek's grooming report: the runs it lists, as report.json.

    curl -sSL -A 'Mozilla/5.0' -o work/wolf-creek/groom.html https://wolfcreekski.com/grooming-report-2/
    python3 -I tools/trailmap/resorts/wolf-creek/trail_report.py work/wolf-creek/groom.html \\
        --source "..." --out tools/trailmap/resorts/wolf-creek/report.json

The page (plain curl) has a table per base area with the runs the resort grooms, under Greens, Blues and Blacks: no bowls, glades
or chutes. Rows: [name, base area, rating], ratings as feed_trails.py writes them (Green, Blue, Black). Each table starts with its
"Updated:" line; its area is on a tab, and only the first two tabs' titles are text the page keeps, so AREAS names them.
"""
import argparse
import html
import json
import re

AREAS = ['Nova & Lynx', 'Raven', 'Bonanza & Treasure', 'Charity Jane, Alberta & Elma']  # the tabs, in order
RATING = {'Greens': 'Green', 'Blues': 'Blue', 'Blacks': 'Black'}
text = lambda s: html.unescape(re.sub(r'<[^>]+>', '', s)).replace('\xa0', ' ').strip()  # noqa: E731


def rows(page):
    out = []
    tables = re.split(r'Updated:', page)[1:]
    assert len(tables) == len(AREAS), len(tables)
    for area, table in zip(AREAS, tables):
        rating = None
        for m in re.finditer(r'>(Greens|Blues|Blacks)\b|snow-report-left-text"[^>]*>(.*?)</div>', table, re.S):
            if m[1]:
                rating = RATING[m[1]]
            else:
                out.append([text(m[2]), area, rating])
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
