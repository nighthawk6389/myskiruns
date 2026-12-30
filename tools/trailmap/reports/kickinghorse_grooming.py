"""Kicking Horse's grooming report as a report.json: every run it lists, the bowl it lists it under, its rating (the
row's symbol) and its number.

The report page fills its tables by script from refresh.php (plain curl):

    curl -sSL -A Mozilla/5.0 https://kickinghorseresort.com/refresh/refresh.php -o work/kicking-horse/report/refresh.html
    python3 -I tools/trailmap/reports/kickinghorse_grooming.py work/kicking-horse/report/refresh.html \
      --out tools/trailmap/resorts/kicking-horse/report.json --date 2026-12-30
"""
import argparse
import html
import json
import re

SOURCE = ("Kicking Horse's grooming report (kickinghorseresort.com/conditions/grooming-report), read {date}: every run, "
          'its number on the map, the bowl it lists it under and its rating')
BOWLS = {'bowlover': 'Bowl Over', 'crystalbowl': 'Crystal Bowl', 'feuzbowl': 'Feuz Bowl', 'lowermountain': 'Lower Mountain'}
RATING = {'green-circle': 'green', 'blue-square': 'blue', 'black-diamond': 'black', 'double-diamond': 'doubleblack',
          'double-black-diamond': 'doubleblack'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page')
    ap.add_argument('--out', required=True)
    ap.add_argument('--date', required=True)
    a = ap.parse_args()
    s = open(a.page, encoding='utf8', errors='replace').read()
    rows, unknown = [], set()
    for el, body in re.findall(r"getElementById\('(\w+)-element'\)\.innerHTML\s*=\s*\"(.*?)\";", s, re.S):
        for tr in re.findall(r'<tr>(.*?)</tr>', body, re.S):
            num, name = re.search(r"groomrunnum'>#?\s*([^<]*)<", tr), re.search(r"run-name'>([^<]*)<", tr)
            if not name:
                continue
            mark = [c for c in re.findall(r"<span class='([\w -]+)'></span>", tr) if 'glyphicon' not in c]
            if el not in BOWLS or not mark or mark[0] not in RATING:
                unknown.add((el, tuple(mark)))
            rows.append([' '.join(html.unescape(name.group(1)).split()).replace('’', "'"), BOWLS.get(el, el),
                         RATING.get(mark[0], mark[0]) if mark else '', num.group(1).strip()])
    assert rows, 'no runs in this page'
    with open(a.out, 'w', encoding='utf8') as f:
        f.write('{\n "_source": ' + json.dumps(SOURCE.format(date=a.date), ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n ]\n}\n')
    print(len(rows), 'runs ->', a.out, 'unknown:', sorted(unknown) or 'none')


if __name__ == '__main__':
    main()
