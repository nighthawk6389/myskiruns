"""Revelstoke's Lifts & Grooming page as a report.json: every run it lists, the lift or stretch it lists it under and
its rating (the row's class: green, blue, black).

    curl -sSL -A Mozilla/5.0 https://www.revelstokemountainresort.com/mountain/conditions/lifts-grooming/ \
      -o work/revelstoke/report/page.html
    python3 -I tools/trailmap/reports/revelstoke_grooming.py work/revelstoke/report/page.html \
      --out tools/trailmap/resorts/revelstoke/report.json --date 2026-12-30
"""
import argparse
import html
import json
import re

SOURCE = ("Revelstoke's Lifts & Grooming page (revelstokemountainresort.com/mountain/conditions/lifts-grooming/), read "
          '{date}: the runs it reports on, the lift or stretch it lists them under and its rating')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page')
    ap.add_argument('--out', required=True)
    ap.add_argument('--date', required=True)
    a = ap.parse_args()
    rows, section = [], None
    for m in re.finditer(r'<h2>([^<]+)</h2>|run-difficulty ([a-z-]+)">.*?class="run-name">([^<]+)</td>',
                         open(a.page, encoding='utf-8').read(), re.S):
        if m.group(1):
            section = html.unescape(m.group(1)).strip()
        else:
            rows.append([html.unescape(m.group(3)).strip().replace('’', "'"), section, m.group(2)])
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(SOURCE.format(date=a.date)) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n ]\n}\n')
    print(f'{len(rows)} rows, {len({r[1] for r in rows})} sections')


if __name__ == '__main__':
    main()
