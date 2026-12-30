"""Vail's 2026-27 images on the 2025-26 images' grid. The new files are last season's paintings re-exported, each in a
slightly different frame over a band of partners' logos; every reading (names.py) and decision (decisions.py) is a
point on the old frame, so each new image is brought back onto it: the Front Side is only shifted (6 px, cropped), the
other two are 1.6% and 0.1% smaller. AFFINE is old px -> new px, from tools/trailmap/editions_diff.py (medians
0.05-0.08 px). A new season's re-export needs only its new affines here, and its changed places looked at.

    python3 tools/trailmap/resorts/vail/align.py    # $VAIL_WORK/<panel>_2026-27.png -> $VAIL_WORK/<panel>.png
"""
import cv2
import numpy as np
from PIL import Image

from common import work

Image.MAX_IMAGE_PIXELS = None
SIZE = {'front-side': (4990, 2594), 'back-bowls': (4990, 2028), 'blue-sky': (4990, 3327)}
AFFINE = {
    'front-side': (1, 0, 0, 0, 1, 6),
    'back-bowls': (0.9843195, 2.2e-06, 12.486773, 1e-06, 0.984259, 10.1256603),
    'blue-sky': (0.9982348, 7e-07, 12.4584369, 2.5e-06, 0.9989251, -0.0227445),
}
for p, (a, b, c, d, e, f) in AFFINE.items():
    im = np.asarray(Image.open(work(f'{p}_2026-27.png')).convert('RGB'))
    w, h = SIZE[p]
    out = cv2.warpAffine(im, np.float64([[a, b, c], [d, e, f]]), (w, h), borderMode=cv2.BORDER_REPLICATE,
                         flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP)
    Image.fromarray(out).save(work(f'{p}.png'))
    print(p, im.shape[1::-1], '->', (w, h))
