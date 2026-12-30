"""Bretton Woods' trail report from its page (brettonwoods.com/snow-trail-report, plain curl): every alpine trail and
glade under its heading with its rating, open or not.

    curl -sSL -A Mozilla/5.0 https://www.brettonwoods.com/snow-trail-report -o work/bretton-woods/site/snow-trail-report.html
    python3 -I tools/trailmap/resorts/bretton-woods/status_report.py work/bretton-woods/site/snow-trail-report.html \\
        [--out tools/trailmap/resorts/bretton-woods/report.json --source "..."]

Rows [name, heading, rating]: green, blue, black or double-black. The Nordic report on the same page is left out.
"""
import argparse
import html
import json
import re

ap = argparse.ArgumentParser()
ap.add_argument('page')
ap.add_argument('--out')
ap.add_argument('--source', default='')
a = ap.parse_args()
RATING = {'trail-circle': 'green', 'trail-square': 'blue', 'trail-diamond': 'black', 'trail-two-diamond': 'double-black'}
page = open(a.page, errors='replace').read()
rows, area = [], None
for m in re.finditer(r'aria-label="([^"]+?) \d+/\d+"|trail-reports__table-item--ability">(.*?)</div>\s*'
                     r'<div class="trail-reports__table-item--name">(.*?)</div>', page, re.S):
    if m.group(1):
        area = html.unescape(m.group(1))
        if area.startswith('Ammonoosuc'):  # the first Nordic trail system: the alpine report ends here
            break
    else:
        icon = re.search(r'#(trail-[a-z-]+)"', m.group(2))
        name = html.unescape(re.sub(r'<[^>]+>', '', m.group(3))).strip().replace('’', "'")
        rows.append([name, area, RATING.get(icon and icon.group(1), icon and icon.group(1))])
if a.out:
    json.dump({'_source': a.source, 'trails': rows}, open(a.out, 'w'), indent=0, ensure_ascii=False)
print(len(rows), 'rows')
for r in rows:
    print(*r, sep=' | ')
