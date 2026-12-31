"""Castle Mountain's snow report: the trail tables of skicastle.ca's page, as report.json.

    curl -sSL -A 'Mozilla/5.0' -o work/castle-mountain/snowreport.html https://www.skicastle.ca/snowreport/
    python3 -I tools/trailmap/resorts/castle-mountain/snow_report.py work/castle-mountain/snowreport.html \\
        --source "..." --out tools/trailmap/resorts/castle-mountain/report.json

The page (plain curl) has a table per zone; a row is the trail's difficulty icon (its alt text), name, status and
grooming. Rows: [name, zone, rating], ratings as feed_trails.py writes them (Green, Blue, Black, DoubleBlack).
"""
import argparse
import html
import json
import re

RATING = {'green circle': 'Green', 'blue square': 'Blue', 'black diamond': 'Black', 'double black diamond': 'DoubleBlack', 'terrain parks': 'Park'}


def rows(page):
    zones = dict(re.findall(r'<option value="([^"]+)">([^<]+)</option>', page))
    out = []
    for part in page.split('<div class="cml-zone-list" id="')[1:]:
        zone = zones[part[:part.index('"')]]
        for row in re.findall(r'<tr><td>(.*?)</tr>', part, re.S):
            icon = re.search(r'alt="([^"]*)"', row)
            name = html.unescape(re.sub(r'<[^>]+>', '', row.split('<td>')[1])).replace('\u2019', "'").strip()
            out.append([name, zone, RATING.get(icon and icon[1], icon and icon[1])])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    trails = rows(open(a.page, encoding='utf-8').read())
    with open(a.out, 'w') as f:
        json.dump({'_source': a.source, 'trails': trails}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f'{len(trails)} trails -> {a.out}')


if __name__ == '__main__':
    main()
