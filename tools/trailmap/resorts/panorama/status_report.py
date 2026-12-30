"""Panorama: every run on the resort's daily snow report, into report.json.

    curl -sSL -A Mozilla/5.0 https://www.panoramaresort.com/panorama-today/daily-snow-report/ -o work/panorama/report.html
    python3 -I tools/trailmap/resorts/panorama/status_report.py work/panorama/report.html --date 2026-12-30

The "Trails" table: a heading row per part of the mountain ("Mile One", "Sun Bowl"), a row per run, groomed or not, with
its rating's icons (a circle, a square, a diamond, two diamonds). Without --date it only prints what differs from
report.json.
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
t = t[t.index('id="trails-info"'):]
t = t[:t.index('</table>')]
ICONS = {('circular',): 'green', ('square',): 'blue', ('diamond',): 'black', ('diamond', 'diamond'): 'double-black'}


def text(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


rows, area = [], ''
for tr in re.findall(r'<tr.*?</tr>', t, re.S):
    head = re.search(r'<td colspan="5">(.*?)</td>', tr, re.S)
    if head:
        area = text(head[1])
        continue
    td = re.findall(r'<td>(.*?)</td>', tr, re.S)
    if len(td) > 1:
        rows.append([text(td[0]), area, ICONS[tuple(re.findall(r'flaticon-(\w+)', td[1]))]])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')
have = json.load(open(out))['trails'] if os.path.exists(out) else []
print(len(rows), 'runs;', len(have), 'in report.json')
print('  only on the page, or other there:', [r for r in rows if r not in have] if have else 'all')
print('  only in report.json, or other there:', [r for r in have if r not in rows])
if a.date:
    with open(out, 'w') as f:
        f.write('{"_source": ' + json.dumps(f"the resort's daily snow report (run, part of the mountain, rating's icons), {a.date}")
                + ',\n "trails": [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
