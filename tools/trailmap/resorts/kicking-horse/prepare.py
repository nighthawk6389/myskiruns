"""Kicking Horse: from the trail map PDF (regen.sh fetches it), the inputs pdf_resort.py reads, for its two panels.

- Images: the page over each panel's CLIP at its SCALE. The painting is embedded at 100 dpi; the resort's 2022-23 sign
  map (a second PDF) embeds the same picture six times as wide, and it is swapped in before the page is rendered
  (tools/trailmap/matte_pdf_layer.py --replace). On the ridges panel the warnings and signs printed under the
  photographs are painted over in the page's brown: they are no part of the ridges.
- Lines, main panel: the runs' strokes, each run's one stroke from end to end, drawn on under its symbols (steps 126
  to 342, and 18: Milly Goat Traverse's stretch under the zones' tint). Closed areas, zones, signs and the snowshoe
  trails (a darker blue) are strokes in other steps and colours.
- Lines, ridges panel: the photographs are windows on two wide artworks, each placed several times and cropped to
  another ridge, so every photograph is read by its own drawing steps (PHOTOS) and its lines are cut at its window.
- Numbers: white, in the run's symbol: outlined digits (letters.json, read once on tools/trailmap/pdf_glyphs.py's
  contact sheet) or live text. The symbol is the shape under them: a green disc, a light blue square, a black diamond,
  or two black diamonds drawn as one shape (rounded, on the photographs).

Writes, per panel in $KICKING_HORSE_WORK/<panel> (default work/kicking-horse): map.png, pieces.json, printed.json (a
label at every number, PDF points), symbols.json (map px).
"""
import importlib.util
import json
import math
import os
import subprocess
import sys

import pymupdf
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '../../../..'))
T = os.path.join(REPO, 'tools/trailmap')
ROOT = os.path.abspath(os.environ.get('KICKING_HORSE_WORK', os.path.join(REPO, 'work/kicking-horse')))
PDF, OLD = os.path.join(ROOT, 'mapweb.pdf'), os.path.join(ROOT, 'signs_2022-23.pdf')
PAINTING, OLD_PAINTING = 130, 68  # the painting's xref in each
sys.path[:0] = [HERE, T]
from pdf_glyphs import letter  # noqa: E402
from resort import KEY, KEY_IN, PANELS  # noqa: E402

GREEN, BLUE, BLACK = (0.22, 0.71, 0.29), (0.0, 0.65, 0.91), (0.0, 0.0, 0.0)
MAIN_STEPS = [(18, 19), (126, 343)]
# each photograph: the drawing steps (seqno) of its lines and numbers, its window (PDF points), its lines' width
PHOTOS = {
    'CPR North': ((2028, 2062), (373.0, 121.9, 738.1, 225.7)),
    'Redemption Ridge North': ((2109, 2235), (372.7, 236.3, 732.3, 373.3)),
    'T1 North': ((2235, 2300), (35.2, 441.6, 347.5, 590.5)),
    'Whitewall & Ozone': ((2300, 2370), (372.1, 383.0, 736.9, 531.7)),
    'Middle Ridge North': ((2777, 2876), (371.9, 540.2, 734.2, 691.5)),
    'T1 South': ((2876, 2970), (36.2, 284.0, 346.3, 427.7)),
    'T2': ((2970, 3064), (37.0, 121.9, 347.1, 268.5)),
    'CPR South': ((3064, 3158), (35.2, 604.3, 345.3, 770.2)),
}
SIGNS = [(355, 694, 746, 776)]  # the ridges panel's warnings and icons
OVERSIZE = 1.5  # pt: a number is this near its symbol's middle


def run(*cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode:
        sys.exit(f'{" ".join(cmd)} failed:\n{p.stdout}{p.stderr}')
    return p.stdout


def box(b):
    return ','.join(map(str, b))


def settings(panel):
    """The panel's resort.py (CLIP, SCALE)."""
    spec = importlib.util.spec_from_file_location(f'kh_{panel}', os.path.join(HERE, 'panels', panel, 'resort.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inside(p, r):
    return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]


def col(c):
    return tuple(round(v, 2) for v in c) if c else None


def image(panel, R, W):
    png = os.path.join(W, 'map.png')
    if os.path.exists(png) and not os.environ.get('IMAGES'):
        return
    if panel == 'main':
        d = pymupdf.open(OLD)
        pix = pymupdf.Pixmap(d, OLD_PAINTING)
        if pix.n - pix.alpha > 3:
            pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
        painting = os.path.join(W, 'painting.png')
        pix.save(painting)
        run('python3', f'{T}/matte_pdf_layer.py', '--pdf', PDF, '--out', png, '--scale', str(R.SCALE), '--clip',
            box(R.CLIP), '--replace', f'{PAINTING}={painting}')
        return
    pymupdf.open(PDF)[0].get_pixmap(matrix=pymupdf.Matrix(R.SCALE, R.SCALE), clip=R.CLIP, alpha=False).save(png)
    im = Image.open(png).convert('RGB')
    draw, (x0, y0) = ImageDraw.Draw(im), R.CLIP[:2]
    for b in SIGNS:
        b = [round((v - o) * R.SCALE) for v, o in zip(b, (x0, y0, x0, y0))]
        draw.rectangle(b, fill=im.getpixel((b[0] + 2, b[1] + 2)))
    im.save(png)


def cut(pts, w):
    """The stretches of a line inside the window w (all in percent of the image)."""
    def edge(q, out):  # where the way from q, inside, to out crosses the window's edge
        t = min([(hi - u) / (v - u) for u, v, hi in zip(q, out, w[2:]) if v > hi] +
                [(u - lo) / (u - v) for u, v, lo in zip(q, out, w) if v < lo])
        return [round(u + t * (v - u), 2) for u, v in zip(q, out)]
    parts, cur = [], []
    for i, q in enumerate(pts):
        if inside(q, w):
            if not cur and i:
                cur = [edge(q, pts[i - 1])]
            cur.append(q)
        elif cur:
            parts.append(cur + [edge(cur[-1], q)])
            cur = []
    return [p for p in [*parts, cur] if len(p) > 1]


def lines(panel, R, W):
    f, (x0, y0, x1, y1) = os.path.join(W, 'pieces.json'), R.CLIP
    base = ['python3', f'{T}/extract_pdf_vectors.py', PDF, '--clip', box(R.CLIP), '--scale', str(R.SCALE), '--out', f]
    if panel == 'main':
        steps = [(s, None, ['--min-width', '1.4', '--max-width', '3.1', '--min-length', '4']) for s in MAIN_STEPS]
        colours = [('green', GREEN), ('blue', BLUE), ('black', BLACK), ('black', (0.14, 0.13, 0.13))]
    else:
        steps = [(s, w, ['--min-width', '0.6', '--max-width', '1.2', '--min-length', '4'])
                 for s, w in PHOTOS.values()]
        colours = [('black', BLACK)]
    P, doc = [], None
    for s, w, args in steps:
        run(*base, *args, '--seq', box(s), *[v for c, k in colours for v in ('--color', f'{c}={box(k)}')])
        doc = json.load(open(f))
        win = (0, 0, 100, 100)
        if w:
            win = tuple(100 * (v - o) / n for v, o, n in zip(w, (x0, y0, x0, y0), (x1 - x0, y1 - y0) * 2))
        for p in doc['polylines']:
            for q in cut(p['points'], win):
                px = [((x1 - x0) * R.SCALE * a / 100, (y1 - y0) * R.SCALE * b / 100) for a, b in q]
                n = sum(math.dist(a, b) for a, b in zip(px, px[1:]))
                if n > 8:
                    P.append({**p, 'points': q, 'lengthPx': round(n, 1)})
    doc['polylines'] = [{**p, 'id': i} for i, p in enumerate(P)]
    json.dump(doc, open(f, 'w'))
    print(f'  {panel}: {len(P)} lines')


def numbers(page):
    """[(text, centre, step)]: every white digit or run of digits, glyphs and live text."""
    g = os.path.join(ROOT, 'glyphs.json')
    run('python3', f'{T}/pdf_glyphs.py', 'collect', PDF, '--out', g, '--color', 'white=1,1,1', '--max-size', '9',
        '--min-size', '0.6', '--exclude', '745,0,996,792', '--exclude', '1010,360,1212,770')
    table = json.load(open(os.path.join(HERE, 'letters.json')))
    out = [(ch, q['c'], q['seq']) for q in json.load(open(g))['glyphs'] if (ch := letter(table, q))]
    f = os.path.join(ROOT, 'live.json')
    run('python3', f'{T}/pdf_labels.py', PDF, '--out', f)
    return out + [(lab['text'], lab['c'], lab['seq']) for lab in json.load(open(f))
                  if lab['text'].isdigit() and [round(v) for v in lab['color']] == [1, 1, 1]]


def symbols(panel, R, page, digits):
    """[(type, number, centre in PDF points, half width)]: each symbol with a number in it."""
    out = []
    shapes = [(col(d['fill']), d['rect'], d['seqno'], len(d['items'])) for d in page.get_drawings()
              if col(d.get('fill')) in (GREEN, BLUE, BLACK) and 5 < d['rect'].width < 22 and 5 < d['rect'].height < 14]
    for k, r, seq, n_items in shapes:
        c = ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        if not inside(c, R.CLIP):
            continue
        if panel == 'main' and seq > PHOTOS['CPR North'][0][0]:  # (the photographs' artworks, cropped away here)
            continue
        if panel == 'ridges' and not any(a <= seq < b and inside(c, w) for (a, b), w in PHOTOS.values()):
            continue
        near = [q for q in digits if abs(q[1][1] - c[1]) < OVERSIZE + abs(q[1][0] - c[0]) * .45
                and abs(q[1][0] - c[0]) < .36 * r.width and 0 < q[2] - seq < 400]
        t = ''.join(q[0] for q in sorted(near, key=lambda q: q[1][0]))
        if not t or len(t) > 3:
            continue
        kind = {GREEN: 'circle', BLUE: 'square', BLACK: 'diamond'}[k]
        if kind == 'diamond' and r.width > 1.25 * r.height:
            kind = 'double-diamond'
        if not any(o[1] == int(t) and math.dist(o[2], c) < 2 for o in out):  # (its white edge, or its other half)
            out.append((kind, int(t), c, r.width / 2))
    return out


if __name__ == '__main__':
    page = pymupdf.open(PDF)[0]
    digits = numbers(page)
    for panel, _name in PANELS:
        R, W = settings(panel), os.path.join(ROOT, panel)
        os.makedirs(W, exist_ok=True)
        image(panel, R, W)
        lines(panel, R, W)
        syms, (x0, y0) = symbols(panel, R, page, digits), R.CLIP[:2]
        name = {i: KEY_IN.get((n, t)) or KEY[n] for i, (t, n, _c, _h) in enumerate(syms)}
        json.dump([{'type': t, 'group': name[i], 'src': [round((c[0] - x0) * R.SCALE, 2), round((c[1] - y0) * R.SCALE, 2)],
                    'sizePt': round(2 * h, 2)} for i, (t, _n, c, h) in enumerate(syms)],
                  open(os.path.join(W, 'symbols.json'), 'w'), indent=0)
        json.dump([{'seq': 0, 'text': name[i], 'color': [1, 1, 1], 'font': 'number', 'size': 5,
                    'c': [round(v, 1) for v in c], 'pts': [[round(v, 1) for v in c]]}
                   for i, (_t, _n, c, _h) in enumerate(syms)],
                  open(os.path.join(W, 'printed.json'), 'w'), indent=0, ensure_ascii=False)
        print(f'  {panel}: {len(syms)} numbers:', ' '.join(
            f"{n}{ {'circle': 'g', 'square': 'b', 'diamond': 'k', 'double-diamond': 'kk'}[t]}"
            for t, n, _c, _h in sorted(syms, key=lambda s: s[1])))
