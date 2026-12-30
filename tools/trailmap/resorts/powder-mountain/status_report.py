"""Powder Mountain's trail report from its conditions page (powdermountain.com/conditions, plain curl): every trail under
the lift, the park or the adventure terrain the page lists it by, with its rating.

    curl -sSL -A Mozilla/5.0 https://powdermountain.com/conditions -o work/powder-mountain/site/conditions.html
    python3 -I tools/trailmap/resorts/powder-mountain/status_report.py work/powder-mountain/site/conditions.html \\
        [--out tools/trailmap/resorts/powder-mountain/report.json --source "..."]

Rows [name, heading, rating]: green, blue, black or double-black. A trail under two headings has a row for each.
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
RATING = {'circle': 'green', 'square': 'blue', '24': 'black', '24.72': 'double-black'}
page = open(a.page, errors='replace').read()
page = re.sub(r'<script.*?</script>', '', page, flags=re.S)
rows, head = [], None
for m in re.finditer(r'status_liftName\w*">([^<]*)<|status_trailIcon\w*"[^>]*>(.*?)</span>\s*'
                     r'<span class="status_trailLabel\w*">\s*<span class="status_trailName\w*">([^<]*)<', page, re.S):
    if m.group(1) is not None:
        head = html.unescape(m.group(1)).strip()
        continue
    # green and blue are styled spans, the diamonds SVGs 24 and 24.72 units wide; the terrain park has no icon
    icon = re.search(r'status_(circle|square)__|viewBox="0 0 (24|24\.72) ', m.group(2))
    rows.append([html.unescape(m.group(3)).strip().replace('’', "'"), head.replace('’', "'"),
                 RATING[icon.group(1) or icon.group(2)] if icon else ''])
if a.out:
    json.dump({'_source': a.source, 'trails': rows}, open(a.out, 'w'), indent=0, ensure_ascii=False)
print(len(rows), 'rows,', len({r[0] for r in rows}), 'names')
for r in rows:
    print(*r, sep=' | ')
