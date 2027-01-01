"""Magic Mountain's snow report, https://www.magicmtn.com/snow-report, as report.json: every trail of its four tables (Easiest, More Difficult, Most
Difficult, Experts Only) with the table's rating, and whether it carries the page's tree, its mark for a glade.

    curl -sSL -A Mozilla/5.0 https://www.magicmtn.com/snow-report -o work/magic-mountain/src/snow-report.html
    python3 -I tools/trailmap/resorts/magic-mountain/trail_report.py work/magic-mountain/src/snow-report.html --source "..." \
      --out tools/trailmap/resorts/magic-mountain/report.json
"""
import argparse
import html
import json
import re

LEVEL = {'Easiest': 'Green', 'More Difficult': 'Blue', 'Most Difficult': 'Black', 'Experts Only': 'DoubleBlack'}
TREE = '\N{EVERGREEN TREE}'


def text(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s)).split())


def runs(page):
    page = re.sub(r'<(script|style)[\s\S]*?</\1>', '', page)
    level, out = None, []
    for m in re.finditer(r'<h\d[^>]*>([\s\S]*?)</h\d>|<tr[^>]*>([\s\S]*?)</tr>', page):
        if m[1] is not None:
            level = LEVEL.get(text(m[1]), level)
            continue
        cells = re.findall(r'<td[^>]*>([\s\S]*?)</td>', m[2])
        name = text(cells[0]) if level and cells else ''
        if name and not name.startswith('Terrain Park'):  # a note on where the park is this winter, not a trail
            glade = TREE in name
            out.append([re.sub(r'\s*\(.*\)|\s*' + TREE, '', name).strip(), 'Glade' if glade else '', level])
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
