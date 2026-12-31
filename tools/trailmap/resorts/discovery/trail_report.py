"""Discovery's trail report, https://www.skidiscovery.com/trail-report/, as report.json: every run with its lift and sign.

    curl -sSL https://www.skidiscovery.com/trail-report/ -o work/discovery/report.html
    python3 -I tools/trailmap/resorts/discovery/trail_report.py work/discovery/report.html --source "..." --out tools/trailmap/resorts/discovery/report.json
"""
import argparse
import html
import json
import re


def text(t):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', t)).replace('’', "'").split())


def runs(page):
    lift, out = None, []
    for m in re.finditer(r'<h4[^>]*border-bottom[^>]*>(.*?)</h4>|<tr class="[^"]*">(.*?)</tr>', page, re.S):
        if m[1]:
            lift = re.sub(r' - (OPEN|CLOSED|ON HOLD|STANDBY)\b', '', text(m[1]), flags=re.I)
            continue
        cells = re.findall(r'<td[^>]*>(.*?)</td>', m[2], re.S)
        sign = re.search(r'alt="([^"]*)"', cells[0]) if cells else None
        if lift and len(cells) > 1 and '<h5>' not in cells[1]:
            out.append([text(cells[1]), lift, sign[1] if sign else ''])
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
