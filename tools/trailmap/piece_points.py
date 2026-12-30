"""Naming decisions kept as points on the map, not as piece ids (ids change with a new edition of the PDF).

    from piece_points import piece_at, by_id
    names = by_id(CHECKED, polylines, (4224, 3152))      # {(x, y) map px: name} -> {piece id: name}

    python3 tools/trailmap/piece_points.py --polylines src/data/resorts/<id>/linePolylines.json --image-size 4224x3152

The second form lists, for every piece, the point that tells it best from the others (the middle of its clearest
stretch), to turn a table keyed by ids into one keyed by points. Used by Breckenridge, Copper Mountain, Keystone and
Winter Park; pdf_resort.py's resorts key theirs by points themselves.
"""
import argparse
import json
import math


def _seg_dist(q, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((q[0] - a[0]) * dx + (q[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1e-9)))
    return math.dist(q, (a[0] + t * dx, a[1] + t * dy))


def _px(p, size):
    return [(x * size[0] / 100, y * size[1] / 100) for x, y in p['points']]


def _far(q, pts):
    return min(_seg_dist(q, a, b) for a, b in zip(pts, pts[1:]))


def piece_at(polylines, q, size, within=6):
    """The id of the piece nearest a point (map px); an error if none is within `within` px."""
    d, i = min((_far(q, _px(p, size)), p['id']) for p in polylines)
    assert d < within, (q, 'on no piece: the nearest is', i, round(d), 'px away')
    return i


def by_id(table, polylines, size, within=6):
    """{point: value} -> {piece id: value}; an error where two points fall on one piece."""
    polylines = list(polylines)
    out = {}
    for q, v in table.items():
        i = piece_at(polylines, q, size, within)
        assert i not in out, (q, 'on a piece another point has already', i)
        out[i] = v
    return out


def points(polylines, size):
    """{piece id: its point farthest from every other piece, preferring its middle}."""
    px = {p['id']: _px(p, size) for p in polylines}
    out = {}
    for i, pts in px.items():
        run = [0]
        for a, b in zip(pts, pts[1:]):
            run.append(run[-1] + math.dist(a, b))
        best = None
        for k in range(1, 40):
            t = run[-1] * k / 40
            j = max(1, next(j for j in range(1, len(run)) if run[j] >= t - 1e-9))
            f = (t - run[j - 1]) / ((run[j] - run[j - 1]) or 1)
            q = tuple(round(pts[j - 1][c] + f * (pts[j][c] - pts[j - 1][c])) for c in (0, 1))
            clear = min((_far(q, o) for n, o in px.items() if n != i), default=99)
            score = (min(clear, 25), -abs(k - 20))
            if best is None or score > best[0]:
                best = (score, q)
        out[i] = best[1]
        assert piece_at(polylines, best[1], size) == i, (i, best)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--polylines', required=True)
    ap.add_argument('--image-size', required=True, help='WxH of the map image, px')
    a = ap.parse_args()
    for i, q in points(json.load(open(a.polylines))['polylines'], [int(v) for v in a.image_size.split('x')]).items():
        print(i, q)
