"""Powderhorn's painting: the 2022-23 PDF embeds it 1389 px wide, last season's (2021-22) embeds the same picture, bare, 1.7 times
as sharp. That one laid on the other's frame, for matte_pdf_layer.py --replace.

    python3 tools/trailmap/resorts/powderhorn/painting.py work/powderhorn    # painting.png
"""
import os
import sys

import cv2
import numpy as np
import pymupdf

XREF, OLD_XREF = 61, 435  # the painting in each PDF
SIZE = (1389, 1465)  # px: the 2022-23 PDF's
# that one's px on the 2021-22 one's: SIFT and RANSAC, 1374 inliers over the whole picture, median residual 0.4 px
AFFINE = np.array([[1.72840853, 0.0000387, 5.98435503], [0.0000486, 1.72860406, 1.88678283]])
ZOOM = 1.73


def pixels(pdf, xref):
    p = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.Pixmap(pymupdf.open(pdf), xref))
    return np.frombuffer(p.samples, np.uint8).reshape(p.height, p.width, 3)


if __name__ == '__main__':
    W = sys.argv[1]
    new, old = pixels(os.path.join(W, 'map_2022-23.pdf'), XREF), pixels(os.path.join(W, 'map_2021-22.pdf'), OLD_XREF)
    assert new.shape == (SIZE[1], SIZE[0], 3) and old.shape == (2405, 2405, 3), 'another painting'
    w, h = round(SIZE[0] * ZOOM), round(SIZE[1] * ZOOM)
    m = AFFINE.copy()
    m[:, :2] /= ZOOM
    # past the old picture's lower edge (below this page's) its last row goes on
    im = cv2.warpAffine(old, m, (w, h), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    d = np.abs(cv2.resize(im, SIZE, interpolation=cv2.INTER_AREA)[:1385].astype(int) - new[:1385]).mean()
    assert d < 12, f'the two paintings differ by {d:.1f} levels'
    cv2.imwrite(os.path.join(W, 'painting.png'), im[:, :, ::-1])
    print(f'painting {w}x{h}, {d:.1f} levels from the 2022-23 one')
