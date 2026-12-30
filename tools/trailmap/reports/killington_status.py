"""Killington's and Pico's lifts-and-trails status page -> rows of [name, area, rating].

    curl -sSL -A Mozilla/5.0 https://killington.com/lifts-and-trails-status -o work/killington/report/status.html
    python3 -I tools/trailmap/reports/killington_status.py work/killington/report/status.html \
        --out tools/trailmap/resorts/killington/report.json --source "killington.com/lifts-and-trails-status, <date>"

One `trail-row` per trail (data-type, data-difficulty; the name in its trail-name span) under the heading of its area.
"""
import argparse
import collections
import html
import json
import re

ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
ap.add_argument('page')
ap.add_argument('--out')
ap.add_argument('--source', default='')
a = ap.parse_args()
t = open(a.page, encoding='utf8').read()
rows, area = [], ''
for m in re.finditer(r'<h([1-6])[^>]*>(.*?)</h\1>|<div class="[^"]*trail-row[^"]*"([^>]*)>(.*?)<span class="trail-name">(.*?)</span>', t, re.S):
    if m.group(1):
        area = html.unescape(re.sub(r'<[^>]+>|\s+', ' ', m.group(2))).strip()
        area = re.sub(r'\s+', ' ', area)
        continue
    d = dict(re.findall(r'data-([a-z-]+)="([^"]*)"', m.group(3)))
    rows.append([html.unescape(re.sub(r'<[^>]+>', '', m.group(5))).strip(), area, d.get('difficulty', ''), d.get('type', '')])
print(collections.Counter((r[1], r[3]) for r in rows))
if a.out:
    open(a.out, 'w').write('{"_source": ' + json.dumps(a.source) + ',\n "trails": [\n  '
                           + ',\n  '.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
else:
    for r in rows:
        print(r)
