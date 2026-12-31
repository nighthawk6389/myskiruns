"""A check of names.py that doesn't come from its reading: last season's map (the 2021-22 PDF) prints the same runs with live
text. Each name of it, laid on this season's page (painting.py's affine: both draw the same painting), should lie nearest the
line that carries that name here, and in the same colour.

    python3 tools/trailmap/resorts/powderhorn/check_names.py work/powderhorn
"""
import importlib.util
import json
import os
import re
import sys

import numpy as np
import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../..')]
import painting  # noqa: E402
import resort  # noqa: E402
from join_names import away  # noqa: E402

COLOURS = {'#231f20': 'black', '#4f87c7': 'blue', '#6ea07b': 'green'}
names = importlib.util.module_from_spec(resort._spec)
resort._spec.loader.exec_module(names)


def plain(s):
    return re.sub('[^A-Z]', '', s.upper())


def printed(pdf, new):
    """[(text, colour, its middle on this season's page)] of the 2021-22 map's coloured lines of text."""
    old = pymupdf.open(pdf)[0]
    ro, rn = old.get_image_rects(painting.OLD_XREF)[0], pymupdf.open(new)[0].get_image_rects(painting.XREF)[0]
    A, t = painting.AFFINE[:, :2], painting.AFFINE[:, 2]
    out = []
    for b in old.get_text('dict')['blocks']:
        for ln in b.get('lines', []):
            c = COLOURS.get('#%06x' % ln['spans'][0]['color'])
            if not c:
                continue
            x, y = (ln['bbox'][0] + ln['bbox'][2]) / 2, (ln['bbox'][1] + ln['bbox'][3]) / 2
            px = np.array([(x - ro.x0) / ro.width, (y - ro.y0) / ro.height]) * 2405  # on the old painting
            q = np.linalg.solve(A, px - t) / painting.SIZE  # on this one, as a share of it
            out.append((''.join(s['text'] for s in ln['spans']).strip(), c, (rn.x0 + q[0] * rn.width, rn.y0 + q[1] * rn.height)))
    return out


if __name__ == '__main__':
    W = sys.argv[1]
    text = printed(os.path.join(W, 'map_2021-22.pdf'), os.path.join(W, 'map_2022-23.pdf'))
    lines = {}
    for p in json.load(open(os.path.join(W, 'pieces.json')))['polylines']:
        pts = [(x * 10, y * 10) for x, y in p['points']]  # percent of a 1000 pt page
        lines.setdefault(p['name'], []).append(pts)
    rating = {nm: v[0].replace('expert', 'black') for a in names.READING.values() for nm, v in a.items()}
    seen, bad = {}, []
    for t, c, at in text:
        near = sorted((min(away(at, ln)[0] for ln in ls), nm) for nm, ls in lines.items() if rating[nm] == c)
        d, nm = near[0]
        ok = plain(t) in plain(nm)
        seen.setdefault(nm if ok else None, []).append(t)
        if not ok:
            bad.append((t, c, tuple(round(v) for v in at), [(n, round(v, 1)) for v, n in near[:3]]))
    whole = [nm for nm in lines if plain(nm) == ''.join(sorted(map(plain, seen.get(nm, [])), key=plain(nm).find))]
    print(f"{len(text)} coloured texts on the 2021-22 map, {len(text) - len(bad)} nearest the line of their name; "
          f'{len(whole)} of {len(lines)} runs with their whole name there')
    for b in bad:
        print('  not:', *b)
    print('  runs not whole:', {nm: seen.get(nm) for nm in lines if nm not in whole})
