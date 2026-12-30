"""Winter Park: the 2026-27 map PDF on the 2025-26 page's frame, with that edition's sharper painting.

    python3 tools/trailmap/resorts/winter-park/align.py      # regen.sh runs it, from the repo root

Reads, in $WINTER_PARK_WORK (default work/winter-park), winterpark_2026-27.pdf (1764 x 1242 pt: the 2025-26 page
drawn 0.777% larger, its corner 4.5 and 18.1 pt further in) and winterpark_2025-26.pdf (1728 x 1206 pt); writes
winterpark.pdf, the file every other script reads: the 2026-27 page scaled back by one cm operator put before its
contents, so the map keeps its clip (40,165,1360,1150), its px and its decisions' points, and this season's painting
(3600 x 3904 px, stretched: 2.1 px/pt across) replaced by last season's embedded copy of the same picture (9000 x
6375 px, 5.2 px/pt), stream for stream. SCALE and the two offsets are the least-squares fit of the 464 ends of the
232 trail lines, which the two editions share: median residual 0.01 px across and 0.03 down at 3.2 px/pt.
"""
import os

import pymupdf

SCALE, DX, DY = 1.0077689, 44.7799 - 40 * 1.0077689, 184.4168 - 165 * 1.0077689  # old pt -> new pt, from the top left
W = os.environ.get('WINTER_PARK_WORK', 'work/winter-park')
doc = pymupdf.open(os.path.join(W, 'winterpark_2026-27.pdf'))
old = pymupdf.open(os.path.join(W, 'winterpark_2025-26.pdf'))
page = doc[0]


def painting(d):
    """The painting: the page's largest image."""
    return max(d[0].get_images(full=True), key=lambda im: im[2] * im[3])[0]


to, fr = painting(doc), painting(old)
doc.update_stream(to, old.xref_stream_raw(fr), compress=False)
for k in ('Width', 'Height', 'Filter', 'ColorSpace', 'BitsPerComponent', 'Decode', 'DecodeParms'):
    kind, v = old.xref_get_key(fr, k)
    assert kind != 'xref', (k, v)
    doc.xref_set_key(to, k, v if kind != 'null' else 'null')

h = page.rect.height  # PDF space counts up from the foot
a = 1 / SCALE
head, tail = doc.get_new_xref(), doc.get_new_xref()
for x, s in ((head, f'q {a:.8f} 0 0 {a:.8f} {-DX * a:.5f} {h - (h - DY) * a:.5f} cm\n'), (tail, '\nQ\n')):
    doc.update_object(x, '<<>>')
    doc.update_stream(x, s.encode())
doc.xref_set_key(page.xref, 'Contents', '[' + ' '.join(f'{x} 0 R' for x in (head, *page.get_contents(), tail)) + ']')
doc.save(os.path.join(W, 'winterpark.pdf'), deflate=False)
print(f'winterpark.pdf: the 2026-27 page on the 2025-26 frame (scaled by {a:.6f}), painting {doc.xref_get_key(to, "Width")[1]} px wide')
