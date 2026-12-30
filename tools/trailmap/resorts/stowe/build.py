"""Stowe: the map image and the app's data for the 2026-27 edition, from its PDF and last season's record.

    python3 tools/trailmap/resorts/stowe/build.py      # regen.sh runs it

The 2025-26 data came from parallel readers on numbered tiles and a person's review of every trail; what they named and
drew is the record, kept as it was in last_season.json here ({"lines": linePolylines.json, "proposals":
trailProposals.json, "reviews": trailReviews.json}, on a 4325x2553 image). The 2026-27 PDF prints the same artwork
under a taller sky and a wider page: at SCALE its lines lie on last season's within 1 px, moved by SHIFT (Crossover's by the gondola within 4). So:

- Image: the page inside CLIP: last season's frame, less the strips of bare paper it would have at the left (2 pt) and
  the foot (6 pt).
- Lines: the PDF's own strokes, each given the id its line had last season, cut where last season's were. A line that
  is new, gone or elsewhere stops the build unless MOVED says so.
- Proposals and reviews: last season's, their points moved with the frame, and ADDED's, this map's new names. A person's review of this map made since
  (another time in src/data/resorts/stowe/trailReviews.json) stays and outranks last season's.

Writes $STOWE_WORK/map.png and src/data/resorts/stowe/{linePolylines,trailProposals,trailReviews}.json; then
`npm run trails:apply -- --resort stowe` (regen.sh) draws the overlays.
"""
import json
import math
import os
import subprocess
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
W = os.path.abspath(os.environ.get('STOWE_WORK', os.path.join(REPO, 'work/stowe')))
PDF = os.path.join(W, 'stowe_2026-27.pdf')
DATA = os.path.join(REPO, 'src/data/resorts/stowe')

SCALE = 2.9361923                     # px per PDF point: last season's px (editions_diff.py)
CLIP = (24, 76.9, 1494.9, 940)        # PDF points
OLD = (4325, 2553)                    # last season's image, px
SHIFT = (6.106, 0)                     # this image's top left corner on last season's, px
COLORS = {'black': ['0.14,0.12,0.13', '0.14,0.12,0.12'], 'blue': ['0,0.61,0.86'], 'green': ['0,0.65,0.31', '0,0.65,0.32'],
          'freestyle': ['0.98,0.63,0.1', '0.98,0.64,0.1']}
NEAR = 4                              # px: the same line in both editions
# last season's id -> why its line is elsewhere on this map
MOVED = {153: 'the unnamed green spur from Crossover to the Gondola Base, redrawn past the Midway Park sign'}

# printed for the first time on this map: id -> its proposal, a label marker's place in px (an area, no line)
ADDED = {'midway-park': {'at': (2372, 1240), 'mapName': 'MIDWAY PARK',
                         'note': 'an orange freestyle area by the gondola, "Midway Hike Terrain Park" on the status page'}}


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n)) if n else 0
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def off(q, line):
    """How far q's farthest point is from the line."""
    return max(min((seg_dist(p, a, b) for a, b in zip(line, line[1:])), default=math.inf) for p in q)


def length(q):
    return sum(math.dist(a, b) for a, b in zip(q, q[1:]))


def cut(q, at):
    """q in two at its point nearest `at`."""
    k = min(range(len(q) - 1), key=lambda i: seg_dist(at, q[i], q[i + 1]))
    (ax, ay), (bx, by) = q[k], q[k + 1]
    n = (bx - ax) ** 2 + (by - ay) ** 2
    t = max(0, min(1, ((at[0] - ax) * (bx - ax) + (at[1] - ay) * (by - ay)) / n)) if n else 0
    p = (ax + t * (bx - ax), ay + t * (by - ay))
    a, b = q[:k + 1] + [p], [p] + q[k + 1:]
    return [[u for i, u in enumerate(s) if not i or math.dist(u, s[i - 1]) > 1e-6] for s in (a, b)]


def main():
    last = json.load(open(os.path.join(HERE, 'last_season.json')))
    pix = pymupdf.open(PDF)[0].get_pixmap(clip=pymupdf.Rect(*CLIP), matrix=pymupdf.Matrix(SCALE, SCALE), alpha=False)
    pix.save(os.path.join(W, 'map.png'))
    w, h = pix.width, pix.height

    def px(p):  # last season's percent -> px of this image
        return (p[0] * OLD[0] / 100 - SHIFT[0], p[1] * OLD[1] / 100 - SHIFT[1])

    def pct(p):
        return [round(100 * p[0] / w, 2), round(100 * p[1] / h, 2)]

    out = os.path.join(W, 'pieces.json')
    cmd = ['python3', os.path.join(REPO, 'tools/trailmap/extract_pdf_vectors.py'), PDF, '--clip', ','.join(map(str, CLIP)),
           '--scale', str(SCALE), '--min-width', '0.6', '--max-width', '0.66', '--out', out]
    for cls, colours in COLORS.items():
        for c in colours:
            cmd += ['--color', f'{cls}={c}']
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)
    new = [(p['cls'], [(x * w / 100, y * h / 100) for x, y in p['points']]) for p in json.load(open(out))['polylines']]

    old = {p['id']: (p['cls'], [px(q) for q in p['points']]) for p in last['lines']['polylines']}
    pieces, extra = {}, []
    for cls, q in new:
        # last season's lines lying along this one, in the order they follow each other
        ids = [i for i, (c, o) in old.items() if c == cls and i not in pieces and off(o, q) < NEAR and length(o) > 1.5]
        parts, todo = [q], sorted(ids, key=lambda i: -length(old[i][1]))
        for i in todo[1:]:  # cut where last season's lines meet
            o = old[i][1]
            for end in (o[0], o[-1]):
                parts = [s for part in parts for s in (cut(part, end) if off([end], part) < NEAR else [part]) if length(s) > 1.5]
        for i in todo:
            hit = [s for s in parts if off(s, old[i][1]) < NEAR and abs(length(s) - length(old[i][1])) < 2 * NEAR]
            if len(hit) == 1:
                pieces[i] = (cls, hit[0])
                parts.remove(hit[0])
        extra += [(cls, s) for s in parts]
    gone = [i for i in old if i not in pieces and length(old[i][1]) > 1.5]
    for i in [i for i in gone if i in MOVED]:
        near = min(extra, key=lambda e: math.inf if e[0] != old[i][0] else abs(length(e[1]) - length(old[i][1])))
        pieces[i] = near
        extra.remove(near)
        gone.remove(i)
    if gone or extra:
        sys.exit(f'not the lines of last season: gone {gone}, new {[(c, [tuple(map(round, s[0])), tuple(map(round, s[-1]))]) for c, s in extra]}')
    # a 1 px speck (171: what a cut left of Goat's line, Lower Goat's by the review) comes along as it was
    pieces.update({i: old[i] for i in old if i not in pieces})
    doc = {k: v for k, v in last['lines'].items() if k != 'polylines'}
    doc['polylines'] = [{'id': i, 'cls': pieces[i][0], 'lengthPx': round(length(pieces[i][1])), 'points': [pct(p) for p in pieces[i][1]]}
                        for i in sorted(pieces)]
    json.dump(doc, open(f'{DATA}/linePolylines.json', 'w'))

    props = json.loads(json.dumps(last['proposals']))
    for t in props['trails'].values():
        if 'label' in t:
            t['label'] = pct(px(t['label']))
    for t, a in ADDED.items():
        props['trails'][t] = {'noLine': True, 'label': pct(a['at']), 'confidence': 'high', 'mapName': a['mapName'], 'note': a['note']}
    json.dump(props, open(f'{DATA}/trailProposals.json', 'w'), indent=1, ensure_ascii=False)

    reviews = json.loads(json.dumps(last['reviews']))
    for r in reviews['reviews'].values():
        r['drawn'] = [[round(x - SHIFT[0]), round(y - SHIFT[1])] for x, y in r['drawn']]
        if 'labelAt' in r:
            r['labelAt'] = pct(px(r['labelAt']))
    f = f'{DATA}/trailReviews.json'
    now = json.load(open(f))['reviews'] if os.path.exists(f) else {}
    since = [t for t, r in now.items() if t not in reviews['reviews'] or r.get('at') != reviews['reviews'][t].get('at')]
    for t in since:
        reviews['reviews'][t] = now[t]
    json.dump(reviews, open(f, 'w'), indent=1, ensure_ascii=False)
    print(f'{w}x{h}; {len(pieces)} pieces under last season\'s ids; '
          f'{len(reviews["reviews"])} reviews, {len(since)} of them made on this map')


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    main()
