"""Lake Louise: the resort's run list (runs.json) from the feed its status page loads.

    curl -sSfL -A Mozilla/5.0 -o work/lake-louise/ski-data.xml https://status.skilouise.com/api/ski-data
    python3 -I tools/trailmap/resorts/lake-louise/run_list.py work/lake-louise/ski-data.xml [--date 2026-12-30]

Every run is an element with its number on the map (id), its name and its difficulty, under its area's. Without --date it
only prints what differs from runs.json; with it, runs.json is written.
"""
import argparse
import json
import os
import xml.etree.ElementTree as ET

RATING = {'easiest': 'green', 'beginner': 'green', 'easier': 'green', 'intermediate': 'blue', 'advanced': 'black',
          'expert': 'doubleblack'}
a = argparse.ArgumentParser()
a.add_argument('feed')
a.add_argument('--date')
a = a.parse_args()
data = open(a.feed, 'rb').read()
if b'<!DOCTYPE' in data or b'<!ENTITY' in data:
    raise SystemExit('the feed declares entities: not read')
rows = []


def walk(e, area):
    for c in e:
        if 'difficulty' in c.attrib and 'id' in c.attrib:
            rows.append([int(c.attrib['id']), c.attrib['name'].strip(), RATING[c.attrib['difficulty']], area])
        else:
            walk(c, c.attrib.get('name', area))


walk(ET.fromstring(data), '')
rows.sort()
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'runs.json')
have = json.load(open(out))['runs'] if os.path.exists(out) else []
print(len(rows), 'runs;', len(have), 'in runs.json')
print('  only in the feed, or other there:', [r for r in rows if r not in have])
print('  only in runs.json, or other there:', [r for r in have if r not in rows])
if a.date:
    note = f"the run list www.skilouise.com's status page loads (number, name, rating, area), {a.date}"
    with open(out, 'w') as f:
        f.write('{"_source": ' + json.dumps(note) + ',\n "runs": [\n')
        f.write(',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
