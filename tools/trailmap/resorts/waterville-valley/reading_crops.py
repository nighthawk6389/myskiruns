"""The crops names.py was read on: a picture under a grid in names.py's px, with the interactive map's lines and names on it if asked.

    python3 tools/trailmap/resorts/waterville-valley/reading_crops.py now|2016 ZOOM [--web] NAME:x0,y0,x1,y1 ...   # after prepare.py

now: painting.py's picture (this season's map). 2016: that edition laid on it (bare.jpg), the same painting under smaller names and without
the coloured bands: the slopes show between the letters. --web: web.json's lines, a guide to which slope has which name; WEB carries the
2018 edition's px, which they are in, to this season's (SIFT matches, 964 of them, half within 0.13 px).
Writes $WATERVILLE_WORK/crop_NAME.png.
"""
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import painting  # noqa: E402
import web_map  # noqa: E402

W = os.path.abspath(os.environ.get('WATERVILLE_WORK', os.path.join(HERE, '../../../../work/waterville-valley')))
WEB = (1.05388, 89.51, 11.21)  # times, plus
INK = [(255, 0, 255), (0, 100, 255), (200, 0, 120), (60, 0, 200), (110, 110, 0), (0, 59, 122)]


def source(which):
    if which == 'now':
        return cv2.imread(os.path.join(W, 'whole.png'))
    size = tuple(v * painting.K for v in painting.SIZE)
    return cv2.warpAffine(cv2.imread(os.path.join(W, 'bare.jpg')), np.array(painting.BARE) * painting.K, size, flags=cv2.INTER_LANCZOS4)


def text(im, s, at, ink, size=.45):
    cv2.putText(im, s, at, 0, size, (255, 255, 255), 4, cv2.LINE_AA)
    cv2.putText(im, s, at, 0, size, ink, 1, cv2.LINE_AA)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--web']
    im, z = source(args[0]), float(args[1])
    for crop in args[2:]:
        name, box = crop.split(':')
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
        c = im[y0 * painting.K:y1 * painting.K, x0 * painting.K:x1 * painting.K]
        c = cv2.resize(c, None, fx=z / painting.K, fy=z / painting.K, interpolation=cv2.INTER_CUBIC)
        for axis, a, b in ((0, x0, x1), (1, y0, y1)):
            for g in range(a // 20 * 20 + 20, b, 20):
                p, v = int((g - a) * z), c.copy()
                cv2.line(v, (0, p) if axis else (p, 0), (c.shape[1], p) if axis else (p, c.shape[0]), (0, 0, 0) if g % 100 else (0, 0, 255), 1)
                c = cv2.addWeighted(v, .45, c, .55, 0)
                text(c, str(g), (1, p + 5) if axis else (p - 14, 12), (0, 0, 255))
        for i, run in enumerate(web_map.kept() if '--web' in sys.argv else []):
            q = ((np.array(web_map.points(run)) * WEB[0] + WEB[1:] - (x0, y0)) * z).astype(int)
            cv2.polylines(c, [q], False, INK[i % len(INK)], 1, cv2.LINE_AA)
            seen = [p for p in q.tolist() if 0 < p[0] < c.shape[1] - 80 and 12 < p[1] < c.shape[0] - 5]
            if seen:
                text(c, run['name'], (seen[len(seen) // 2][0] + 4, seen[len(seen) // 2][1]), INK[i % len(INK)], .42)
        cv2.imwrite(os.path.join(W, f'crop_{name}.png'), c)
