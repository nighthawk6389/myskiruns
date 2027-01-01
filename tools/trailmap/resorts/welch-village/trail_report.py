"""Welch Village's snow report, https://www.welchvillage.com/snow-report/, as report.json: every run of its "Open runs" list, open or not, with its
side of the hill (West Slopes, East Slopes, Back Bowl) and its rating, by the title of the symbol before it.

    curl -sSL -A Mozilla/5.0 https://www.welchvillage.com/snow-report/ -o work/welch-village/src/snow-report.html
    python3 -I tools/trailmap/resorts/welch-village/trail_report.py work/welch-village/src/snow-report.html --source "..." \
      --out tools/trailmap/resorts/welch-village/report.json
"""
import argparse
import html
import json
import re

LEVEL = {'Easiest': 'Green', 'More difficult': 'Blue', 'Most difficult': 'Black', 'Expert only': 'DoubleBlack',
         'Terrain park / features': 'TerrainPark'}


def runs(page):
    part, out = None, []
    for m in re.finditer(r'text-transform: uppercase; color: rgb\(255, 255, 255\);">([^<]+)</span><span class="wv-section-count"|'
                         r'<span title="([^"]+)"[\s\S]*?<span style="display: block;[^>]*>([^<]+)</span>', page):
        if m[1]:
            part = html.unescape(m[1]).strip()
        else:
            out.append([' '.join(html.unescape(m[3]).replace('\N{RIGHT SINGLE QUOTATION MARK}', "'").split()), part, LEVEL[html.unescape(m[2])]])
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
