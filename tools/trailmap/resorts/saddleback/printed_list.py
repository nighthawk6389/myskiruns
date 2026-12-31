"""Saddleback's names and ratings against the list of trails its own map prints beside the painting ("TRAILS & DESIGNATIONS").

    python3 -I tools/trailmap/resorts/saddleback/printed_list.py work/saddleback/map.pdf src/data/resorts/saddleback/trails.ts

The list sorts the runs by difficulty, in columns, with "- upper" and "- lower" after a name that has both. SAME: the runs the painting's
names are shorter for. HEADWALLS: the list's last entry is one line for three of them.
"""
import re
import sys

import pymupdf

SAME = {'Candlestick Maker': 'Candlestick', 'Happy Garrison Glades': 'Garrison Glades', 'Rock Pond Trail': 'Rock Pond', "Rooster's Regret": "Rooster's",
        "Squirrel's Tail": 'Squirrel', 'Colonel Bates': 'Col. Bates'}
HEADWALLS = ["Warden's Worry Headwall", 'Tight Line Headwall', 'Supervisor Headwall']
LEVELS = [(340, 'green'), (455, 'blue'), (565, 'black'), (655, 'double-black'), (706, None)]  # the lists' tops on the page, pt


def printed(pdf):
    got = {}
    for block in pymupdf.open(pdf)[1].get_text('dict')['blocks']:
        for line in block.get('lines', []):
            (x, y, _, _), text = line['bbox'], ''.join(s['text'] for s in line['spans'])
            level = [lv for top, lv in LEVELS if y >= top][-1:] or [None]
            if not (90 < x < 210 and level[0] and abs(line['spans'][0]['size'] - 8) < 0.1):
                continue
            nm = re.sub(r'\s+', ' ', text.replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('’', "'")).strip(' *').replace('fl y', 'fly')
            if nm.startswith('Headwalls to'):
                got.update(dict.fromkeys(HEADWALLS, level[0]))
            elif nm.endswith('- lower'):
                got['Lower ' + nm[:-8].strip()] = level[0]
            elif nm != 'Tight Line and Supervisor':
                nm = nm.replace(' - upper', '')
                got[SAME.get(nm, nm)] = level[0]
    return got


if __name__ == '__main__':
    P = printed(sys.argv[1])
    T = {(a or b).replace("\\'", "'"): lv for a, b, lv in
         re.findall(r"name: (?:'((?:[^'\\]|\\.)*)'|\"(.*?)\"),.*?difficulty: '([\w-]+)'", open(sys.argv[2], encoding='utf-8').read())}
    print(f'{len(P)} runs in the printed list, {len(T)} in the app')
    print('rated otherwise (list, app):', {n: (lv, T[n]) for n, lv in P.items() if n in T and T[n] != lv} or 'none')
    print('only in the list:', [n for n in P if n not in T] or 'none')
    print('only in the app:', [(n, T[n]) for n in T if n not in P] or 'none')
