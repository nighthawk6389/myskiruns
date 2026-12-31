"""Kimberley: from the trail map PDF (regen.sh fetches it), the inputs pdf_resort.py reads.

- Image: the page over its painting (CLIP) at SCALE. The painting is embedded at 100 dpi; the 2018 PDF (skimap.org
  16307) embeds the same picture at 150, and it is swapped in before the page is rendered (matte_pdf_layer.py --replace). The
  key's box, which the painting's edge would cut in two, is left out: the painting goes on there (KEY_BOX).
- Lines: every run is a filled outline about 1 pt wide, whole, on under its symbols (pdf_outline_lines.py: centre lines),
  drawn in the steps in SEQ. The patrol boundary, the ski boundary, the faces' dashes, the lifts, the white kids'
  trail, the arrowheads and the wide green band of the Easy Way Down (traced in decisions.py) are fills in other steps.
- Numbers: white, in the run's symbol, as outlined digits (letters.json, read once on tools/trailmap/pdf_glyphs.py's contact
  sheet). The symbol is the shape under them: a green disc, a blue square, a black diamond, or two black diamonds.

Writes in $KIMBERLEY_WORK (default work/kimberley): map.png, pieces.json, printed.json (a label at every number, PDF
points), symbols.json (map px).
"""
import json
import math
import os
import subprocess
import sys

import pymupdf
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
W = os.path.abspath(os.environ.get('KIMBERLEY_WORK', os.path.join(REPO, 'work/kimberley')))
PDF, OLD = os.path.join(W, 'map_2023.pdf'), os.path.join(W, 'map_2018.pdf')
PAINTING, OLD_PAINTING = 35, 32  # the painting's xref in each
sys.path[:0] = [HERE, T]
from pdf_glyphs import letter  # noqa: E402
from resort import CLIP, SCALE, name_of  # noqa: E402

GREEN, BLUE, BLACK, BLACK2 = (0.0, 0.62, 0.3), (0.0, 0.54, 0.82), (0.14, 0.12, 0.13), (0.0, 0.01, 0.01)
SEQ = [(6, 163), (716, 739), (760, 761), (6026, 6027)]  # the drawing steps of the runs' lines (163 to 170: arrowheads)
KEY_BOX = (834, 443, 1030, 608)  # PDF points
# numbers the shapes misread (a 9 is a 6 upside down): {(symbol's middle): number}
FIX = {(157, 554): '69'}
EXTREME = ('19', '20', '21')  # the key's double diamonds: the number is across the left one


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def box(b):
    return ','.join(map(str, b))


def col(c):
    return tuple(round(v, 2) for v in c) if c else None


def image():
    png = os.path.join(W, 'map.png')
    if os.path.exists(png) and not os.environ.get('IMAGES'):
        return
    d = pymupdf.open(OLD)
    painting = os.path.join(W, 'painting.png')
    pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(d, OLD_PAINTING)).save(painting)
    print(' ', run('python3', f'{T}/matte_pdf_layer.py', '--pdf', PDF, '--out', png, '--scale', str(SCALE), '--clip',
                   box(CLIP), '--replace', f'{PAINTING}={painting}').strip())
    r = pymupdf.open(PDF)[0].get_image_rects(PAINTING)[0]
    im, p = Image.open(png).convert('RGB'), Image.open(painting)
    p = p.resize((round(r.width * SCALE), round(r.height * SCALE)), Image.LANCZOS)
    b = [round((v - o) * SCALE) for v, o in zip(KEY_BOX, CLIP[:2] * 2)]
    at = round((r.x0 - CLIP[0]) * SCALE), round((r.y0 - CLIP[1]) * SCALE)
    b = [b[0], b[1], min(b[2], im.width), min(b[3], im.height)]
    im.paste(p.crop([b[0] - at[0], b[1] - at[1], b[2] - at[0], b[3] - at[1]]), b[:2])
    im.save(png)


def lines():
    cmd = ['python3', f'{T}/pdf_outline_lines.py', PDF, '--clip', box(CLIP), '--scale', str(SCALE), '--max-width', '3',
           '--dash', '1', '--min-length', '8', '--dark', 'black', '--dark-min', '12', '--caps', '--rings',
           '--out', os.path.join(W, 'pieces.json')]
    for c, v in (('blue', BLUE), ('green', GREEN), ('black', BLACK), ('black', BLACK2)):
        cmd += ['--color', f'{c}={box(v)}']
    for a, b in SEQ:
        cmd += ['--seq', f'{a},{b}']
    print(' ', run(*cmd).strip().split('/')[-1])


def digits():
    """[(character, centre, step)]: every white digit or letter of a number."""
    g = os.path.join(W, 'glyphs.json')
    run('python3', f'{T}/pdf_glyphs.py', 'collect', PDF, '--out', g, '--color', 'white=1,1,1', '--max-size', '5.5',
        '--min-size', '0.6', '--exclude', '0,605,1074,877', '--exclude', '840,447,1074,877')
    table = json.load(open(os.path.join(HERE, 'letters.json')))
    return [(ch, q['c'], q['seq']) for q in json.load(open(g))['glyphs'] if (ch := letter(table, q))]


def symbols(page):
    """[(type, number, centre in PDF points, width)]: each symbol with a number in it."""
    chars, found = digits(), []
    for d in page.get_drawings():
        k, r = col(d.get('fill')), d['rect']
        if k not in (GREEN, BLUE, BLACK) or not (7 < r.width < 17 and 7 < r.height < 14):
            continue
        c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        t, last = '', None
        for q in sorted(chars, key=lambda q: q[1][0]):
            if math.dist(q[1], c) < .55 * r.height and q[2] > d['seqno'] and (last is None or q[1][0] - last > 1):
                t, last = t + q[0], q[1][0]  # (a digit drawn twice, one on the other: once)
        t = next((n for (x, y), n in FIX.items() if math.dist((x, y), c) < 3), t)
        if t:
            found.append(('double-diamond' if t in EXTREME else {GREEN: 'circle', BLUE: 'square', BLACK: 'diamond'}[k],
                          t, c, r.width))
    out = []
    for f in sorted(found, key=lambda f: -len(f[1])):  # (a white edge, or a double diamond's right half: the same symbol)
        if not any(math.dist(o[2], f[2]) < (6 if o[0] == 'double-diamond' else 3) for o in out):
            out.append(f)
    return out


if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    image()
    lines()
    syms, (x0, y0) = symbols(pymupdf.open(PDF)[0]), CLIP[:2]
    json.dump([{'type': t, 'group': name_of(n, t), 'src': [round((c[0] - x0) * SCALE, 2), round((c[1] - y0) * SCALE, 2)],
                'sizePt': round(w, 2)} for t, n, c, w in syms], open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
    json.dump([{'seq': 0, 'text': name_of(n, t), 'color': [1, 1, 1], 'font': 'number', 'size': 5,
                'c': [round(v, 1) for v in c], 'pts': [[round(v, 1) for v in c]]} for t, n, c, _w in syms],
              open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
    print(f'  {len(syms)} numbers:', ' '.join(
        f"{n}{ {'circle': 'g', 'square': 'b', 'diamond': 'k', 'double-diamond': 'kk'}[t]}"
        for t, n, _c, _w in sorted(syms, key=lambda s: (int(''.join(v for v in s[1] if v.isdigit())), s[1]))))
