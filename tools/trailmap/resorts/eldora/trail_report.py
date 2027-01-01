"""Eldora's trail status table, https://api.eldora.com/api/v1/dor/agent-friendly/trails (the address its snow report page gives for automated
readers: a Markdown table), as report.json: every alpine run with its sector and rating. Its Nordic trails and uphill routes are left out.

    curl -sS https://api.eldora.com/api/v1/dor/agent-friendly/trails -o work/eldora/trails.md
    python3 -I tools/trailmap/resorts/eldora/trail_report.py work/eldora/trails.md --source "..." --out tools/trailmap/resorts/eldora/report.json
"""
import argparse
import json

RATING = {'easiest': 'Green', 'more_difficult': 'Blue', 'most_difficult': 'Black', 'extreme': 'Double Black', 'extreme_terrain': 'Double Black'}


def runs(table):
    rows = [[c.strip() for c in ln.strip().strip('|').split('|')] for ln in table.splitlines() if ln.startswith('|')]
    return [[name.replace('’', "'"), sector, RATING[rating]] for name, sector, _status, rating, *_ in rows[2:]
            if sector not in ('Nordic', 'Uphill')]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('table')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    got = runs(open(a.table, encoding='utf-8').read())
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in got) + '\n ]\n}\n')
    print(len(got), 'runs ->', a.out)


if __name__ == '__main__':
    main()
