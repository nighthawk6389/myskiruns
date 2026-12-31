"""Lutsen Mountains' trail report: the run lists of lutsen.com's mountain report page, as report.json.

    curl -sSL -A 'Mozilla/5.0' -o work/lutsen/mountain-report.html https://www.lutsen.com/mountain-info/mountain-report
    python3 -I tools/trailmap/resorts/lutsen/mountain_report.py work/lutsen/mountain-report.html \\
        --source "..." --out tools/trailmap/resorts/lutsen/report.json

The page (plain curl) lists every run under its mountain, "Primary Runs" and "Sidecountry Runs" (the gladed ones), each
row its difficulty icon (title="Beginner" and so on) and its name. Rows: [name, mountain, rating], ratings as
feed_trails.py writes them (Green, Blue, Black, DoubleBlack); `sidecountry` lists the gladed ones' names.
"""
import argparse
import html
import json
import re

RATING = {'Beginner': 'Green', 'Intermediate': 'Blue', 'Advanced': 'Black', 'Expert': 'DoubleBlack', 'Terrain Park': 'Park'}


def rows(page):
    """The page's text from its first mountain on: mountains, list headings, ratings and names, in order."""
    page = page[page.index('<details><summary'):]
    text = [re.sub(r'\s+', ' ', html.unescape(t)).strip() for t in re.split(r'<[^>]*>', page)]
    out, side, mountain, rating, kind = [], [], None, None, None
    for t in filter(None, text):
        if re.fullmatch(r'\w+ Mountain', t):
            mountain, kind = t, None
        elif t in ('Lifts', 'Primary Runs', 'Sidecountry Runs', 'Terrain Parks'):
            kind = t
        elif t in RATING:
            rating = RATING[t]
        elif rating and mountain and kind not in (None, 'Lifts'):
            out.append([t, mountain, rating])
            if kind == 'Sidecountry Runs':
                side.append(t)
            rating = None
    return out, side


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('page')
    ap.add_argument('--source', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    trails, side = rows(open(a.page, encoding='utf-8', errors='replace').read())
    json.dump({'_source': a.source, 'trails': trails, 'sidecountry': side}, open(a.out, 'w'), indent=1, ensure_ascii=False)
    open(a.out, 'a').write('\n')
    by = {}
    for _n, mountain, _r in trails:
        by[mountain] = by.get(mountain, 0) + 1
    print(f'{len(trails)} runs {by}, {len(side)} sidecountry -> {a.out}')


if __name__ == '__main__':
    main()
