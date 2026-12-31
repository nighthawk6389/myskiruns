"""The symbols on 49 Degrees North's image of names and symbols (49N-Map-Overlay.gif, flat colours on nothing), as
names.py records them: each blue square, green circle and black diamond by its size and how much of its box it fills, in
the page's units. "half" is the left one of a pair of diamonds, half behind the other. Cherub's diamond, which its name
touches, is not found: it was read by eye.

    python3 -I tools/trailmap/resorts/49-degrees-north/checks/symbols.py work/49-degrees-north/49N-Map-Overlay.gif
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

INK = {'blue': (0, 143, 216), 'green': (53, 162, 17), 'black': (0, 0, 0)}


def kind(ink, q):
    h, w = q.shape
    fill, mid = q.mean(), q[h // 2].mean()
    if ink == 'blue':
        return 'square' if 28 <= w <= 50 and abs(w - h) <= 4 and fill > .93 else None
    if ink == 'green':
        return 'circle' if 24 <= w <= 45 and abs(w - h) <= 4 and .74 < fill < .83 else None
    if 30 <= w <= 65 and abs(w - h) <= 6 and .45 < fill < .58 and mid > .9:
        return 'diamond'
    return 'half' if 20 <= w <= 45 and 40 <= h <= 65 and .3 < fill < .62 and mid > .35 and q[:, 0].mean() < .2 else None


def main():
    im = Image.open(sys.argv[1]).convert('RGBA')
    a, k = np.asarray(im).astype(int), im.width / 1098
    found = []
    for ink, c in INK.items():
        lab, _n = ndimage.label((a[..., 3] > 0) & (np.abs(a[..., :3] - c).max(2) < 60))
        for i, s in enumerate(ndimage.find_objects(lab), 1):
            t = kind(ink, lab[s] == i)
            if t:
                found.append((round((s[1].start + s[1].stop) / 2 / k, 2), round((s[0].start + s[0].stop) / 2 / k, 2), t))
    for x, y, t in sorted(found):
        print(f'{x:7.2f} {y:7.2f} {t}')
    print(len(found), 'found')


if __name__ == '__main__':
    main()
