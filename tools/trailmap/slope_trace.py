"""The middle of a run painted as a slope with no line (Gore Mountain: white cuts between painted trees), between a
few points read on a crop: the cheapest path over a grid that is low in the middle of the snow and high near and in
the trees, then smoothed. The counterpart of route_trace.py, which follows a drawn line.

    python3 tools/trailmap/slope_trace.py --image map.png 1035,850 1130,935 1260,1080 1440,1480 [--show check.png]

Snow is what is light and hardly coloured, and slow-zone yellow; what is narrower than FILL px across it (a slow zone's
dots, thin trees' shadows) is filled in. Names, symbols and lift lines are wider, and a path goes around them: trace on
the painting without its overprint where an export holds it as its own image (Gore's 2022-23 PDF), or give closer points
there. On a slope as wide as it is long the middle says little: pass the points themselves instead (trace(points,
straight=True) joins and smooths them). The first and last points are kept as given, the others
only steer: they move to the middle of their cut. Prints the path as JSON ([[x, y], ...], image px, simplified to
within 1 px). As a module: Slopes(image).trace(points).

Requires: pip install pillow numpy opencv-python-headless scikit-image
"""
import argparse
import json

import cv2
import numpy as np
from PIL import Image, ImageDraw
from skimage.graph import MCP_Geometric

from route_trace import simplify

Image.MAX_IMAGE_PIXELS = None
FILL = 7  # px: the dots of a slow zone, thin trees' shadows
TREES = 40.0  # cost per px off the snow
MARGIN = 60  # px around the points: the part of the grid searched
SMOOTH = 9.0  # px along the path


def joined(a, b):
    n = max(1, round(max(abs(b[0] - a[0]), abs(b[1] - a[1]))))
    return [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n + 1)]


class Slopes:
    def __init__(self, image):
        self.image = Image.open(image).convert('RGB')
        A = np.asarray(self.image).astype(np.int16)
        lo, hi = A.min(2), A.max(2)
        snow = ((lo > 170) & (hi - lo < 60)) | ((A[..., 0] > 215) & (A[..., 1] > 170) & (A[..., 2] > 70))
        snow = cv2.morphologyEx(snow.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (FILL, FILL))
        self.snow = cv2.morphologyEx(snow, cv2.MORPH_CLOSE, k)
        d = cv2.distanceTransform(self.snow, cv2.DIST_L2, 5)
        self.cost = np.where(self.snow > 0, 1 + 30 / (1 + d) ** 1.5, TREES)

    def leg(self, a, b):
        H, W = self.cost.shape
        x0, x1 = max(0, min(a[0], b[0]) - MARGIN), min(W, max(a[0], b[0]) + MARGIN)
        y0, y1 = max(0, min(a[1], b[1]) - MARGIN), min(H, max(a[1], b[1]) + MARGIN)
        g = MCP_Geometric(self.cost[y0:y1, x0:x1])
        g.find_costs([(a[1] - y0, a[0] - x0)], [(b[1] - y0, b[0] - x0)])
        return [(x + x0, y + y0) for y, x in g.traceback((b[1] - y0, b[0] - x0))]

    def middle(self, q, r=6):
        """The point within r px of q farthest from the trees (q itself off the snow)."""
        x, y = q
        c = self.cost[max(0, y - r):y + r + 1, max(0, x - r):x + r + 1]
        j, i = np.unravel_index(int(np.argmin(c)), c.shape)
        return (max(0, x - r) + int(i), max(0, y - r) + int(j)) if c[j, i] < TREES else q

    def trace(self, points, straight=False):
        """straight: the points themselves joined, only smoothed (open slopes, slopes in deep blue shade)."""
        pts = list(points) if straight else [points[0], *(self.middle(q) for q in points[1:-1]), points[-1]]
        path = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            path += (joined(a, b) if straight else self.leg(a, b))[1:]
        P = np.array(path, float)
        n = int(3 * SMOOTH)
        # each end extended straight through itself, so the smoothing leaves it where it is
        Q = np.vstack([2 * P[0] - P[n:0:-1], P, 2 * P[-1] - P[-2:-n - 2:-1]]) if len(P) > n + 1 else P
        if len(Q) > len(P):
            w = np.exp(-0.5 * (np.arange(-n, n + 1) / SMOOTH) ** 2)
            P = np.stack([np.convolve(Q[:, i], w / w.sum(), 'valid') for i in (0, 1)], 1)
        return [[round(float(x), 1), round(float(y), 1)] for x, y in simplify([tuple(p) for p in P], 1.0)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--image', required=True)
    ap.add_argument('--show', help='a 2x crop with the path in magenta')
    ap.add_argument('points', nargs='+', help='x,y')
    a = ap.parse_args()
    S = Slopes(a.image)
    out = S.trace([tuple(int(v) for v in p.split(',')) for p in a.points])
    print(json.dumps(out))
    if a.show:
        xs, ys = [p[0] for p in out], [p[1] for p in out]
        x0, y0 = int(min(xs)) - 50, int(min(ys)) - 50
        im = S.image.crop((x0, y0, int(max(xs)) + 50, int(max(ys)) + 50))
        im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
        ImageDraw.Draw(im).line([((x - x0) * 2, (y - y0) * 2) for x, y in out], fill=(255, 0, 255), width=3)
        im.save(a.show)


if __name__ == '__main__':
    main()
