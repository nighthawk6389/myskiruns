"""Two versions of a map's overlays (trailPaths.json) compared: for every trail, each stretch of the old overlay the
new one doesn't cover (LOST) and each stretch the new one adds (new). After a new season's map, or any rebuild, every
line printed should be a change you meant: look at each on a crop (overlay_crop.py).

    git show HEAD:src/data/resorts/<id>/trailPaths.json > /tmp/old.json
    python3 tools/trailmap/overlay_diff.py /tmp/old.json src/data/resorts/<id>/trailPaths.json --image-size 4224x3152 [--off 6]

Both in the same image frame (move the old one first if the map was rescaled: convert_points.py). --off: px beyond which
a point isn't covered; stretches under 8 px aren't listed. Prints tag, trail id, length and first, middle, last point.
"""
import argparse
import json
import math

ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('old')
ap.add_argument('new')
ap.add_argument('--image-size', required=True, help='WxH, px')
ap.add_argument('--off', type=float, default=6)
a = ap.parse_args()
W, H = map(int, a.image_size.split('x'))
OLD, NEW = (json.load(open(f))['trails'] for f in (a.old, a.new))


def px(s):
    return [(x * W / 100, y * H / 100) for x, y in s]


def length(q):
    return sum(math.dist(u, v) for u, v in zip(q, q[1:]))


def dense(q):
    out = []
    for u, v in zip(q, q[1:]):
        n = max(1, int(math.dist(u, v) / 3))
        out += [(u[0] + (v[0] - u[0]) * k / n, u[1] + (v[1] - u[1]) * k / n) for k in range(n)]
    return out + [q[-1]]


def seg_dist(p, u, v):
    dx, dy = v[0] - u[0], v[1] - u[1]
    t = max(0, min(1, ((p[0] - u[0]) * dx + (p[1] - u[1]) * dy) / ((dx * dx + dy * dy) or 1e-9)))
    return math.dist(p, (u[0] + t * dx, u[1] + t * dy))


def uncovered(A, B):
    """The runs of A's points farther than --off from every segment of B."""
    edges = [e for s in map(px, B) for e in zip(s, s[1:])]
    out = []
    for s in A:
        run = []
        for p in dense(px(s)):
            if not edges or min(seg_dist(p, u, v) for u, v in edges) > a.off:
                run.append(p)
            elif run:
                out.append(run)
                run = []
        if run:
            out.append(run)
    return [r for r in out if length(r) > 8]


count = 0
for k in sorted(set(OLD) | set(NEW)):
    A, B = (t.get(k, {}).get('segments') or [] for t in (OLD, NEW))
    for tag, runs in (('LOST', uncovered(A, B)), ('new', uncovered(B, A))):
        for r in runs:
            count += 1
            print(tag, k, round(length(r)), 'px', [(round(x), round(y)) for x, y in (r[0], r[len(r) // 2], r[-1])])
    if (k in OLD) != (k in NEW):
        print('trail', 'gone:' if k in OLD else 'new:', k)
print(count, 'stretches differ')
