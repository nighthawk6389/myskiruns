"""Sugar Bowl's conditions page (sugarbowl.com/conditions, plain curl): every run under its lift, with the number its
group has on the interactive map and its rating, as report.json: {source, date, trails: [[name, lift, rating, id]]}.

    curl -sSL -A Mozilla/5.0 https://www.sugarbowl.com/conditions -o work/sugar-bowl/conditions.html
    python3 -I tools/trailmap/resorts/sugar-bowl/status_report.py work/sugar-bowl/conditions.html \\
        --out tools/trailmap/resorts/sugar-bowl/report.json --date 2026-12-30

Ratings: 1 green, 2 blue, 3 black, 4 double black, 5 a terrain park.
"""
import argparse
import html
import json
import re


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page')
    ap.add_argument('--out', required=True)
    ap.add_argument('--date', required=True)
    a = ap.parse_args()
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>|<!--.*?-->', ' ', open(a.page).read(), flags=re.S)
    rows, lift = [], None
    pat = (r'id="run_id_(?P<id>\w+)".*?data-difficulty="(?P<d>\d+)".*?class="run_name[^"]*">\s*(?P<n>[^<]*)<'
           r'|class="lift_status_top">\s*<div>\s*<div[^>]*>(?P<l>[^<]+)<')
    for m in re.finditer(pat, s, re.S):
        if m['l']:
            lift = html.unescape(m['l']).strip()
        else:
            rows.append([html.unescape(m['n']).strip(), lift, int(m['d']), m['id']])
    json.dump({'source': 'https://www.sugarbowl.com/conditions', 'date': a.date, 'trails': rows}, open(a.out, 'w'),
              indent=0, ensure_ascii=False)
    print(len(rows), 'runs under', sorted({r[1] for r in rows if r[1]}))


if __name__ == '__main__':
    main()
