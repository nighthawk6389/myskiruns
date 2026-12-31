"""Marmot Basin's run list: the status page of skimarmot.com, as report.json.

    curl -sSL -A 'Mozilla/5.0' -o work/marmot-basin/lifts.html \\
        https://www.skimarmot.com/mountain/trail-map-lift-status/
    python3 -I tools/trailmap/resorts/marmot-basin/status_report.py work/marmot-basin/lifts.html \\
        --source "..." --out tools/trailmap/resorts/marmot-basin/report.json

The page (plain curl) has a group for the lifts and one per part of the mountain ("Lower Mountain Trail Status"); a
row's heading is an icon named after its rating (#icon-green, ... #icon-orange for the parks) and the run's name.
Rows: [name, part, rating], ratings as feed_trails.py writes them (Green, Blue, Black, DoubleBlack; Park).
"""
import argparse
import html
import json
import re

RATING = {'green': 'Green', 'blue': 'Blue', 'black': 'Black', 'doubleblack': 'DoubleBlack', 'orange': 'Park'}


def text(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s)).replace('\u2019', "'").split())


def rows(page):
    out = []
    for group in page.split('<div class="lf-status-group">')[1:]:
        part = text(re.search(r'<h2>(.*?)</h2>', group, re.S)[1])
        if not part.endswith(' Trail Status'):
            continue  # the lifts
        for head in re.findall(r'<h3 class="lf-status-heading">(.*?)</h3>', group, re.S):
            out.append([text(head), part.removesuffix(' Trail Status'), RATING[re.search(r'#icon-(\w+)', head)[1]]])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    trails = rows(open(a.page, encoding='utf-8').read())
    with open(a.out, 'w') as f:
        json.dump({'_source': a.source, 'trails': trails}, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(f'{len(trails)} trails -> {a.out}')


if __name__ == '__main__':
    main()
