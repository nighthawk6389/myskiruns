"""A resort's overlays against its own interactive map, where that is a mountain.live one (Lumiplan): the map lists each trail with
its rating and, for most, the line it draws. A check of the names that owes nothing to the reading of the print.

    python3 tools/trailmap/mountain_live.py fetch granite-peak [--station granite-peak]      # work/<id>/mountain_live.json (plain curl)
    python3 tools/trailmap/mountain_live.py check granite-peak [--same "Wedge Woods=Wedge Wood" ...]

fetch: the station's name is the one in the map's address, https://mountain.live/interactive-map/<station>/us.
check: lays the interactive map on the app's image (a fit on the ends of the lines both have: the two are the same artwork in another
frame) and prints, for each trail, how far 95% of its line there is from the overlay and of the overlay from it, in px of the image,
the worst first; then the ratings that differ and the names only one of the two has. A resort of several panels is fitted panel by panel
(Snowriver: one interactive map, two panels).
"""
import argparse
import json
import os
import re
import subprocess
import unicodedata

import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
API = 'https://public.mountain.live/interactive-map/v1/map/'
RATING = {'GREEN_CIRCLE': 'green', 'BLUE_SQUARE': 'blue', 'BLACK_DIAMOND': 'black', 'DOUBLE_BLACK_DIAMOND': 'double-black'}


def key(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFKD', s).lower())


def get(url):
    return json.loads(subprocess.run(['curl', '-sSfL', '-A', 'Mozilla/5.0', '-m', '60', url], check=True, capture_output=True).stdout)


def fetch(a, out):
    m = get(API + 'name/' + (a.station or a.resort))
    d = {'size': [m['imageMapWidth'], m['imageMapHeight']], 'items': [i['data'] for i in get(f"{API}{m['id']}/staticPoiData?lang=us")['items']]}
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(d, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
    print(len(d['items']), 'items ->', out)


def dense(q, step=6):
    out = [q[:1]]
    for a, b in zip(q, q[1:]):
        k = max(1, int(np.hypot(*(b - a)) / step))
        out.append(a + (b - a) * np.linspace(0, 1, k + 1)[1:, None])
    return np.concatenate(out)


def fit(A, B):
    """The affine that takes A's points to B's, without the pairs far off it: (matrix, which were kept, each one's distance)."""
    X, keep = np.c_[A, np.ones(len(A))], np.ones(len(A), bool)
    for _ in range(12):
        M = np.linalg.lstsq(X[keep], B[keep], rcond=None)[0]
        e = np.hypot(*(X @ M - B).T)
        keep = e < max(12, 2.5 * np.median(e))
    return M, keep, e


def panels(resort):
    """Each of the resort's map panels: (its name or '', its image, its trailPaths.json)."""
    folder, image = f'{REPO}/src/data/resorts/{resort}', f'{REPO}/public/maps/{resort}'
    if not os.path.isdir(folder + '/panels'):
        return [('', image + '.jpg', folder + '/trailPaths.json')]
    return [(p, f'{image}-{p}.jpg', f'{folder}/panels/{p}/trailPaths.json') for p in sorted(os.listdir(folder + '/panels'))]


def compare(live, ours, top):
    """Lays the interactive map's lines on the overlays of one panel and prints how far apart the two are."""
    both = [k for k in live if len(live[k]) == 1 and len(ours.get(k, ())) == 1]
    # first on the lines' middles, then on their ends, each line's turned round where that is nearer (the two may be drawn either way)
    middle = lambda q: dense(q).mean(0)  # noqa: E731
    A, B = np.array([middle(live[k][0]) for k in both]), np.array([middle(ours[k][0]) for k in both])
    M = fit(A, B)[0]
    A, B = np.array([live[k][0][[0, -1]] for k in both]), np.array([ours[k][0][[0, -1]] for k in both])
    for _ in range(3):
        at = np.concatenate([A, np.ones((len(A), 2, 1))], axis=2) @ M
        turn = np.hypot(*(at - B).T).sum(0) > np.hypot(*(at[:, ::-1] - B).T).sum(0)
        A[turn] = A[turn][:, ::-1]
        M, keep, e = fit(A.reshape(-1, 2), B.reshape(-1, 2))
    print(f'fit on {keep.sum()} of {len(e)} line ends, {np.median(e[keep]):.1f} px apart in the median')
    rows = []
    for k in sorted(set(live) & set(ours)):
        p = np.concatenate([dense(np.c_[q, np.ones(len(q))] @ M) for q in live[k]])
        q = np.concatenate([dense(o) for o in ours[k]])
        D = np.hypot(*(p[:, None] - q[None]).transpose(2, 0, 1))
        rows.append((np.percentile(D.min(1), 95), np.percentile(D.min(0), 95), k))
    print(f'{len(rows)} lines compared (px off, there -> here, here -> there):')
    for u, v, k in sorted(rows, key=lambda r: -max(r[:2]))[:top]:
        print(f'  {u:6.1f} {v:6.1f}  {k}')


def check(a, src):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    folder = f'{REPO}/src/data/resorts/{a.resort}'
    same = {key(q): key(p) for p, q in (s.split('=') for s in a.same)}
    d = json.load(open(src, encoding='utf-8'))
    live, rate = {}, {}
    for t in d['items']:
        if t.get('type') == 'TRAIL':
            k = same.get(key(t['name']), key(t['name']))
            rate[k] = t.get('trailLevel')
            if t.get('paths') and k not in live:
                live[k] = [np.array([(p['x'] * d['size'][0], p['y'] * d['size'][1]) for p in q['points']]) for q in t['paths']]
    names = dict(re.findall(r"""\{ id: '([^']+)', name: ['"](.*?)['"], difficulty""", open(folder + '/trails.ts', encoding='utf-8').read()))
    grade = dict(re.findall(r"""\{ id: '([^']+)', name: .*?difficulty: '([^']+)'""", open(folder + '/trails.ts', encoding='utf-8').read()))
    names = {i: key(n.replace('\\', '')) for i, n in names.items()}
    mine = {n: grade[i] for i, n in names.items()}
    drawn = set()
    for panel, image, paths in panels(a.resort):
        size = np.array(Image.open(image).size) / 100
        ours = {names[i]: [np.array(q, float) * size for q in t['segments']]
                for i, t in json.load(open(paths))['trails'].items() if t.get('segments')}
        if panel:
            print(panel + ':')
        compare({k: v for k, v in live.items() if k in ours}, ours, a.top)
        drawn |= set(ours)
    print('ratings that differ:', [(k, mine[k], rate[k]) for k in sorted(set(mine) & set(rate)) if RATING.get(rate[k]) != mine[k]])
    print('a line there, none here:', sorted(set(live) - drawn), '\na line here, none there:', sorted(drawn - set(live)))
    print('only there:', sorted(set(rate) - set(mine)), '\nonly here:', sorted(set(mine) - set(rate)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('do', choices=['fetch', 'check'])
    ap.add_argument('resort')
    ap.add_argument('--station', help="the interactive map's name for the resort (default: the resort's id)")
    ap.add_argument('--same', nargs='*', default=[], help='"our name=their name", where the two spell a trail otherwise')
    ap.add_argument('--top', type=int, default=10, help='how many lines to print')
    a = ap.parse_args()
    f = f'{REPO}/work/{a.resort}/mountain_live.json'
    fetch(a, f) if a.do == 'fetch' else check(a, f)


if __name__ == '__main__':
    main()
