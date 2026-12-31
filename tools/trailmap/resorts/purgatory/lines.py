"""Purgatory's drawn lines, read from its two PDFs, in the order they are drawn: [(colour, [(x, y) in pt, ...])].

- The main map (skimap.org 48835) draws its lines as filled outlines, broken for the names and the symbols: each is read
  by its centre line (tools/trailmap/pdf_outline_lines.py). The names' letters are outlines of the same colours, but each
  lies on a white halo of its own shape: a fill with a white one just round it is a letter. Some twenty lines are strokes,
  and the two shaded from blue to green are clip paths ('shaded'): Bank to Lower Bank, and Upper Bank to Bank, whose two
  colours are drawn as lines of their own too.
- The Colorado Couloir map (48836) draws its lines as 5 pt strokes, broken for the names, each twice.

A few letters without a halo (the boxes' titles) come through as short lines; names.py picks none of them.
"""
import json
import math
import os
import sys
import types

import numpy as np
import pymupdf

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
import pdf_outline_lines as OL  # noqa: E402

INK = {'main': {'green': (0.27, 0.72, 0.29), 'blue': (0.10, 0.27, 0.61), 'black': (0.14, 0.12, 0.13)},
       'couloir': {'green': (0.28, 0.71, 0.29), 'blue': (0.11, 0.27, 0.61), 'black': (0.14, 0.12, 0.12)}}
STROKE = {'main': (1.5, 1.9), 'couloir': (4.9, 5.1)}  # pt: the lines drawn as strokes
SEQ = (126, 2800)  # the main map's drawing steps between its boxes and its lifts' labels
CLIP = (293.4, 8, 1431, 664)  # pt: the main map on its page


def colour(c, panel):
    return next((k for k, v in INK[panel].items() if c and max(abs(a - b) for a, b in zip(c, v)) < 0.015), None)


def letters(drawings):
    """The drawing steps of the fills that lie on a white fill of their own shape."""
    halo = [d['rect'] for d in drawings if d['type'] == 'f' and d['fill'] and min(d['fill']) > 0.98]
    return {d['seqno'] for d in drawings if d['type'] == 'f' and max(d['rect'].width, d['rect'].height) < 15
            and any(h.contains(d['rect']) and h.width < d['rect'].width + 3 and h.height < d['rect'].height + 3 for h in halo)}


def stroke(d):
    """A stroked path's points, a few pt apart; a path in parts gives several."""
    parts = []
    for it in d['items']:
        q = np.array([(p.x, p.y) for p in it[1:]])
        if it[0] == 'c':
            t = np.linspace(0, 1, max(3, round(np.hypot(*np.diff(q, axis=0).T).sum() / 2)))[:, None]
            q = (1 - t) ** 3 * q[0] + 3 * (1 - t) ** 2 * t * q[1] + 3 * (1 - t) * t ** 2 * q[2] + t ** 3 * q[3]
        q = [tuple(p) for p in q.tolist()]
        if parts and math.dist(parts[-1][-1], q[0]) < 0.1:
            parts[-1] += q[1:]
        else:
            parts.append(q)
    return parts


def straight_ends(p, cut=1.8, back=5.0):
    """An outline's centre line hooks round to one side of its rounded end: its last points, put straight on."""
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(p), axis=0).T))]
    if s[-1] < 2 * (cut + back):
        cut, back = s[-1] / 6, s[-1] / 3
    at = lambda v: np.array([np.interp(v, s, np.array(p)[:, i]) for i in (0, 1)])  # noqa: E731
    mid = [q for q, v in zip(p, s) if cut < v < s[-1] - cut]
    ends = []
    for a, b in ((cut, cut + back), (s[-1] - cut, s[-1] - cut - back)):
        d = at(a) - at(b)
        ends.append([tuple((at(a) + d / np.hypot(*d) * cut * 0.8).tolist()), tuple(at(a).tolist())])
    return ends[0] + mid + ends[1][::-1]


def lines(pdf, panel):
    page = pymupdf.open(pdf)[0]
    D = page.get_drawings()
    out = []
    for d in D:
        k = colour(d.get('color'), panel)
        if d['type'] == 's' and k and STROKE[panel][0] <= d['width'] <= STROKE[panel][1]:
            out += [(d['seqno'], k, p) for p in stroke(d)]
    if panel == 'main':
        a = types.SimpleNamespace(glyphs=None, seq=[SEQ], rings=True, caps=True, max_width=2.4, dark=[], linked=[],
                                  undashed=list(INK['main']), dash=5.0, min_length=2.0)
        names = letters(D)
        out += [(seq, k, straight_ends([tuple(p) for p in pts]))
                for k, seq, pts, _n in OL.line_outlines(page, a, list(INK['main'].items()), [], CLIP) if seq not in names]
        for d in page.get_drawings(extended=True):
            if d['type'] == 'clip' and len(d['items']) > 4 and {it[0] for it in d['items']} == {'c'}:
                p, w = OL.centre(d['items'], True)
                if p and 1.2 < w < 2 and OL.length(p) > 10:
                    out.append((9e9, 'shaded', straight_ends([tuple(q) for q in p])))
    once = []  # the Couloir map's strokes are each drawn twice
    for _seq, k, p in sorted(out, key=lambda v: (v[0], v[2][0])):
        if not any(k == c and all(math.dist(p[round(i * (len(p) - 1))], q[round(i * (len(q) - 1))]) < 3 for i in (0, 0.5, 1)) for c, q in once):
            once.append((k, p))
    return once


def glyphs(pdf, panel):
    """The printed names' letters and symbols: [(colour, (x, y) of the middle)]."""
    page = pymupdf.open(pdf)[0]
    if panel == 'couloir':  # live text
        chars = [(s['color'], c['bbox']) for b in page.get_text('rawdict')['blocks'] for ln in b.get('lines', ())
                 for s in ln['spans'] if 25 < s['size'] < 30 for c in s['chars'] if c['c'].strip()]
        return [(colour([(c >> n & 255) / 255 for n in (16, 8, 0)], panel), ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2)) for c, b in chars]
    D = page.get_drawings()
    names = letters(D)
    return [(colour(d['fill'], panel), ((d['rect'].x0 + d['rect'].x1) / 2, (d['rect'].y0 + d['rect'].y1) / 2))
            for d in D if d['seqno'] in names and d['type'] == 'f' and colour(d['fill'], panel)]


if __name__ == '__main__':  # lines.py <work folder>: each panel's lines.json, for tools/trailmap/line_tiles.py
    for f, panel in (('purgatory_2026-27.pdf', 'main'), ('couloir_2026-27.pdf', 'couloir')):
        L = lines(os.path.join(sys.argv[1], f), panel)
        json.dump(L, open(os.path.join(sys.argv[1], panel, 'lines.json'), 'w'))
        n = [sum(math.dist(a, b) for a, b in zip(p, p[1:])) for _k, p in L]
        print(panel, len(L), {k: sum(c == k for c, _p in L) for k in INK[panel]}, 'shortest', [round(v, 1) for v in sorted(n)[:12]])
