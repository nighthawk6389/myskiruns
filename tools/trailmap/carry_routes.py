"""Carry a read map's routed lines over to a new edition of its image: where the edition shows the same artwork at
another crop, scale or compression, the lines already checked on crops of the old image are taken along instead of
being routed again (a palette's masks see a re-encoded image's thin lines differently, and routes then stray to the
trees and labels close by: Jackson Hole's 2026-27 WebP).

    python3 tools/trailmap/carry_routes.py work/old/pieces.json --size 3000,1900 --affine a,b,c,d,e,f \\
        [--box x0,y0,x1,y1] [--except "Split Rock,Yeti or Not"] --source "..." \\
        --out tools/trailmap/resorts/<id>/routes.json

pieces.json: the old edition's, as its prepare.py wrote it (run the last commit's prepare.py on the old image, in a
git worktree); --size: that image's px. --affine: old px to new px (editions_diff.py prints it), --box: only in that
box of the old map (the rest stays, as in convert_points.py). --except: names whose line the new edition draws
otherwise: those stay out, and prepare.py routes them from names.py. Writes {routes: {name: [line, ...]}}, each line
the new image's px, in the order of the name's lines in names.py.
"""
import argparse
import json


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('pieces')
    ap.add_argument('--size', required=True)
    ap.add_argument('--affine', required=True)
    ap.add_argument('--box')
    ap.add_argument('--except', dest='skip', default='')
    ap.add_argument('--source', default='')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    w, h = (float(v) for v in a.size.split(','))
    A = [float(v) for v in a.affine.split(',')]
    box = [float(v) for v in a.box.split(',')] if a.box else None
    skip = {n.strip() for n in a.skip.split(',') if n.strip()}

    def move(q):
        x, y = q[0] * w / 100, q[1] * h / 100
        if box and not (box[0] <= x <= box[2] and box[1] <= y <= box[3]):
            return [round(x, 1), round(y, 1)]
        return [round(A[0] * x + A[1] * y + A[2], 1), round(A[3] * x + A[4] * y + A[5], 1)]
    routes = {}
    for p in json.load(open(a.pieces))['polylines']:
        if p['name'] not in skip:
            routes.setdefault(p['name'], []).append([move(q) for q in p['points']])
    with open(a.out, 'w') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "routes": {\n')
        f.write(',\n'.join(f'  {json.dumps(n, ensure_ascii=False)}: {json.dumps(v)}' for n, v in sorted(routes.items())))
        f.write('\n }\n}\n')
    print(f'{sum(map(len, routes.values()))} lines of {len(routes)} names -> {a.out}')


if __name__ == '__main__':
    main()
