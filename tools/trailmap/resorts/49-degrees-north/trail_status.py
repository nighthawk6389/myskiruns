"""49 Degrees North's run list, as report.json: the rows of its status page (https://www.ski49n.com/mountain-info/trail-status),
under its three basins. The page gives no ratings.

    curl -sSL -A 'Mozilla/5.0' -o work/49-degrees-north/trail-status.html https://www.ski49n.com/mountain-info/trail-status
    python3 -I tools/trailmap/resorts/49-degrees-north/trail_status.py work/49-degrees-north/trail-status.html \\
        --source "..." --out tools/trailmap/resorts/49-degrees-north/report.json

Rows: [name, basin, null], as the page spells and lists them (three runs stand under two basins).
"""
import argparse
import html
import json
import re


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    s = open(a.page, encoding='utf-8', errors='replace').read()
    rows, basin = [], None
    for m in re.finditer(r'<h3[^>]*>\s*(\w+ BASIN)\s*</h3>|<h4>([^<]*?) -\s*<span', s):
        if m[1]:
            basin = m[1].title()
        elif basin and '/' not in m[2]:  # (the list's last row is a link's address)
            rows.append([html.unescape(m[2]).strip(), basin, None])
    with open(a.out, 'w') as f:
        json.dump({'_source': a.source, 'trails': rows}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f'{len(rows)} rows, {len({r[0] for r in rows})} runs -> {a.out}')


if __name__ == '__main__':
    main()
