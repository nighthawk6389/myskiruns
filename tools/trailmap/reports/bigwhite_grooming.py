"""Big White's grooming report as a report.json: every run it lists, the lift it lists it under and its rating (the
row's icon: green, blue, black, double black, park).

    curl -sSL -A Mozilla/5.0 https://www.bigwhite.com/mountain-conditions/grooming-report -o work/big-white/report/page.html
    python3 -I tools/trailmap/reports/bigwhite_grooming.py work/big-white/report/page.html \
      --out tools/trailmap/resorts/big-white/report.json --date 2026-12-30
"""
import argparse
import html
import json
import re

SOURCE = ("Big White's grooming report (bigwhite.com/mountain-conditions/grooming-report), read {date}: every run, the "
          'lift it lists it under and its rating')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page')
    ap.add_argument('--out', required=True)
    ap.add_argument('--date', required=True)
    a = ap.parse_args()
    rows, lift = [], None
    text = open(a.page, encoding='utf-8').read()
    for m in re.finditer(r'<strong style="font-size:120%">([^<]+)</strong>|class="row run-line">.*?grooming/(\w+?)(?:_run)?\.png"'
                         r'.*?run-name">\s*([^<]+?)\s*<', text, re.S):
        if m.group(1):
            lift = re.sub(r'\s*\(.*', '', html.unescape(m.group(1))).replace('’', "'").strip()
        else:
            rows.append([re.sub(r'\s+', ' ', html.unescape(m.group(3))).replace('’', "'"), lift, m.group(2)])
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(SOURCE.format(date=a.date)) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n ]\n}\n')
    print(f'{len(rows)} rows, {len({r[1] for r in rows})} lifts, ratings {sorted({r[2] for r in rows})}')


if __name__ == '__main__':
    main()
