"""Mont-Sainte-Anne's trail report as report.json: the rows its snow conditions page fills in from
https://mont-sainte-anne.com/refresh/refresh.php (plain curl), by side: each run's rating (its icon: green_easy,
blue_difficult, diamond, D_diamond) and whether it is a glade (a tree by its name).

    curl -sSL -A 'Mozilla/5.0' -o work/mont-sainte-anne/refresh.html 'https://mont-sainte-anne.com/refresh/refresh.php?lang=en'
    python3 -I tools/trailmap/resorts/mont-sainte-anne/status_report.py work/mont-sainte-anne/refresh.html \\
        --date 2026-12-31 --out tools/trailmap/resorts/mont-sainte-anne/report.json

Rows: [name, side, rating], ratings as feed_trails.py writes them (Green, Blue, Black, DoubleBlack); `glades`: the names
with a tree.
"""
import argparse
import html
import json
import re

RATING = {'green_easy': 'Green', 'blue_difficult': 'Blue', 'diamond': 'Black', 'D_diamond': 'DoubleBlack'}
LISTS = [('trails-day-element-msa', 'South Side'), ('trails-north-day-element-msa', 'North Side'),
         ('trails-west-day-element-msa', 'West Side')]  # (and the evening's, a part of the south's)

ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('page')
ap.add_argument('--date', required=True)
ap.add_argument('--out')
a = ap.parse_args()
page = open(a.page, encoding='utf-8', errors='replace').read().replace("\\'", "'")
rows, glades = [], []
for box, side in LISTS:
    part = page[page.index(f"getElementById('{box}').innerHTML"):]
    part = part[:part.index("getElementById('", 20)]
    for icon, name in re.findall(r'<div class="trail-diff">.*?/([\w-]+)\.svg".*?</div><div class="trail-name-list">(.*?)</div>', part):
        nm = ' '.join(html.unescape(re.sub(r'<[^>]+>', '', name)).split())
        rows.append([nm, side, RATING[icon]])
        if 'icon_glade_tree' in name:
            glades.append(nm)
print(len(rows), 'runs,', len(glades), 'glades', {s: sum(r[1] == s for r in rows) for _b, s in LISTS})
if a.out:
    source = f"mont-sainte-anne.com's snow conditions page (refresh/refresh.php), {a.date}: name, side, rating; glades: those with a tree"
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{"_source": ' + json.dumps(source, ensure_ascii=False) + ',\n "trails": [\n')
        f.write(',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows))
        f.write('\n ],\n "glades": ' + json.dumps(glades, ensure_ascii=False) + '}\n')
