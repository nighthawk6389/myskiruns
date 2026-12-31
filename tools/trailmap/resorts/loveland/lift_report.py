"""Loveland's trail report: the run tables of skiloveland.com's trail and lift report page, as report.json.

    curl -sSL -A 'Mozilla/5.0' -o work/loveland/report.html https://skiloveland.com/trail-lift-report/
    python3 -I tools/trailmap/resorts/loveland/lift_report.py work/loveland/report.html \\
        --source "..." --out tools/trailmap/resorts/loveland/report.json

The page (plain curl) has a table per lift; a row is the run's difficulty icon, its status, name, grooming and side of the
resort (Basin or Valley). Rows: [name, lift, rating], ratings as feed_trails.py writes them (Green, Blue, Black,
DoubleBlack, Park). A run listed under two lifts (the beginner area's two) is kept once.
"""
import argparse
import html
import json
import re

RATING = {'beginner': 'Green', 'more_difficult': 'Blue', 'most_difficult': 'Black', 'expert': 'DoubleBlack', 'terrainpark': 'Park'}


def text(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]*>', ' ', s))).strip()


def rows(page):
    out, seen = [], set()
    for lift, table in re.findall(r'<h2 id="tablepress-\d+-name"[^>]*>(.*?)</h2>(.*?)</table>', page, re.S):
        lift = re.sub(r'\s*-\s*(OPEN|CLOSED)$', '', text(lift), flags=re.I)
        for row in re.findall(r'<tr class="row-\d+">(.*?)</tr>', table, re.S):
            cell = dict(re.findall(r'<td class="column-(\d)">(.*?)</td>', row, re.S))
            icon = re.search(r'icon_([a-z_]+)\.png', cell.get('1', ''))
            name = text(cell.get('3', ''))
            if name and name not in seen:
                seen.add(name)
                out.append([name, lift, RATING.get(icon and icon[1], icon and icon[1])])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    trails = rows(open(a.page, encoding='utf-8', errors='replace').read())
    with open(a.out, 'w') as f:
        json.dump({'_source': a.source, 'trails': trails}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f'{len(trails)} runs -> {a.out}')


if __name__ == '__main__':
    main()
