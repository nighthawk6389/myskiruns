"""Mad River Glen's conditions page, https://www.madriverglen.com/conditions/, as report.json: every trail with the part of the mountain it
is listed under and its rating's symbol (for the runs that are green above and blue below, the blue one).

    curl -sSL -A Mozilla/5.0 https://www.madriverglen.com/conditions/ -o work/mad-river-glen/src/conditions.html
    python3 -I tools/trailmap/resorts/mad-river-glen/trail_report.py work/mad-river-glen/src/conditions.html --source "..." \
      --out tools/trailmap/resorts/mad-river-glen/report.json
"""
import argparse
import html
import json
import re

LEVEL = {'greencircle': 'Green', 'bluesquare': 'Blue', 'blackdiamond': 'Black'}


def runs(page):
    part, out = None, []
    for m in re.finditer(r'<th style="border-top:none;">([^<]*)</th>|<td>((?:\s*<img [^>]*/images/[^>]*>\s*)+)([^<]*)</td>', page):
        if m[1] is not None:
            part = html.unescape(m[1]).strip()
        else:
            out.append([' '.join(html.unescape(m[3]).replace('’', "'").split()), part,
                        ', '.join(LEVEL.get(g, g) for g in re.findall(r'/images/(\w+)\.', m[2]))])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    got = runs(open(a.page, encoding='utf-8', errors='replace').read())
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in got) + '\n ]\n}\n')
    print(len(got), 'trails ->', a.out)


if __name__ == '__main__':
    main()
