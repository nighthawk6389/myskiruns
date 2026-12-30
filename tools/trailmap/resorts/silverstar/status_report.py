"""SilverStar: every alpine trail on the resort's lift and trail status page, into report.json.

    node tools/trailmap/reports/fetch_page.cjs \\
        https://www.skisilverstar.com/the-mountain/weather-conditions/lift-trail-status/ work/silverstar/status_net
    python3 -I tools/trailmap/resorts/silverstar/status_report.py work/silverstar/status_net/page.html --date 2026-12-30

The page fills its tables by script, so it is saved from a browser. A panel per sector ("Comet - Alpine Trails",
"Silver Queen - Beginner Area", "Terrain Parks"), a row per trail with its rating's icon ("black-" is the double diamond). Without --date it only prints what differs from report.json.
"""
import argparse
import html
import json
import os
import re

a = argparse.ArgumentParser()
a.add_argument('page')
a.add_argument('--date')
a = a.parse_args()
t = open(a.page, encoding='utf8').read()
rows, area = [], ''
for m in re.finditer(r'>\s*([^<>]+?) - (?:Alpine Trails|Beginner Area)\s*<|>\s*(Terrain Parks)\s*<|<tr><td class="name">(.*?)</td>(.*?)</tr>', t, re.S):
    if m[1] or m[2]:
        area = html.unescape(m[1] or m[2]).strip()
        continue
    if 'class="difficulty"' not in m[4]:
        continue  # a lift
    icon = re.search(r'difficulty-level-([a-z-]+)', m[4])
    name = html.unescape(re.sub(r'<[^>]+>', '', m[3])).strip()
    rows.append([name, area, {'black-': 'double-black'}.get(icon[1], icon[1]) if icon else ''])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')
have = json.load(open(out))['trails'] if os.path.exists(out) else []
print(len(rows), 'trails;', len(have), 'in report.json; icons', sorted({r[2] for r in rows}))
print('  only on the page, or other there:', [r for r in rows if r not in have] if have else 'all')
print('  only in report.json, or other there:', [r for r in have if r not in rows])
if a.date:
    with open(out, 'w') as f:
        f.write('{"_source": ' + json.dumps(f"the resort's lift and trail status page (name, sector, rating's icon), {a.date}")
                + ',\n "trails": [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
