"""The PDF grooming report of a Resorts of the Canadian Rockies hill (Kimberley; Nakiska's page links one too) as a
report.json: every run, groomed or not, under its mountain face, with its number on the map and its rating.

    python3 -I tools/trailmap/reports/rcr_grooming_pdf.py work/kimberley/rep/groomreport.pdf --name Kimberley \\
        --url https://skikimberley.com/pdf-view/?template=groomreport --date 2026-12-30 \\
        --area "Northstar Mountain=0,140,230,720" --area "Tamarack Ridge=230,140,400,430" ... --out report.json

The numbers and names are live text, on a page whose symbols are part of a picture under them: a run's symbol is read
from the page's pixels between its number and its name. A disc is green and a square blue; a diamond black, or two
beside each other double black. One symbol drawn on another's square is both ("black on blue"): the top one is the
rating, the one under it a fifth value. --area: a face's box on the page, in PDF points.
"""
import argparse
import json
import re

import numpy as np
import pymupdf

ZOOM = 4


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('pdf')
    ap.add_argument('--name', required=True)
    ap.add_argument('--url', required=True)
    ap.add_argument('--date', required=True)
    ap.add_argument('--area', action='append', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    page = pymupdf.open(a.pdf)[0]
    p = page.get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM))
    im = np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width, p.n)[..., :3].astype(int)
    words, rows = page.get_text('words'), []
    for spec in a.area:
        area, box = spec.split('=')
        x0, y0, x1, y1 = map(float, box.split(','))
        ws = [w for w in words if x0 <= w[0] < x1 and y0 <= w[1] < y1]
        for n in sorted((w for w in ws if re.fullmatch(r'\d+[a-z]?', w[4])), key=lambda w: w[1]):
            name = sorted((w for w in ws if w is not n and abs(w[1] - n[1]) < 3 and w[0] > n[2]), key=lambda w: w[0])
            r, g, b = np.moveaxis(im[int(n[1] * ZOOM):int(n[3] * ZOOM), int((n[2] + 1) * ZOOM):int((name[0][0] - 1) * ZOOM)], 2, 0)
            black = (r < 60) & (g < 60) & (b < 60)
            black[black.mean(axis=1) > .95] = False  # the rule under each row
            seen = {'green': ((g > r + 60) & (g > b + 60)).sum(), 'blue': ((b > r + 60) & (b > g + 40)).sum(),
                    'black': black.sum()}
            seen = [k for k, v in seen.items() if v > 6 * ZOOM * ZOOM]
            top = 'black' if 'black' in seen else 'green' if 'green' in seen else 'blue'
            assert top in seen, (n[4], name, seen)
            if top == 'black':
                xs = np.nonzero(black.any(axis=0))[0]
                ys = np.nonzero(black.any(axis=1))[0]
                top = 'doubleBlack' if xs[-1] - xs[0] > 1.1 * (ys[-1] - ys[0]) else top  # (one: 1.02, two: 1.19)
            under = [k for k in seen if k not in (top, 'black')]
            rows.append([' '.join(w[4] for w in name), area, top, n[4], *under])
    head = {'_source': f"{a.name}'s grooming report ({a.url}), read {a.date}: every run, the face it lists it under, its "
                       'rating (and the symbol under it, where it draws one on another) and its number on the map'}
    with open(a.out, 'w') as f:
        f.write('{\n ' + json.dumps('_source') + ': ' + json.dumps(head['_source'], ensure_ascii=False) + ',\n "trails": [\n  '
                + ',\n  '.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n ]\n}\n')
    print(f'wrote {a.out}: {len(rows)} runs')


if __name__ == '__main__':
    main()
