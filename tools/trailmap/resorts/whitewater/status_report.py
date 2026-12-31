"""Whitewater: the runs of the resort's lift and grooming status page, into report.json.

    curl -sSfL -A 'Mozilla/5.0' -o work/whitewater/status.html https://whitewatermountainresort.com/lift-grooming-status/
    python3 -I tools/trailmap/resorts/whitewater/status_report.py work/whitewater/status.html --date 2026-12-31

A table per side of the mountain (Raven, Summit, Glory; Nordic is left out), a row per run with its rating's icon. The page lists the
runs that get groomed, not the others. Without --date it only prints what differs from report.json.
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
for m in re.finditer(r'<h2 class="lifts-runs__lift__heading">(.*?)</h2>|<tr>\s*<td>\s*<svg class="difficulty-icon difficulty-icon--([a-z-]+)".*?</td>\s*<td>(.*?)</td>', t, re.S):
    text = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', m[1] or m[3])).split())
    if m[1]:
        area = text.split(' ')[0]
    elif area != 'Nordic':
        rows.append([text, area, m[2]])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')
have = json.load(open(out))['trails'] if os.path.exists(out) else []
print(len(rows), 'runs;', len(have), 'in report.json; icons', sorted({r[2] for r in rows}))
print('  only on the page, or other there:', [r for r in rows if r not in have] if have else 'all')
print('  only in report.json, or other there:', [r for r in have if r not in rows])
if a.date:
    with open(out, 'w') as f:
        f.write('{"_source": ' + json.dumps(f"the resort's lift and grooming status page (run, side, rating's icon), {a.date}")
                + ',\n "trails": [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
