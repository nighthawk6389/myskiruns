"""Nub's Nob's conditions page, https://www.nubsnob.com/conditions-new/, as report.json: every run with its part of the
mountain and its sign.

    curl -sSL -A Mozilla/5.0 https://www.nubsnob.com/conditions-new/ -o work/nubs-nob/conditions.html
    python3 -I tools/trailmap/resorts/nubs-nob/trail_report.py work/nubs-nob/conditions.html \
        --source "..." --out tools/trailmap/resorts/nubs-nob/report.json
"""
import argparse
import html
import json
import re

SIGN = {'beginner': 'Green', 'intermediate': 'Blue', 'expert': 'Black'}


def runs(page):
    part, out = None, []
    for m in re.finditer(r"<h6>(.*?)</h6>|conditions-cell cell-0'>(.*?)</div>.*?conditions-cell cell-2'>(.*?)</div>", page, re.S):
        if m[1] is not None:
            part = html.unescape(m[1]).replace('’', "'").strip()
            continue
        sign = re.search(r'(beginner|intermediate|expert)-icon', m[3])
        out.append([html.unescape(m[2]).replace('’', "'").strip(), part, SIGN[sign[1]] if sign else m[3]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    page = open(a.page, encoding='utf-8', errors='replace').read()
    got = runs(page[page.index("data-region='nubs-north"):])
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in got) + '\n ]\n}\n')
    print(len(got), 'runs ->', a.out)


if __name__ == '__main__':
    main()
