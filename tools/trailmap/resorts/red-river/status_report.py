"""Red River's trail report as report.json, and its interactive map against the built lines: both are on its snow report page.

    curl -sSL -A 'Mozilla/5.0' -o work/red-river/snow.html \\
        https://www.redriverskiarea.com/winter/winter-mountain/snow-report/
    python3 -I tools/trailmap/resorts/red-river/status_report.py work/red-river/snow.html \\
        --date 2026-12-31 --out tools/trailmap/resorts/red-river/report.json
    python3 -I tools/trailmap/resorts/red-river/status_report.py work/red-river/snow.html --check    # after prepare.py

Rows: [name, '', rating], ratings as feed_trails.py writes them (Green, Blue, Black, TerrainPark; the page puts its one glade under
a heading of its own, Glades: null). The page has no areas.

--check: the interactive map draws each run as a path under its name over the front's and the backside's paintings, by hand, a few
points off the printed lines. Each path against every run's line of ours (the mean distance, the larger of the two ways): the
nearest should be the one of its own name.
"""
import argparse
import collections
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../..')]
RATING = {'easiest': 'Green', 'more-difficult': 'Blue', 'most-difficult': 'Black', 'terrain': 'TerrainPark', 'glades': None}
MAPS = {'front-side': ('trailmap-1-2-view-trails', 2000 / 1116), 'backside': ('trailmap-2-3-view-trails', 2000 / 1798)}


def key(n):
    return re.sub(r'[^A-Z0-9]', '', n.upper())


def path(d, shift):
    """An SVG path's points (it uses M, L, C and Z only), moved by its transform."""
    t, out, i, op = re.findall(r'[A-Za-z]|-?\d*\.?\d+(?:e-?\d+)?', d), [], 0, None
    while i < len(t):
        if t[i].isalpha():
            op, i = t[i], i + 1
            assert op in 'MLCZ', op
            continue
        n = 6 if op == 'C' else 2
        v = [float(x) for x in t[i:i + n]]
        i += n
        a = out[-1] if out else None
        out += [tuple(v)] if n == 2 else [
            tuple((1 - s) ** 3 * a[k] + 3 * (1 - s) ** 2 * s * v[k] + 3 * (1 - s) * s * s * v[2 + k] + s ** 3 * v[4 + k] for k in (0, 1))
            for s in [j / 12 for j in range(1, 13)]]
    return [(x + shift[0], y + shift[1]) for x, y in out]


def check(page, names):
    import resort
    from join_names import along, away, cut
    root = os.path.abspath(os.environ.get('RED_RIVER_WORK', os.path.join(HERE, '../../../../work/red-river')))
    for panel, (group, k) in MAPS.items():
        at = page.index(f'<g id="{group}"')
        drawn = collections.defaultdict(list)
        for tag in re.findall(r'<path\b[^>]*>', page[at:page.index('<g id="', at + 10)]):
            a = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
            shift = [float(v) for v in re.findall(r'-?[\d.]+', a['transform'])[4:6]]
            drawn[names[a['id']]].append([(x / k, y / k) for x, y in path(a['d'], shift)])
        _pdf, box, _s, _w = resort.PAGE[panel]
        ours = collections.defaultdict(list)
        with open(os.path.join(root, panel, 'pieces.json')) as f:
            for p in json.load(f)['polylines']:
                ours[p['name']].append([(x * box[2] / 100, y * box[3] / 100) for x, y in p['points']])

        def apart(lines, by):  # how far the lines lie from the nearest of the others, on average
            pts = [q for p in lines for v in range(0, max(1, int(along(p)[1][-1])), 4) for q in cut(p, v, v + 0.5)[:1]]
            pts = [q for q in pts if box[0] <= q[0] <= box[2] and box[1] <= q[1] <= box[3]]
            return sum(min(away(q, p)[0] for p in by) for q in pts) / len(pts)
        by_key, alike, off = {key(n): n for n in ours}, 0, []
        for nm, lines in sorted(drawn.items()):
            mine = by_key.get(key(nm))
            near = sorted((max(apart(lines, v), apart(v, lines)), n) for n, v in ours.items())
            d = next((d for d, n in near if n == mine), None)
            if near[0][1] == mine:
                alike += 1
                off.append((d, mine))
            else:
                print(f'  {panel}: {nm} runs nearest {near[0][1]} ({near[0][0]:.0f} pt), ours is {d and round(d)} pt off')
        off.sort()
        print(f'  {panel}: {alike} of {len(drawn)} paths run nearest our line of their name, {off[len(off) // 2][0]:.0f} pt off in the '
              f'middle one, at most {off[-1][0]:.0f} ({off[-1][1]}); ours with no path:',
              sorted(n for n in ours if key(n) not in {key(d) for d in drawn}) or 'none')


ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('page')
ap.add_argument('--date')
ap.add_argument('--out')
ap.add_argument('--check', action='store_true')
a = ap.parse_args()
page = open(a.page, encoding='utf-8', errors='replace').read()
rows, names = {}, {}
for pid, nm, kind in re.findall(r'data-path-id="#([^"]+)"\s+data-name="([^"]*)"[^>]*?data-difficulty="([^"]*)"', page):
    nm = html.unescape(nm).replace('’', "'").strip()
    names[pid] = nm
    if kind in RATING:
        rows[nm] = RATING[kind]
print(len(rows), 'runs', dict(collections.Counter(str(r) for r in rows.values())))
if a.out:
    source = f"redriverskiarea.com's snow report page, {a.date}: name, area (none), rating"
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{"_source": ' + json.dumps(source, ensure_ascii=False) + ',\n "trails": [\n')
        f.write(',\n'.join('  ' + json.dumps([n, '', r], ensure_ascii=False) for n, r in rows.items()))
        f.write('\n ]}\n')
if a.check:
    check(page, names)
