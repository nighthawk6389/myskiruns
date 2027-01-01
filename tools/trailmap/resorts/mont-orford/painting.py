"""Mont Orford's map image. The 2026-27 map is a 1440 px JPEG; its artwork is the 2021-22 PDF's, whose runs, names and signs are
vectors: that page, brought up to this season and rendered sharp.

- The painting: the 2021-22 PDF embeds it 1463 px wide, the 2019 one the same picture 2381 px wide in louder colours. The older
  one's detail in the newer one's colours.
- This season's changes, seen by laying the JPEG on the page (M26): no purple dots or pale bands along the glades, whose signs are
  blue; the snow parks' signs in yellow, black and gold; a third snow park, Découverte, with its dots; a sign at each of the two
  mogul fields; and no titles, labels of the mountain's sides or plan of the base. The signs themselves are the key's in the
  2025-26 PDF (which prints the map flat).

    python3 tools/trailmap/resorts/mont-orford/painting.py work/mont-orford    # map.png
"""
import io
import os
import sys

import cv2
import numpy as np
import pymupdf
from fontTools.cffLib import CFFFontSet
from fontTools.pens.recordingPen import DecomposingRecordingPen

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from resort import CLIP, SCALE  # noqa: E402

# the 2026-27 JPEG's px on the 2021-22 page's points: SIFT and RANSAC, 1546 of 1849 matches, median residual 0.38 pt
M26 = ((1.01577712, 0.00142408, -100.0172), (0.00019592, 1.01566, -9.04965))

PAINTING, OLD_PAINTING = 118, 1203  # the 2021-22 PDF's image (xref), and the 2019 one's height in px: its largest image
SHIFT = (0.2, 0.5)  # px: the 2019 painting's, off the 2021-22 one's by phase correlation all over it
GLADE_BANDS = (83, 85, 87, 89, 91, 103, 105, 107, 109, 111, 113, 115, 117)  # xrefs of the forms: the purple dots, the pale bands
PHOTOS = (b'/Im2 Do', b'/Im3 Do')  # the plan of the base, a boot
OLD = {'glade': '0.596 0.396 0.668', 'park': '0.946 0.372 0.143'}  # the 2021-22 inks
NEW = {'glade': (0.14, 0.37, 0.68), 'park': (0.85, 0.58, 0.17)}  # the 2025-26 key's
GONE = [(55, 20, 210, 145), (335, 125, 455, 160), (775, 5, 1010, 42), (1100, 55, 1290, 100), (566, 312, 617, 332), (178, 332, 228, 352),
        (1135, 458, 1305, 500), (995, 505, 1320, 720), (745, 678, 845, 692), (8, 672, 95, 706)]  # titles, labels, the plan (pt)
KEY = {'park': (314.9, 749.95, 327.7, 762.75), 'moguls': (315.3, 800.7, 328.0, 813.5)}  # the signs in the 2025-26 page's key (pt)
SIGNS = [('park', (635.3, 374.3)), ('park', (723.9, 352.3)), ('park', (576.5, 281.9)),
         ('moguls', (468.6, 282.0)), ('moguls', (814.0, 258.1))]  # upper left corners (pt)
OLD_SIGNS = [(634.9, 373.9, 645.2, 384.2), (725.8, 351.5, 736.1, 361.8)]
SIDE = 9.3
BOX, LINES = (586.9, 281.1, 626.5, 298.7), [('PARC À NEIGE', 288.7), ('DÉCOUVERTE', 296.4)]  # Découverte's, its two baselines
LETTERS = 11  # xref: Fira Sans Condensed Bold, the names'
GLYPHS = {'À': 'Agrave', 'É': 'Eacute', ' ': 'space'}
DOTS = [(551, 268), (558, 271.5), (567, 281), (575, 291), (582, 300), (575, 300.5), (566, 297.5), (556, 290.5), (549, 283.5)]  # its dots'
PITCH, DOT = (5.45, 3.6), 0.8  # pt: the other parks' dots
PARK_DOTS = 95  # xref of the form that draws one of the others' dots, under the lines and names


def pixels(doc, xref):
    p = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(doc, xref))
    return np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width, 3).astype(np.float32)


def painting(doc, old):
    """The 2019 painting's detail in the 2021-22 one's colours."""
    new = pixels(doc, PAINTING)
    fine = pixels(old, max(old[0].get_images(full=True), key=lambda i: i[2])[0])
    assert new.shape[:2] == (739, 1463) and fine.shape[:2] == (OLD_PAINTING, 2381), 'another painting'
    size = fine.shape[1], fine.shape[0]
    fine = cv2.warpAffine(fine, np.array([[1, 0, SHIFT[0]], [0, 1, SHIFT[1]]]), size, borderMode=cv2.BORDER_REPLICATE)
    new = cv2.resize(new, size, interpolation=cv2.INTER_CUBIC)
    # the older one's lightness steps are the steeper: its detail is scaled to the newer one's, place by place
    blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)  # noqa: E731
    a, b = (blur(v, 3) for v in (fine, new))
    da, db = (np.sqrt(blur(((v - blur(v, 8)) ** 2).mean(2), 8)) for v in (a, b))
    gain = np.clip((db + 1) / (da + 1), 0.3, 1.2)[:, :, None]
    return np.clip(b + (fine - a) * gain, 0, 255).astype(np.uint8)


def word(shape, font, text, x, y, size):
    """The word in the page's own letters, its first at (x, y); returns where it ends."""
    for c in text:
        g = font.CharStrings[GLYPHS.get(c, c)]
        pen = DecomposingRecordingPen(font.CharStrings)
        g.draw(pen)
        at = lambda p: pymupdf.Point(x + p[0] * size / 1000, y - p[1] * size / 1000)  # noqa: E731
        if shape is not None:
            here = start = None
            for op, pts in pen.value:
                if op == 'moveTo':
                    here = start = at(pts[0])
                elif op == 'lineTo':
                    shape.draw_line(here, at(pts[0]))
                    here = at(pts[0])
                elif op == 'curveTo':
                    shape.draw_bezier(here, *map(at, pts))
                    here = at(pts[-1])
                elif here != start:
                    shape.draw_line(here, start)
            if pen.value:
                shape.finish(fill=(1, 1, 1), color=None, even_odd=False)
        x += (g.width + 7) * size / 1000
    return x


def dots(height):
    """The third snow park's dots, as drawing operators in the page's own ink (y upwards from the page's foot)."""
    area, k, out = np.array(DOTS, np.float32), 0.5523 * DOT, [f'q /CS0 cs {" ".join(map(str, NEW["park"]))} scn']
    for i in range(60):
        for j in range(30):
            x, y = 540 + i * PITCH[0] / 2, 262 + j * PITCH[1] + (i % 2) * PITCH[1] / 2
            if cv2.pointPolygonTest(area, (x, y), False) >= 0:
                y = height - y
                out.append(f'{x + DOT:.2f} {y:.2f} m')
                for a, b in (((1, 0), (0, 1)), ((0, 1), (-1, 0)), ((-1, 0), (0, -1)), ((0, -1), (1, 0))):
                    c = (x + a[0] * DOT + b[0] * k, y + a[1] * DOT + b[1] * k, x + b[0] * DOT + a[0] * k, y + b[1] * DOT + a[1] * k,
                         x + b[0] * DOT, y + b[1] * DOT)
                    out.append(' '.join(f'{v:.2f}' for v in c) + ' c')
                out.append('f')
    return '\n'.join(['', *out, 'Q']).encode()


def decouverte(doc, page):
    """The third snow park, new since: its dots, and its sign."""
    doc.update_stream(PARK_DOTS, doc.xref_stream(PARK_DOTS) + dots(page.rect.height))
    shape = page.new_shape()
    shape.draw_rect(pymupdf.Rect(BOX), radius=0.09)
    shape.finish(fill=NEW['park'], color=None)
    fonts = CFFFontSet()
    fonts.decompile(io.BytesIO(doc.extract_font(LETTERS)[3]), None)
    font = fonts[fonts.fontNames[0]]
    for text, y in LINES:
        size = 6.2
        w = word(None, font, text, 0, 0, size)
        word(shape, font, text, (BOX[0] + BOX[2] - w) / 2, y, size)
    shape.commit()


def page_2026(folder):
    """The 2021-22 page with this season's changes."""
    doc, key, old = (pymupdf.open(os.path.join(folder, f)) for f in ('map_2021-22.pdf', 'map_2025-26.pdf', 'map_2019.pdf'))
    page = doc[0]
    im = painting(doc, old)
    for x in GLADE_BANDS:
        doc.update_stream(x, b' ')
    inks = {OLD[k].encode(): ' '.join(map(str, NEW[k])).encode() for k in OLD}
    for x in [*page.get_contents(), *(f[0] for f in page.get_xobjects())]:
        s = doc.xref_stream(x)
        t = s
        for a, b in [*((v, b'') for v in PHOTOS), *inks.items()]:
            t = t.replace(a, b)
        if t != s:
            doc.update_stream(x, t)
    for r in GONE + OLD_SIGNS:
        page.add_redact_annot(pymupdf.Rect(r), fill=False)
    page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_REMOVE_IF_COVERED)
    page.replace_image(PAINTING, pixmap=pymupdf.Pixmap(pymupdf.csRGB, im.shape[1], im.shape[0], im.tobytes(), False))
    decouverte(doc, page)
    for kind, (x, y) in SIGNS:
        page.show_pdf_page(pymupdf.Rect(x, y, x + SIDE, y + SIDE), key, 0, clip=pymupdf.Rect(KEY[kind]))
    return doc


if __name__ == '__main__':
    W = sys.argv[1]
    d = page_2026(W)
    pm = d[0].get_pixmap(matrix=pymupdf.Matrix(SCALE, SCALE), clip=pymupdf.Rect(CLIP), alpha=False)
    pm.save(os.path.join(W, 'map.png'))
    print(f'map.png {pm.width}x{pm.height}')
