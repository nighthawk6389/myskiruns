"""Gore's trail list checked against the resort's own: the legend of its 2024-25 trail map, the last one published with
live text. A record of how resort.LIST was read, not part of regen.sh.

    curl -sSfL -o work/gore/gore_2024-25.pdf https://files.skimap.org/ww3dxukh4cifceahr9apleu7hdwa.pdf   # map 29926
    python3 tools/trailmap/resorts/gore/legend.py work/gore/gore_2024-25.pdf

Each run is a line of text with its symbol (a fill) left of it. Prints every run in one list only, every rating that
differs and the counts; exits 1 on a difference.

Requires: pip install pymupdf
"""
import os
import re
import sys

import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import resort as R  # noqa: E402

BOX = (280, 730, 1225, 950)  # pt: the legend
MAP_SPELLING = {'JJSGLADE': 'JJSGLADES'}  # as this season's map prints it


def key(name):
    return re.sub(r'[^A-Z0-9]', '', name.upper())


def rating(fill, items):
    r, g, b = fill
    if g > r + 0.1 and g > b + 0.1:
        return 'circle'
    if b > r + 0.3:
        return 'square'
    return ('double-diamond' if items.count('l') >= 8 else 'diamond') if max(fill) < 0.2 else None


def main():
    page = pymupdf.open(sys.argv[1])[0]
    syms = []
    for d in page.get_drawings():
        r = d['rect']
        if d.get('fill') and r.x0 > BOX[0] and r.y0 > BOX[1] and r.width < 16 and r.height < 9:
            t = rating(d['fill'], ''.join(i[0] for i in d['items']))
            if t:
                syms.append((t, (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    seen = {}
    for b in page.get_text('dict')['blocks']:
        for line in b.get('lines', []):
            text = ''.join(s['text'] for s in line['spans']).strip()
            x0, y0, x1, y1 = line['bbox']
            if not key(text) or x0 < BOX[0] or not BOX[1] < y0 < BOX[3]:
                continue
            near = sorted((x0 - x, t) for t, x, y in syms if abs(y - (y0 + y1) / 2) < 3.5 and 0 < x0 - x < 40)
            if near:
                kind = near[0][1]
                if kind == 'diamond' and sum(t == 'diamond' and d - near[0][0] < 9 for d, t in near) > 1:
                    kind = 'double-diamond'
                seen[MAP_SPELLING.get(key(text), key(text))] = (text, kind)
    ours = {key(n): (n, R.RATING[n]) for n in R.NAMES}
    bad = 0
    for k in sorted(set(seen) | set(ours)):
        a, b = seen.get(k), ours.get(k)
        if not a or not b or a[1] != b[1]:
            bad += 1
            print('legend', a, '- resort.LIST', b)
    print(f'{len(seen)} runs in the legend, {len(ours)} in resort.LIST ({len(R.GLADES)} glades), {bad} differences')
    return bad > 0


if __name__ == '__main__':
    sys.exit(main())
