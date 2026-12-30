"""A person's review of last season's map, carried over to a new edition of it (Killington, Stowe: reviewed trail by
trail on the Trail Check page).

    python3 tools/trailmap/carry_review.py save <resort> --matrix a,b,c,d,e,f
    python3 tools/trailmap/carry_review.py names <resort>
    python3 tools/trailmap/carry_review.py clear <resort>
    python3 tools/trailmap/carry_review.py apply <resort>

save, once, before the new edition's data replaces last season's: the resort's reviews and the overlays drawn from
them (src/data/resorts/<resort>/trailReviews.json, trailPaths.json) into resorts/<resort>/review.json, in px of the
new map image. --matrix: old map px -> new map px (x' = a*x + b*y + c, y' = d*x + e*y + f; the registration of the
two images). Its "changed", added by hand, is {trail id: why}: the trails this edition redraws or prints otherwise.

names, after the extraction (work/<resort>/pieces.json): the pieces lying along one reviewed trail (85% of their
length within 6 px of its overlay, and less than 30% along any other's) into resorts/<resort>/reviewed.json,
[[x, y, name]], a point on each: decisions.py reads them as CHECKED entries, before its own. Prints the pieces it
leaves open, with the reviewed trails along them. Names are those of resorts/<resort>/last_trails.json (last season's
list: [id, name, ...]), respelled by resort.py's KEEP_ID.

clear, before pdf_resort.py (regen.sh runs it): takes last season's entries (known by their time) out of
trailReviews.json, so that a rebuild over them and one from nothing give the same files. A person's review made on
this edition since stays, and outranks the one carried over.

apply, after pdf_resort.py (regen.sh runs it): last season's entries go back in, on this edition's pieces: a
confirmed trail's are the pieces decisions.py and reviewed.json give it, a no-line trail's label is where the edition
prints it. The trails in "changed" stay Claude's. Lists the others where over 10% of the reviewed line lies on none of
the trail's pieces, or of its pieces off the reviewed line: check each. Then trails:apply is run.
"""
import argparse
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pdf_resort as pr  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, '../..'))
NEAR = 6  # map px


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dy * dy
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / n)) if n else 0
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy))


def dist(p, segs):
    return min((seg_dist(p, a, b) for s in segs for a, b in zip(s, s[1:])), default=math.inf)


def dense(pts, step=4):
    out = []
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) // step))
        out += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
    return out + [pts[-1]]


def size(path):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    return Image.open(path).size


def paths(rid):
    return (os.path.join(REPO, 'src/data/resorts', rid), os.path.join(HERE, 'resorts', rid),
            os.path.abspath(os.environ.get(rid.upper().replace('-', '_') + '_WORK', os.path.join(REPO, 'work', rid))))


def save(rid, a):
    data, folder, _w = paths(rid)
    m = [float(v) for v in a.matrix.split(',')]
    W, H = size(os.path.join(REPO, 'public/maps', f'{rid}.jpg'))

    def new(q):
        x, y = q[0] * W / 100, q[1] * H / 100
        return [round(m[0] * x + m[1] * y + m[2], 1), round(m[3] * x + m[4] * y + m[5], 1)]
    R = json.load(open(f'{data}/trailReviews.json'))['reviews']
    P = json.load(open(f'{data}/trailPaths.json'))['trails']
    out = {}
    for t, r in R.items():
        if r.get('by') == 'claude':
            continue
        e = {k: r[k] for k in ('status', 'mapDifficulty', 'note', 'at')}
        if r.get('labelAt'):
            e['labelAt'] = new(r['labelAt'])
        if P.get(t, {}).get('segments'):
            e['line'] = [[new(q) for q in s] for s in P[t]['segments']]
        out[t] = e
    f = f'{folder}/review.json'
    json.dump({'_note': "A person's review of last season's map (trail id -> decision), its overlays in px of this "
                        "season's map image (tools/trailmap/carry_review.py save)", 'reviews': out},
              open(f, 'w'), separators=(',', ':'))
    print(f'{len(out)} reviews -> {os.path.relpath(f, REPO)}')


def names(rid, a):
    _data, folder, w = paths(rid)
    W, H = size(f'{w}/map.png')
    R = json.load(open(f'{folder}/review.json'))['reviews']
    label = {r[0]: r[1] for r in json.load(open(f'{folder}/last_trails.json'))}
    if os.path.exists(f'{folder}/resort.py'):
        label.update({t: n for n, t in getattr(pr.load_module(f'{folder}/resort.py', 'resort'), 'KEEP_ID', {}).items()})
    out, left = [], 0
    for p in json.load(open(f'{w}/pieces.json'))['polylines']:
        pts = dense([(x * W / 100, y * H / 100) for x, y in p['points']])
        share = sorted(((sum(dist(q, r['line']) <= NEAR for q in pts) / len(pts), t) for t, r in R.items()
                        if r.get('line')), reverse=True)
        (s, t), (s2, _t2) = share[:2]
        mid = [round(v) for v in pts[len(pts) // 2]]
        if s >= .85 and s2 < .3:
            out.append([*mid, label[t]])
        else:
            left += 1
            print(f"  {p['id']} {p['cls']} {p['lengthPx']} px at {mid}: "
                  + (', '.join(f'{label[t]} {s:.0%}' for s, t in share[:3] if s >= .15) or 'no reviewed trail'))
    f = f'{folder}/reviewed.json'
    open(f, 'w').write('[\n' + ',\n'.join(json.dumps(r) for r in sorted(out, key=lambda r: (r[2], r[1], r[0]))) + '\n]\n')
    print(f'{len(out)} pieces named by the review -> {os.path.relpath(f, REPO)}; {left} left open')


def is_carried(entry, reviewed):
    """A person's entry in trailReviews.json that is last season's (by its time), not one made on this edition."""
    return entry.get('by') != 'claude' and bool(reviewed) and entry.get('at') == reviewed['at']


def clear(rid, a):
    data, folder, _w = paths(rid)
    f = f'{data}/trailReviews.json'
    if not os.path.exists(f):
        return
    old = json.load(open(f'{folder}/review.json'))['reviews']
    d = json.load(open(f))
    kept = {t: r for t, r in d['reviews'].items() if not is_carried(r, old.get(t))}
    mine = sum(r.get('by') != 'claude' for r in kept.values())
    print(f"{len(d['reviews']) - len(kept)} of last season's reviews taken out"
          + (f"; {mine} made on this map stay" if mine else ''))
    json.dump({**d, 'reviews': kept}, open(f, 'w'), indent=1)


def apply(rid, a):
    data, folder, w = paths(rid)
    W, H = size(f'{w}/map.png')
    doc = json.load(open(f'{folder}/review.json'))
    changed = doc.get('changed', {})
    f = f'{data}/trailReviews.json'
    d = json.load(open(f))
    prop = json.load(open(f'{data}/trailProposals.json'))['trails']
    L = {p['id']: [(x * W / 100, y * H / 100) for x, y in p['points']]
         for p in json.load(open(f'{data}/linePolylines.json'))['polylines']}
    ids = {t['id'] for t in json.loads(subprocess.run(
        ['node', '-e', "const s=require('fs').readFileSync(process.argv[1],'utf8');"
         "console.log(JSON.stringify([...s.matchAll(/\\{ id: '([^']+)', name:[^\\n]*difficulty/g)].map((m)=>({id:m[1]}))))",
         f'{data}/trails.ts'], capture_output=True, text=True, check=True).stdout)}
    kept, short = 0, []
    for t, r in doc['reviews'].items():
        if t not in ids or t in changed or d['reviews'].get(t, {}).get('by', 'claude') != 'claude':
            continue
        e = {'status': r['status'], 'polylines': [], 'drawn': [], 'mapDifficulty': r['mapDifficulty'],
             'note': r['note'], 'at': r['at']}
        mine = prop.get(t, {}).get('polylines', [])
        if r['status'] == 'confirmed':
            if not mine:  # a line drawn by hand where the map draws none (Squeeze Play's way through its glade)
                e['drawn'] = [[round(v) for v in q] for s in r['line'] for q in s]
                short.append((t, 'no pieces: its hand-drawn line moved over'))
                r = {**r, 'line': None}
            e['polylines'] = mine
        if r['status'] == 'confirmed' and r['line']:
            q = [q for s in r['line'] for q in dense(s)]
            off = sum(min(dist(p, [L[i]]) for i in mine) > 12 for p in q) / len(q)
            q = [q for i in mine for q in dense(L[i])]
            new = sum(dist(p, r['line']) > 12 for p in q) / len(q)
            if off > .1 or new > .1:
                short.append((t, f'{off:.0%} of the reviewed line on none of its pieces, {new:.0%} of its pieces off '
                                 'the reviewed line'))
        elif mine:
            short.append((t, 'reviewed as having no line, pieces now'))
            continue
        if r.get('labelAt'):
            old = d['reviews'].get(t, {}).get('labelAt')
            e['labelAt'] = old or [round(100 * r['labelAt'][0] / W, 2), round(100 * r['labelAt'][1] / H, 2)]
        d['reviews'][t] = e
        kept += 1
    d = {'_note': "Human review decisions, carried over from last season's map (tools/trailmap/carry_review.py). "
                  'by: claude = proposed by Claude.', 'reviews': d['reviews']}
    json.dump(d, open(f, 'w'), indent=1)
    print(f"{kept} of the person's {len(doc['reviews'])} reviews carried over")
    for t, why in short:
        print(f'  {t}: {why}')
    for t in doc['reviews']:
        if t not in ids:
            print(f'  {t}: not on this map')
    out = subprocess.run(['npm', 'run', '-s', 'trails:apply', '--', '--resort', rid], cwd=REPO, capture_output=True,
                         text=True)
    sys.exit(out.stderr) if out.returncode else print(out.stdout.strip().splitlines()[-1])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('what', choices=['save', 'names', 'clear', 'apply'])
    ap.add_argument('resort')
    ap.add_argument('--matrix')
    a = ap.parse_args()
    {'save': save, 'names': names, 'clear': clear, 'apply': apply}[a.what](a.resort, a)
