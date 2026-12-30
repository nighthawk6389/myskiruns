"""Bromont's trail report as report.json: the resort's detailed conditions page (plain curl, served whole) lists every
run under its side of the mountain with its number on the map and its rating's icons (ico-facile, ico-intermed,
ico-difficile, ico-tdifficile; ico-sousbois a glade). The uphill and snowshoe trails (letters for numbers) are left out.

  curl -sSL https://www.bromontmontagne.com/en/detailed-conditions/ -o work/bromont/site/conditions.html
  python3 -I tools/trailmap/resorts/bromont/status_report.py work/bromont/site/conditions.html \\
    --date 2026-12-30 --out tools/trailmap/resorts/bromont/report.json"""
import argparse
import html
import json
import re

ap = argparse.ArgumentParser()
ap.add_argument('page')
ap.add_argument('--date', required=True)
ap.add_argument('--out')
a = ap.parse_args()
page = open(a.page, encoding='utf-8').read()
page = page[page.index('id="recap-pistes"'):]
rows = []
for side in re.split(r'<div class="bloc_versant', page)[1:]:
    title = re.search(r'class="titre">([^<]*)<', side)
    for item in side.split('<div class="liste">')[1:]:
        number, name = (re.search(rf'class="{k}">([^<]*)<', item) for k in ('numero', 'nom'))
        icons = re.findall(r'class="ico-([a-z]+)"', item.split('class="numero"')[0])
        if title and name and number and number[1].strip().isdigit():
            row = [' '.join(html.unescape(name[1]).split()), html.unescape(title[1]).strip(), '/'.join(icons), number[1].strip()]
            if row not in rows:
                rows.append(row)
print(len(rows), 'runs')
if a.out:
    source = ("bromontmontagne.com's detailed conditions page (https://www.bromontmontagne.com/en/detailed-conditions/), "
              f'{a.date}: name, side, icons (facile, intermed, difficile, tdifficile; sousbois a glade), number; the uphill '
              'and snowshoe trails left out')
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{"source": ' + json.dumps(source, ensure_ascii=False) + ',\n "trails": [\n')
        f.write(',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
