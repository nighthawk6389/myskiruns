"""The line pieces of two editions compared: which are the same line (either way round), which are gone and which are
new, whatever their ids. The first look at a new season's PDF once its pieces are extracted.

    python3 tools/trailmap/pieces_diff.py old_pieces.json new_pieces.json --image-size 4224x3152 [--shift dx,dy]

--shift moves the old pieces (map px) first. A piece matches one of its colour whose ends are both within 2 px and
whose length is within 4 px. For the rest: ends and middle, and how much of it runs off every line of its colour in the
other edition (0% and a small max: the same line, split elsewhere).
"""
import argparse
import json
import math

ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('old')
ap.add_argument('new')
ap.add_argument('--image-size', required=True, help='WxH, px')
ap.add_argument('--shift', default='0,0')
a = ap.parse_args()
W, H = map(int, a.image_size.split('x'))
dx, dy = map(float, a.shift.split(','))


def load(f, ox=0, oy=0):
    return [(p, [(x * W / 100 + ox, y * H / 100 + oy) for x, y in p['points']]) for p in json.load(open(f))['polylines']]


def seg_dist(p, u, v):
    ux, uy = v[0] - u[0], v[1] - u[1]
    t = max(0, min(1, ((p[0] - u[0]) * ux + (p[1] - u[1]) * uy) / ((ux * ux + uy * uy) or 1e-9)))
    return math.dist(p, (u[0] + t * ux, u[1] + t * uy))


def dense(q):
    out = []
    for u, v in zip(q, q[1:]):
        n = max(1, int(math.dist(u, v) / 6))
        out += [(u[0] + (v[0] - u[0]) * k / n, u[1] + (v[1] - u[1]) * k / n) for k in range(n)]
    return out + [q[-1]]


def length(q):
    return sum(math.dist(u, v) for u, v in zip(q, q[1:]))


def same(q, s):
    ends = min(max(math.dist(q[0], s[0]), math.dist(q[-1], s[-1])), max(math.dist(q[0], s[-1]), math.dist(q[-1], s[0])))
    return ends < 2 and abs(length(q) - length(s)) < 4


A, B = load(a.old, dx, dy), load(a.new)
matched, used = {}, set()
for p, q in A:
    m = next((r['id'] for r, s in B if r['cls'] == p['cls'] and r['id'] not in used and same(q, s)), None)
    if m is not None:
        matched[p['id']] = m
        used.add(m)
moved = {i: j for i, j in matched.items() if i != j}
print(f'{len(A)} old pieces, {len(B)} new, {len(matched)} the same line, {len(moved)} of them under another id', dict(list(moved.items())[:12]))
for tag, Q, other, skip in (('old', A, B, set(matched)), ('new', B, A, used)):
    for p, q in Q:
        if p['id'] in skip:
            continue
        edges = [e for r, s in other if r['cls'] == p['cls'] for e in zip(s, s[1:])]
        o = [min((seg_dist(e, u, v) for u, v in edges), default=999) for e in dense(q)]
        print(tag, p['id'], p['cls'], round(length(q)), 'px', [tuple(round(v) for v in e) for e in (q[0], q[len(q) // 2], q[-1])],
              f'off the other: {100 * sum(x > 4 for x in o) / len(o):.0f}%, max {max(o):.0f}')
