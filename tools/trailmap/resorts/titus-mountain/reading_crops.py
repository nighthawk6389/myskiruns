"""The crops names.py was read on: the map's picture under a grid in names.py's px (the picture at half its size, 4,490 px wide).

    python3 tools/trailmap/resorts/titus-mountain/reading_crops.py ZOOM NAME:x0,y0,x1,y1 ...   # after picture.png is made: NOTES.md

Writes $TITUS_MOUNTAIN_WORK/crop_NAME.png.
"""
import os
import sys

import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.abspath(os.environ.get('TITUS_MOUNTAIN_WORK', os.path.join(HERE, '../../../../work/titus-mountain')))


def text(im, s, at):
    cv2.putText(im, s, at, 0, .42, (255, 255, 255), 4, cv2.LINE_AA)
    cv2.putText(im, s, at, 0, .42, (0, 0, 255), 1, cv2.LINE_AA)


if __name__ == '__main__':
    im, z = cv2.imread(os.path.join(W, 'picture.png')), float(sys.argv[1])
    for crop in sys.argv[2:]:
        name, box = crop.split(':')
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
        c = im[y0 * 2:y1 * 2, x0 * 2:x1 * 2]
        c = cv2.resize(c, None, fx=z / 2, fy=z / 2, interpolation=cv2.INTER_AREA if z < 2 else cv2.INTER_CUBIC)
        for axis, a, b in ((0, x0, x1), (1, y0, y1)):
            for g in range(a // 20 * 20 + 20, b, 20):
                p, v = int((g - a) * z), c.copy()
                cv2.line(v, (0, p) if axis else (p, 0), (c.shape[1], p) if axis else (p, c.shape[0]), (0, 0, 0) if g % 100 else (0, 0, 255), 1)
                c = cv2.addWeighted(v, .35, c, .65, 0)
                if g % 40 == 0:
                    text(c, str(g), (1, p + 5) if axis else (p - 14, 12))
        cv2.imwrite(os.path.join(W, f'crop_{name}.png'), c)
