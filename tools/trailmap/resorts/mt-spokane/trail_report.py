"""Mt. Spokane's own trail list, from the tables of its trail map page (https://www.mtspokane.com/trail-maps, plain curl): each run under the
lift or lifts it is reported with. It gives no ratings: the third field is empty.

    curl -sS -A 'Mozilla/5.0' -o work/mt-spokane/src/trail-maps.html https://www.mtspokane.com/trail-maps
    python3 tools/trailmap/resorts/mt-spokane/trail_report.py work/mt-spokane/src/trail-maps.html > tools/trailmap/resorts/mt-spokane/report.json
"""
import html
import json
import re
import sys

LIFT = {'Vista Cruiser': 'vista-cruiser', 'Illuminator': 'illuminator-parkway', 'Hidden Treasure': 'hidden-treasure',
        "Beginner's Luck": 'beginners-luck', 'Northwood': 'northwood'}
page = open(sys.argv[1]).read()
out, lift = [], None
for head, row in re.findall(r'<h4[^>]*>(.*?)</h4>|<tr[^>]*>(.*?)</tr>', page, re.S):
    text = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', head or row)).replace('\u2019', "'").split())
    if head:
        lift = next((v for k, v in LIFT.items() if text.startswith(k + ', Chair')), None)
        continue
    cells = [' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', c)).replace('\u2019', "'").split())
             for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', row, re.S)]
    if lift and len(cells) == 3 and cells[1] in ('Open', 'Closed'):
        out.append([cells[0], lift, ""])
print('{"_source": "the trail report on https://www.mtspokane.com/trail-maps, 2027-01-01",\n "trails": [\n  '
      + ',\n  '.join(json.dumps(r, ensure_ascii=False) for r in out) + '\n ]}')
