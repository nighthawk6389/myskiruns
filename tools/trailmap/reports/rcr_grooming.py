"""The grooming reports of the Resorts of the Canadian Rockies (Kicking Horse, Fernie; Nakiska's open runs report) as a
report.json: every run a report lists, the bowl it lists it under, its rating (the row's symbol) and its number on the map.

The report page fills its tables by script from refresh.php (plain curl):

    curl -sSL -A Mozilla/5.0 https://kickinghorseresort.com/refresh/refresh.php -o work/kicking-horse/report/refresh.html
    python3 -I tools/trailmap/reports/rcr_grooming.py kicking-horse work/kicking-horse/report/refresh.html \\
      --out tools/trailmap/resorts/kicking-horse/report.json --date 2026-12-30

Nakiska's open runs report has its tables on the page itself, each under its bowl's title, and lists only the runs open
that day (its grooming report, only those groomed).
"""
import argparse
import html
import json
import re

SOURCE = ("{name}'s grooming report ({page}), read {date}: every run, "
          'its number on the map, the bowl it lists it under and its rating')
OPEN = SOURCE.replace('grooming report', 'open runs report').replace('every run,', 'every run open that day,')
# per resort: its name, its report's page, and its tables (the element each is written into) by bowl
RESORTS = {
    'kicking-horse': ('Kicking Horse', 'kickinghorseresort.com/conditions/grooming-report', {
        'bowlover-element': 'Bowl Over', 'crystalbowl-element': 'Crystal Bowl', 'feuzbowl-element': 'Feuz Bowl',
        'lowermountain-element': 'Lower Mountain'}),
    'fernie': ('Fernie', 'skifernie.com/conditions/grooming-report', {
        'siberia-element-fernie': 'Siberia Bowl', 'timber-element-fernie': 'Timber Bowl',
        'currie-element-fernie': 'Currie Bowl', 'lizard-element-fernie': 'Lizard Bowl',
        'cedar-element-fernie': 'Cedar Bowl', 'lowermountain-element-fernie': 'Lower Mountain'}),
    'nakiska': ('Nakiska', 'skinakiska.com/conditions/open-runs-report', {'Nakiska': 'Nakiska', 'Monster Glades': 'Monster Glades'}),
}
RATING = {'green-circle': 'green', 'blue-square': 'blue', 'black-diamond': 'black', 'double-diamond': 'doubleblack',
          'double-black-diamond': 'doubleblack', 'blue-square-black-diamond': 'blueblack'}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('resort', choices=RESORTS)
    ap.add_argument('page')
    ap.add_argument('--out', required=True)
    ap.add_argument('--date', required=True)
    a = ap.parse_args()
    s = open(a.page, encoding='utf8', errors='replace').read()
    name, page, bowls = RESORTS[a.resort]
    rows, unknown = [], set()
    tables = re.findall(r"getElementById\('([\w-]+)'\)\.innerHTML\s*=\s*\"(.*?)\";", s, re.S)
    on_page = [] if tables else re.findall(r"bowl-title'>([^<]*)<(.*?)</table>", s, re.S)
    for el, body in tables or on_page:
        for tr in re.findall(r'<tr>(.*?)</tr>', body, re.S):
            num, run = re.search(r"groomrunnum'>#?\s*([^<]*)<", tr), re.search(r"run-name'>([^<]*)<", tr)
            if not run:
                continue
            mark = [c for c in re.findall(r"<span class='([\w -]+)'></span>", tr) if 'glyphicon' not in c]
            if el not in bowls or not mark or mark[0] not in RATING:
                unknown.add((el, tuple(mark)))
            rows.append([' '.join(html.unescape(run.group(1)).split()).replace('’', "'"), bowls.get(el, el),
                         RATING.get(mark[0], mark[0]) if mark else '', num.group(1).strip()])
    assert rows, 'no runs in this page'
    with open(a.out, 'w', encoding='utf8') as f:
        f.write('{\n "_source": ' + json.dumps((OPEN if on_page else SOURCE).format(name=name, page=page, date=a.date), ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n ]\n}\n')
    print(len(rows), 'runs ->', a.out, 'unknown:', sorted(unknown) or 'none')


if __name__ == '__main__':
    main()
