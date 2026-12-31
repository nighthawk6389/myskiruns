"""Ski Santa Fe's trail report, as report.json: the list its report page (https://www.skisantafe.com/conditions/lift-trail-report)
loads.

    curl -sSL -A 'Mozilla/5.0' -o work/ski-santa-fe/trails.json 'https://www.skisantafe.com/api/trails?limit=200'
    python3 -I tools/trailmap/resorts/ski-santa-fe/trail_report.py work/ski-santa-fe/trails.json \\
        --source "..." --out tools/trailmap/resorts/ski-santa-fe/report.json

Rows: [name, area, rating], ratings as feed_trails.py writes them (Green, Blue, Black, DoubleBlack; TerrainPark).
"""
import argparse
import json


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('trails')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    page = json.load(open(a.trails, encoding='utf-8'))
    assert page['totalDocs'] == len(page['docs']), 'more than one page of trails'
    rows = sorted([t['name'].strip(), t['area'], t['difficulty'].replace(' ', '')] for t in page['docs'])
    with open(a.out, 'w') as f:
        json.dump({'_source': a.source, 'trails': rows}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f'{len(rows)} trails -> {a.out}')


if __name__ == '__main__':
    main()
