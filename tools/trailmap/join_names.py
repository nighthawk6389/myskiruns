"""Joins a map's drawn lines into its runs as a reading says, on through the printed names: for a vector map whose lines
stop at each run's name and go on after it (Purgatory, Ski Santa Fe, Apex). The resort's names.py is the reading, in points of
the PDF's page: per run its lines, each from the top down as parts,

    (x, y)              the drawn line at this point
    ((x, y), (cx, cy))  that line's part on the point's side, cut nearest the second point
    ((x, y), 'blue')    the line at this point in another colour than the run's rating (with a cut too, if need be)
    [(x, y), ...]       points down the middle of a printed name where no line runs on both sides of it

and [[(x, y)]] a name with no line: a marker at its symbol (is_marker). joined() makes one line of them: between two drawn
parts along a curve that leaves the one and meets the other in their own directions, moved onto the middles of the
letters that stand there. L is the map's lines, [(colour, [(x, y), ...])]; a line that turns from one run's colour into
another's is 'shaded'. pieces() writes what pdf_resort.py reads. Set resort.WHOLE_LINES, or trails:apply bridges the
gaps the map leaves open. Read the runs off line_tiles.py's tiles.
"""
import json
import math
import os

import cv2
import numpy as np


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1


def along(p):
    p = np.array(p, float)
    return p, np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]


def away(q, line):
    """The point's distance from the line, and how far along it the nearest place is."""
    best, s = (9e9, 0), 0
    for a, b in zip(line, line[1:]):
        n = math.dist(a, b) or 1e-9
        t = max(0, min(1, ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / n / n))
        best = min(best, (math.dist(q, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))), s + t * n))
        s += n
    return best


def cut(p, v0, v1):
    """The stretch of the line from v0 to v1 along it."""
    p, s = along(p)
    ends = [np.array([np.interp(v, s, p[:, i]) for i in (0, 1)]) for v in (v0, v1)]
    return [tuple(q) for q in np.vstack([ends[0], p[(s > v0 + 0.01) & (s < v1 - 0.01)], ends[1]]).tolist()]


def part(L, colour, item):
    """The drawn line a reading means by a point, or by a point and the place where that line is cut (and its colour)."""
    at, *more = item if isinstance(item[0], tuple) else (item,)
    knife = next((v for v in more if isinstance(v, tuple)), None)
    colour = next((v for v in more if isinstance(v, str)), colour)
    shaded = [p for k, p in L if k == 'shaded']
    own = [p for k, p in L if k == colour]
    far, _s, p = min(((*away(at, p), p) for p in own), key=lambda v: v[0])
    if knife and far > 0.6 and shaded:
        far, _s, p = min(((*away(at, p), p) for p in shaded), key=lambda v: v[0])
    assert far < 0.6, f'no {colour} line at {at}'
    assert knife or sum(away(at, q)[0] < 1.5 for q in own) == 1, f'more than one {colour} line at {at}'
    if knife:
        here, there, end = away(at, p)[1], away(knife, p)[1], along(p)[1][-1]
        p = cut(p, 0, there) if here < there else cut(p, there, end)
    return p


def through(a, b, letters, reach=5):
    """The way from line a's end to line b's start, along the letters that stand between them."""
    (p, s), (q, t) = along(a), along(b)
    back = lambda r, u, v: np.array([np.interp(v, u, r[:, i]) for i in (0, 1)])  # noqa: E731
    far = np.hypot(*(q[0] - p[-1]))
    d0 = p[-1] - back(p, s, s[-1] - min(6, s[-1] / 2))
    d1 = back(q, t, min(6, t[-1] / 2)) - q[0]
    d0, d1 = (d / (np.hypot(*d) or 1) * far for d in (d0, d1))
    u = np.linspace(0, 1, max(3, round(far / 1.5)))[:, None]
    w = (2 * u ** 3 - 3 * u ** 2 + 1) * p[-1] + (u ** 3 - 2 * u ** 2 + u) * d0 + (3 * u ** 2 - 2 * u ** 3) * q[0] + (u ** 3 - u ** 2) * d1
    for _ in range(3):  # letter by letter nearer: the offsets' smooth part, none at the two ends
        line, length = [tuple(v) for v in w.tolist()], along(w)[1]
        tangent = np.gradient(w, axis=0)
        normal = np.c_[-tangent[:, 1], tangent[:, 0]] / np.maximum(np.hypot(*tangent.T), 1e-9)[:, None]
        at = []
        for c in letters:
            (off, v), i = away(c, line), 0
            if off < reach and 0.03 < v / length[-1] < 0.97:
                i = int(np.argmin(np.abs(length - v)))
                at.append((v / length[-1], float(np.dot(np.array(c) - w[i], normal[i]))))
        if len(at) < 3:
            break
        x, y = np.array(at).T
        n = min(4, len(at) - 1)
        base = lambda z: np.stack([z * (1 - z) * z ** k for k in range(n)], axis=1)  # noqa: E731
        c = np.linalg.lstsq(np.vstack([base(x), 0.02 * np.eye(n)]), np.r_[y, np.zeros(n)], rcond=None)[0]
        w = w + (base(length / length[-1]) @ c)[:, None] * normal
    return [tuple(v) for v in w[1:-1].tolist()]


def rounded(p, step):
    """Points a step apart, without the corners between points read on a name."""
    p, s = along(p)
    t = np.linspace(0, s[-1], max(5, round(s[-1] / step)))
    p = np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
    if len(p) > 7:
        w = np.array([1, 4, 6, 4, 1]) / 16
        for ax in (0, 1):
            v = np.r_[2 * p[0, ax] - p[2:0:-1, ax], p[:, ax], 2 * p[-1, ax] - p[-2:-4:-1, ax]]
            p[:, ax] = np.convolve(v, w, mode='valid')
    return p.tolist()


def joined(L, letters, colour, line, reach=5, step=1):
    """A line of a reading as points, and the middles of the names it runs through."""
    got = [(isinstance(it, list), it if isinstance(it, list) else part(L, colour, it)) for it in line]
    for i, (read, p) in enumerate(got):  # each drawn part from the end nearer the one before
        if read:
            continue
        if i:
            prev = got[i - 1][1][-1]
            turn = math.dist(prev, p[-1]) < math.dist(prev, p[0])
        else:
            nxt = got[1][1] if len(got) > 1 else None
            ends = [nxt[0]] if nxt and got[1][0] else [nxt[0], nxt[-1]] if nxt else None
            turn = ends and min(math.dist(p[0], e) for e in ends) < min(math.dist(p[-1], e) for e in ends)
        if turn:
            got[i] = (read, p[::-1])
    out, names_at = [], []
    for i, (read, p) in enumerate(got):
        if i and not read and not got[i - 1][0] and math.dist(out[-1], p[0]) > 3:
            gap = through(got[i - 1][1], p, letters, reach)
            names_at.append(gap[len(gap) // 2])
            out += gap
        if read:
            names_at.append(p[len(p) // 2])
        out += [tuple(q) for q in p]
    keep = [out[0]] + [b for a, b in zip(out, out[1:]) if a != b]
    return rounded(keep, step), names_at


def pieces(runs, L, letters, box, scale, folder, source, ink=None, reach=5, step=1):
    """Writes the folder's pieces.json (percent of the box) and printed.json (a label where each name is printed, in the
    page's points). runs: [(name, rating, [line, ...])]; letters: a rating's colour -> the middles of the letters in it."""
    x0, y0, x1, y1 = box
    out, labels = [], []
    for seq, (nm, rating, parts) in enumerate(runs):
        at, colour = [], (ink or {}).get(rating, rating)
        for line in parts:
            if is_marker(line):
                at.append(line[0][0])
                continue
            p, spots = joined(L, letters(colour), colour, line, reach, step)
            at += spots or [p[len(p) // 2]]
            q = cv2.approxPolyDP(np.array(p, np.float32).reshape(-1, 1, 2), 0.1, False).reshape(-1, 2).tolist()
            out.append({'id': len(out), 'cls': colour, 'name': nm,
                        'lengthPx': round(sum(math.dist(a, b) for a, b in zip(q, q[1:])) * scale),
                        'points': [[round(100 * (x - x0) / (x1 - x0), 3), round(100 * (y - y0) / (y1 - y0), 3)] for x, y in q]})
        for j, (x, y) in enumerate(at):
            c = [round(x, 1), round(y, 1)]
            labels.append({'seq': 100 * seq + j, 'text': nm, 'color': rating, 'pts': [c], 'c': c})
    with open(os.path.join(folder, 'pieces.json'), 'w') as f:
        json.dump({'_source': source, 'polylines': out}, f)
    with open(os.path.join(folder, 'printed.json'), 'w') as f:
        json.dump({'labels': labels, 'symbols': []}, f, indent=0)
    print(f'  {len(runs)} names, {len(out)} lines, {len(labels)} labels')
