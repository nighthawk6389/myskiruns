"""Lookout Pass's snow report (https://skilookout.com/snow-report/, plain curl) as report.json: every trail with the lift it is listed under
and its rating's symbol, "park" for the three terrain parks.

    curl -sSL -A 'Mozilla/5.0' -o work/lookout-pass/src/snow-report.html https://skilookout.com/snow-report/
    python3 -I tools/trailmap/resorts/lookout-pass/trail_report.py work/lookout-pass/src/snow-report.html > tools/trailmap/resorts/lookout-pass/report.json
"""
import html
import json
import re
import sys

LIFT = {'1': 'peak-1', '2': 'timberwolf', '3': 'northstar', '4': 'success', '5': 'eagle-peak'}
RATING = {'green-circle': 'green', 'blue-square': 'blue', 'black-diamond': 'black', 'park': 'park'}
page = open(sys.argv[1], errors='replace').read()
out, lift = [], None
for head, row in re.findall(r'<h4>(Chair \d:.*?)</h4>|<tr class="slope-row">(.*?)</tr>', page, re.S):
    if head:
        lift = LIFT[head[6]]
        continue
    name = html.unescape(re.search(r'class="trail-name">(.*?)</td>', row, re.S)[1]).replace('\u2019', "'").strip()
    marks = [v for v in re.findall(r'class="difficulty-symbol ([\w-]+)"', row)]
    out.append([name, lift, '/'.join(RATING.get(v, v) for v in marks)])
print('{"_source": "the snow report, https://skilookout.com/snow-report/, 2027-01-01",\n "trails": [\n  '
      + ',\n  '.join(json.dumps(r, ensure_ascii=False) for r in out) + '\n ]}')
