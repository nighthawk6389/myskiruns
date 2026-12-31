"""Red Lodge Mountain's snow report, https://www.redlodgemountain.com/mountain/snow-report/, as report.json: every run under its chair, with
the level's icon. (The page's robots.txt asks for ten seconds between requests.)

    curl -sSL -A Mozilla/5.0 https://www.redlodgemountain.com/mountain/snow-report/ -o work/red-lodge/report.html
    python3 -I tools/trailmap/resorts/red-lodge/trail_report.py work/red-lodge/report.html --source "..." --out tools/trailmap/resorts/red-lodge/report.json
"""
import argparse
import html
import json
import re

RATING = {'icon-beginner': 'Green', 'icon-intermediate': 'Blue', 'icon-advanced': 'Black', 'icon-expert': 'DoubleBlack', 'terrain-park': 'TerrainPark'}


def runs(page):
    chair, out = None, []
    for m in re.finditer(r'chair-header-right[^>]*>\s*<h2>(.*?)</h2>|<div class="run-name[^"]*">(.*?)</div>\s*<div class="run-level[^"]*">(.*?)</div>', page, re.S):
        if m[1]:
            chair = html.unescape(m[1]).strip()
        else:
            name = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', m[2])).replace('’', "'").split())
            icon = re.search(r'images/([\w-]+)\.png', m[3])
            out.append([name, chair, RATING[icon[1]] if icon else None])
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
    print(len(got), 'runs ->', a.out)


if __name__ == '__main__':
    main()
