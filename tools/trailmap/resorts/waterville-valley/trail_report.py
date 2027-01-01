"""Waterville Valley's snow report, https://features.waterville.com/propsnow/, as report.json: every trail it lists, open or not, under its
rating's heading (Easiest, More Difficult ...; the terrain parks have their own).

    curl -sSfL -A Mozilla/5.0 https://features.waterville.com/propsnow/ -o work/waterville-valley/propsnow.html
    python3 -I tools/trailmap/resorts/waterville-valley/trail_report.py work/waterville-valley/propsnow.html --source "..." \
      --out tools/trailmap/resorts/waterville-valley/report.json
"""
import argparse
import html
import json
import re

LEVEL = {'easiest': 'Green', 'more-difficult': 'Blue', 'most-difficult': 'Black', 'expert-only': 'DoubleBlack', 'terrain': 'TerrainPark'}


def runs(page):
    page = page[page.index('SnowReport-section--trails'):]
    level, out = None, []
    for m in re.finditer(r'<h2 class="SnowReport-section-title">([\s\S]*?)</h2>|SnowReport-Trail [^>]*><h3 class="SnowReport-feature-title">([^<]+)', page):
        if m[1] is not None:
            sign = re.search(r'pti-([a-z-]+)"', m[1])
            level = LEVEL.get(sign[1]) if sign else None
        else:
            out.append([html.unescape(m[2]).replace('\N{RIGHT SINGLE QUOTATION MARK}', "'").strip(), '', level])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', default='', help='where and when it was fetched (kept as _source)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    with open(a.page, encoding='utf-8', errors='replace') as f:
        got = runs(f.read())
    with open(a.out, 'w', encoding='utf-8') as f:
        f.write('{\n "_source": ' + json.dumps(a.source, ensure_ascii=False) + ',\n "trails": [\n'
                + ',\n'.join('  ' + json.dumps(r, ensure_ascii=False) for r in got) + '\n ]\n}\n')
    print(len(got), 'trails ->', a.out)


if __name__ == '__main__':
    main()
