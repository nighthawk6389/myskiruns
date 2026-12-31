"""Cannon Mountain's own trail list, from its trails and lifts page (https://www.cannonmt.com/trails-lifts), as report.json: every
trail with its part of the mountain and its rating (the symbol before its name).

    python3 -I tools/trailmap/resorts/cannon/trail_report.py work/cannon/trails-lifts.html --source "..." --out .../report.json
"""
import argparse
import html
import json
import re

RATING = {'green circle': 'Green', 'blue square': 'Blue', 'black diamond': 'Black', 'double black diamond': 'DoubleBlack'}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('page')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    s = open(a.page, encoding='utf-8', errors='replace').read()
    rows, other = [], set()
    for area, table in re.findall(r'<h3[^>]*>([^<]+)</h3><table[^>]*>(.*?)</table>', s, re.S):
        for tr in re.findall(r'<tr[^>]*>(.*?)</tr>', table, re.S):
            cells = re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)
            signs = [' '.join(re.findall(r'aria-label="([^"]*)"', c)).lower() for c in cells]
            i = next((i for i, v in enumerate(signs) if v in RATING), None)
            if i is None:
                other.add((area, re.sub(r'<[^>]+>', ' ', tr)[:80]))
                continue
            name = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', cells[i + 1]))).strip()  # a note may follow in a cell of its own
            rows.append([name, html.unescape(area).strip(), RATING[signs[i]]])
    json.dump({'_source': a.source, 'trails': rows}, open(a.out, 'w'), indent=0, ensure_ascii=False)
    print(len(rows), 'trails;', 'rows without a symbol:', sorted(other))
