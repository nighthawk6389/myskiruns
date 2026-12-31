"""Monarch Mountain: the runs of the resort's snow report, into report.json.

    curl -sSfL -A 'Mozilla/5.0' -o work/monarch/conditions.html https://skimonarch.com/conditions/
    python3 -I tools/trailmap/resorts/monarch/trail_report.py work/monarch/conditions.html --date 2026-12-31

A tab per part of the mountain, a table in each, a row per run with its rating drawn as an icon: a green circle, a blue square, a black
diamond, an orange ellipse for a terrain park, a picture "Expert Only". Without --date it only prints what differs from report.json.
"""
import argparse
import html
import json
import os
import re

ICONS = [('<circle', 'green'), ('<rect', 'blue'), ('<path', 'black'), ('<ellipse', 'park'), ('alt="Expert Only"', 'expert')]

a = argparse.ArgumentParser()
a.add_argument('page')
a.add_argument('--date')
a = a.parse_args()
t = open(a.page, encoding='utf8').read()
rows = []
for tab in re.split(r'<div class="vc_tta-panel" id="[^"]*"', t)[1:]:
    area = html.unescape(re.search(r'vc_tta-title-text">([^<]*)<', tab)[1]).strip()
    for table in re.findall(r'<table class="trails-table">.*?</table>', tab, re.S):
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', table, re.S):
            td = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
            if len(td) < 4:
                continue
            name = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', td[0])).split()).replace('\u2019', "'").replace('( ', '(').replace(' )', ')')
            rows.append([name, area, next(r for mark, r in ICONS if mark in td[1])])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')
have = json.load(open(out))['trails'] if os.path.exists(out) else []
print(len(rows), 'runs;', len(have), 'in report.json; ratings', {r: sum(x[2] == r for x in rows) for _m, r in ICONS})
print('  only on the page, or other there:', [r for r in rows if r not in have] if have else 'all')
print('  only in report.json, or other there:', [r for r in have if r not in rows])
if a.date:
    with open(out, 'w') as f:
        f.write('{"_source": ' + json.dumps(f"the resort's snow report, skimonarch.com/conditions/ (run, part of the mountain, icon), {a.date}")
                + ',\n "trails": [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
