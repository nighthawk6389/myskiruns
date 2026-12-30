"""Gaps between the parts of each trail's overlay, longest first: a line cut by its name, a bridge or another run's
line is a trace to add (decisions.py: TRACED), two parts far apart a wrong piece or a run printed in two places.

    python3 tools/trailmap/trail_gaps.py killington [--panel main] [--over 30]
    python3 tools/trailmap/trail_gaps.py deer-valley --joined [--over 30] [--out work/joined.png]

Prints trail, number of parts, and each gap: length in map px, its two ends.

--joined: the gaps trails:apply closed instead: each stretch of an overlay longer than --over that lies on none of the
trail's own pieces (5 px), with a crop each (--out). A join across a lift, a road or the trail's own name is right;
one beside another run's line is not (decisions.py: GAPS leaves it open; Deer Valley's Hill Yeah beside Tug of War).
"""
import argparse
import json
import math
import os

from PIL import Image, ImageDraw



def seg_dist(q, u, v):
    dx, dy = v[0] - u[0], v[1] - u[1]
    n = dx * dx + dy * dy
    k = max(0, min(1, ((q[0] - u[0]) * dx + (q[1] - u[1]) * dy) / n)) if n else 0
    return math.dist(q, (u[0] + k * dx, u[1] + k * dy))


def joined():
    """The overlays' stretches on none of their trail's pieces, longest first."""
    def px(pts):
        return [(x * W / 100, y * H / 100) for x, y in pts]
    pieces = {p['id']: px(p['points']) for p in json.load(open(f'{data}/linePolylines.json'))['polylines']}
    props = json.load(open(f'{data}/trailProposals.json'))['trails']
    reviews = json.load(open(f'{data}/trailReviews.json'))['reviews']
    rows = []
    for t, v in json.load(open(f'{data}/trailPaths.json'))['trails'].items():
        said = reviews.get(t) or props.get(t) or {}
        own = [pieces[i] for i in said.get('polylines', []) if i in pieces] + [said.get('drawn') or []]  # drawn: map px
        edges = [(u, w) for p in own for u, w in zip(p, p[1:])]
        for s in v.get('segments', []):
            run = []
            pts = px(s)
            dense = [(u[0] + (w[0] - u[0]) * k / n, u[1] + (w[1] - u[1]) * k / n) for u, w in zip(pts, pts[1:])
                     for n in [max(1, int(math.dist(u, w) / 4))] for k in range(n)] + [pts[-1]]
            for q in dense + [None]:
                if q and not any(seg_dist(q, u, w) <= 5 for u, w in edges):
                    run.append(q)
                    continue
                if len(run) > 1 and sum(map(math.dist, run, run[1:])) > a.over:
                    rows.append((sum(map(math.dist, run, run[1:])), t, run))
                run = []
    rows.sort(key=lambda r: -r[0])
    crops = []
    image = os.path.join(REPO, 'public/maps', f"{a.resort}{'-' + a.panel if a.panel else ''}.jpg")
    im = Image.open(image).convert('RGB')
    for d, t, run in rows:
        print(f'{t}: {d:.0f} px, {tuple(map(round, run[0]))} -> {tuple(map(round, run[-1]))}')
        cx, cy = run[len(run) // 2]
        r = max(70, d / 2 + 30)
        c = im.crop((int(cx - r), int(cy - r * 3 / 4), int(cx + r), int(cy + r * 3 / 4))).resize((400, 300), 3)
        g = ImageDraw.Draw(c)
        g.line([(200 + (x - cx) * 200 / r, 150 + (y - cy) * 200 / r) for x, y in run], fill=(255, 0, 255), width=2)
        g.text((4, 4), t, fill=(255, 0, 0))
        crops.append(c)
    print(f'{len(rows)} stretches')
    if a.out and crops:
        o = Image.new('RGB', (404 * 5, 304 * math.ceil(len(crops) / 5)), 'white')
        for i, c in enumerate(crops):
            o.paste(c, (404 * (i % 5), 304 * (i // 5)))
        o.save(a.out)


REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
ap.add_argument('resort')
ap.add_argument('--panel')
ap.add_argument('--over', type=float, default=30, help='list gaps longer than this many map px (30)')
ap.add_argument('--joined', action='store_true')
ap.add_argument('--out')
a = ap.parse_args()
Image.MAX_IMAGE_PIXELS = None
W, H = Image.open(f"{REPO}/public/maps/{a.resort}{'-' + a.panel if a.panel else ''}.jpg").size
data = f'{REPO}/src/data/resorts/{a.resort}' + (f'/panels/{a.panel}' if a.panel else '')
if a.joined:
    joined()
    raise SystemExit
rows = []
for t, v in json.load(open(f'{data}/trailPaths.json'))['trails'].items():
    parts = [[(x * W / 100, y * H / 100) for x, y in s] for s in v.get('segments', [])]
    # the parts joined by their shortest gaps (a minimum spanning tree over ends and every point)
    done, gaps = {0}, []
    while len(done) < len(parts):
        g = min((math.dist(p, q), j, p, q) for i in done for j in range(len(parts)) if j not in done
                for p in parts[i] for q in parts[j])
        done.add(g[1])
        gaps.append((round(g[0]), tuple(map(round, g[2])), tuple(map(round, g[3]))))
    gaps = sorted((g for g in gaps if g[0] > a.over), reverse=True)
    if gaps:
        rows.append((gaps[0][0], t, len(parts), gaps))
for _d, t, n, gaps in sorted(rows, reverse=True):
    print(f'{t} ({n} parts): ' + ', '.join(f'{d} px {p} -> {q}' for d, p, q in gaps))
