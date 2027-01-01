"""Mont Orford's list of runs, as report.json: its conditions page (https://montorford.com/fr-ca/hiver/conditions-ski/).

    curl -sSL -A 'Mozilla/5.0' -o work/mont-orford/conditions-ski.html https://montorford.com/fr-ca/hiver/conditions-ski/
    python3 -I tools/trailmap/resorts/mont-orford/trail_report.py work/mont-orford/conditions-ski.html \\
        --source "..." --out tools/trailmap/resorts/mont-orford/report.json

Rows: [name, number, area, rating, kind], the rating as names.py has it, the kind "glade" (Sous-bois), "park" or "".
"""
import argparse
import html
import json
import re

RATING = {'Facile': 'green', 'Difficile': 'blue', 'Très difficile': 'black', 'Extrêmement difficile': 'expert'}
KIND = {'Sous-bois': 'glade', 'Parc à neige': 'park'}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    page = open(a.page, encoding='utf-8').read()
    rows, area = [], None
    for m in re.finditer(r'<h2 class="title">\s*<span class="text">([^<]+)|<li class="item track">(.*?)</h4>(.*?)</ul>', page, re.S):
        if m[1]:
            area = html.unescape(m[1]).strip()
            continue
        name = html.unescape(re.search(r'class="name">([^<]*)', m[2])[1]).strip()
        tips = [html.unescape(t) for t in re.findall(r'data-tippy="([^"]*)"', m[3])]
        rating, number = next((RATING[t] for t in tips if t in RATING), None), re.search(r'class="number">\s*(\d+)', m[3])
        if rating:  # the lifts, in the same list, have none
            rows.append([name, int(number[1]) if number else None, area, rating, next((KIND[t] for t in tips if t in KIND), '')])
    with open(a.out, 'w', encoding='utf-8') as f:
        body = ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows)
        f.write(f'{{\n "_source": {json.dumps(a.source, ensure_ascii=False)},\n "trails": [\n{body}\n ]\n}}\n')
    print(f'{len(rows)} runs -> {a.out}')


if __name__ == '__main__':
    main()
