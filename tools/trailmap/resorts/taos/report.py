"""Taos: every trail on the resort's own list, into report.json, and its trail shapes drawn as a plan.

    curl -sSfL -A 'Mozilla/5.0' -o work/taos/lifts.html https://www.skitaos.com/lifts
    python3 -I tools/trailmap/resorts/taos/report.py work/taos/lifts.html --date 2026-12-30
    python3 -I tools/trailmap/resorts/taos/report.py work/taos/lifts.html --plan work/taos/plan.png

The page carries its lists in its script data ("winter": {"total", "data": [...]}): per trail a name, a difficulty and,
for most, a shape in longitude and latitude. There are no areas. "expert" is the map's black diamond and
"extreme-terrain" its two diamonds. Without --date it only prints what differs from report.json. --plan draws the
shapes with south up, as the map looks, to see whose a shared or unnamed stretch of the map is (names.py). Needs
Pillow for --plan.
"""
import argparse
import json
import math
import os
import re

RATING = {'easy': 'green', 'intermediate': 'blue', 'expert': 'black', 'extreme-terrain': 'double-black',
          'terrain-park': 'park', 'terrain-park-easy': 'park'}


def winter(path):
    text = ''.join(json.loads(f'"{c}"') for c in re.findall(
        r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', open(path, encoding='utf8').read()))
    lists = (json.JSONDecoder().raw_decode(text[m.end():])[0]['data'] for m in re.finditer(r'"winter":(?=\{"total":\d)', text))
    return next(d for d in lists if 'difficulty' in d[0])  # the page's lifts come the same way


def plan(rows, out):
    from PIL import Image, ImageDraw
    color = {'green': (0, 150, 60), 'blue': (0, 90, 200), 'black': (20, 20, 20), 'double-black': (150, 0, 90), 'park': (200, 120, 0)}
    shapes = []
    for r in rows:
        g = (r.get('trailAreaFeature') or {}).get('geometry') or {}
        c = g.get('coordinates') or []
        rings = [x for p in c for x in p] if g.get('type') == 'MultiPolygon' else [c] if g.get('type') == 'LineString' else c
        shapes += [(r['name'], color[RATING[r['difficulty']]], ring) for ring in rings if len(ring) > 2]
    xs, ys = [p[0] for s in shapes for p in s[2]], [p[1] for s in shapes for p in s[2]]
    k = math.cos(math.radians(sum(ys) / len(ys)))
    z = 2600 / ((max(xs) - min(xs)) * k)
    im = Image.new('RGB', (2640, round((max(ys) - min(ys)) * z) + 40), 'white')
    d = ImageDraw.Draw(im, 'RGBA')
    at = [(n, c, [(2600 - (p[0] - min(xs)) * k * z, (p[1] - min(ys)) * z) for p in ring]) for n, c, ring in shapes]
    for _n, c, q in at:
        d.polygon(q, fill=c + (60,), outline=c + (255,))
    for n, c, q in at:
        x, y = (sum(p[i] for p in q) / len(q) for i in (0, 1))
        d.text((x - 3 * len(n), y - 6), n, fill=c, stroke_width=2, stroke_fill='white')
    im.save(out)
    print(len({n for n, *_ in at}), 'trails with a shape ->', out)


a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('page')
a.add_argument('--date')
a.add_argument('--plan')
a = a.parse_args()
data = winter(a.page)
if a.plan:
    plan(data, a.plan)
rows = sorted([re.sub(r'^[^\w]+', '', t['name']).strip(), '', RATING[t['difficulty']]] for t in data)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')
have = json.load(open(out))['trails'] if os.path.exists(out) else []
print(len(rows), 'trails;', len(have), 'in report.json')
print('  only on the page, or other there:', [r for r in rows if r not in have] if have else 'all')
print('  only in report.json, or other there:', [r for r in have if r not in rows])
if a.date:
    with open(out, 'w') as f:
        f.write('{"_source": ' + json.dumps(f"the resort's trail list, the winter one its lifts page carries (name, no area, difficulty as the map's symbol), {a.date}")
                + ',\n "trails": [\n' + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in rows) + '\n]}\n')
