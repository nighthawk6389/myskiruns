"""What a new edition of a trail map changed: the new image registered on the one the app's data was built from, every
place the two differ, and the trails whose overlays pass there (docs/trail-map-playbook.md, "A new season's map").

    python3 tools/trailmap/editions_diff.py --old public/maps/loon.jpg --new work/loon/new.jpg --out work/loon/diff \\
        [--paths src/data/resorts/loon/trailPaths.json] [--box x0,y0,x1,y1] [--thresh 50] [--min 60]

--new may be a PDF (its first page, or file.pdf#2 for another, rendered at --dpi). The new image is put on the old one's
grid by an affine (SIFT, RANSAC; printed old -> new, as resort.py's keep it) and its colours fitted to the old one's.
A pixel differs when no pixel within 1 px of it in the other edition has its colour (so a re-encoding or a half-pixel
shift is no difference). --box is the part to compare, old px. Writes in --out: warped.png (the new edition on the old
grid), overview.jpg (the regions boxed, numbered), sheet_NN.jpg (each region, old left, new right) and regions.json.

Requires: pip install pillow numpy opencv-python-headless scipy (pymupdf for a PDF)
"""
import argparse
import json
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

Image.MAX_IMAGE_PIXELS = None
ROW = 900  # px: a sheet's width, two crops


def load(name, dpi):
    path, _, page = name.partition('#')
    if not path.lower().endswith('.pdf'):
        return Image.open(path).convert('RGB')
    import pymupdf
    p = pymupdf.open(path)[int(page or 1) - 1].get_pixmap(dpi=dpi)
    return Image.frombytes('RGB', (p.width, p.height), p.samples)


def register(old, new):
    """The affine old px -> new px, the inliers and their median residual."""
    sift = cv2.SIFT_create(12000)
    scale = min(1.0, 5000 / max(new.size))
    small = new.resize((round(new.width * scale), round(new.height * scale)), Image.LANCZOS) if scale < 1 else new
    ka, da = sift.detectAndCompute(np.asarray(old.convert('L')), None)
    kb, db = sift.detectAndCompute(np.asarray(small.convert('L')), None)
    pairs = [m for m, n in cv2.FlannBasedMatcher({'algorithm': 1, 'trees': 4}, {'checks': 64}).knnMatch(da, db, k=2) if m.distance < 0.7 * n.distance]
    a = np.float32([ka[m.queryIdx].pt for m in pairs])
    b = np.float32([kb[m.trainIdx].pt for m in pairs]) / scale
    M, ok = cv2.estimateAffine2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.5 / scale, maxIters=20000)
    r = np.linalg.norm(a @ M[:, :2].T + M[:, 2] - b, axis=1)[ok.ravel() > 0] * old.width / new.width
    return M, len(pairs), int(ok.sum()), float(np.median(r))


def apart(a, b):
    """Per pixel, how far b's nearest colour within 1 px is from a's."""
    best = np.full(a.shape[:2], 1e9, np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            best = np.minimum(best, np.abs(a - np.roll(b, (dy, dx), (0, 1))).max(axis=2))
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('--old', required=True)
    ap.add_argument('--new', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--paths', help="the resort's trailPaths.json: the trails each region touches")
    ap.add_argument('--box', help='x0,y0,x1,y1 of the old image to compare')
    ap.add_argument('--thresh', type=float, default=50, help='how far apart two colours are (0-255, the worst channel)')
    ap.add_argument('--min', type=int, default=60, help='px: the smallest region')
    ap.add_argument('--join', type=int, default=8, help='px: regions this near are one')
    ap.add_argument('--dpi', type=int, default=200)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    old, new = load(a.old, a.dpi), load(a.new, a.dpi)
    M, pairs, inliers, median = register(old, new)
    print(f'{a.old} {old.size}, {a.new} {new.size}: {pairs} matches, {inliers} inliers, median {median:.2f} px')
    print('old px -> new px:', tuple(round(float(v), 7) for v in M.ravel()))
    shrink = max(1.0, float(np.sqrt(abs(np.linalg.det(M[:, :2])))))
    src = np.asarray(new)
    if shrink > 1.2:  # a sharper edition: softened first, or its detail is noise on the old grid
        src = cv2.GaussianBlur(src, (0, 0), 0.45 * shrink)
    warp = cv2.warpAffine(src, M, old.size, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(255, 0, 255))
    inside = cv2.warpAffine(np.full(src.shape[:2], 255, np.uint8), M, old.size, flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP) > 0
    A = cv2.GaussianBlur(np.asarray(old), (0, 0), 0.9).astype(np.float32)
    B = cv2.GaussianBlur(warp, (0, 0), 0.9).astype(np.float32)
    for c in range(3):  # the editions' tones: a straight line through the pixels that agree
        x, y = B[..., c][inside][::97], A[..., c][inside][::97]
        for _ in range(3):
            k, m = np.polyfit(x, y, 1)
            near = np.abs(k * x + m - y) < 25
            x, y = x[near], y[near]
        B[..., c] = np.clip(k * B[..., c] + m, 0, 255)
    Image.fromarray(warp).save(os.path.join(a.out, 'warped.png'))
    # either way: what is gone has no like in the new one, what is new none in the old
    mask = (np.maximum(apart(A, B), apart(B, A)) > a.thresh) & inside
    mask[:3] = mask[-3:] = mask[:, :3] = mask[:, -3:] = False  # the edge rows, half off the other one
    if a.box:
        x0, y0, x1, y1 = (int(v) for v in a.box.split(','))
        keep = np.zeros_like(mask)
        keep[y0:y1, x0:x1] = True
        mask &= keep
    lab, _ = ndimage.label(cv2.dilate(mask.astype(np.uint8), np.ones((2 * a.join + 1,) * 2, np.uint8)))
    size = ndimage.sum(mask, lab, range(1, lab.max() + 1))
    regions = [{'box': [s[1].start + a.join, s[0].start + a.join, s[1].stop - a.join, s[0].stop - a.join], 'px': int(n)}
               for s, n in zip(ndimage.find_objects(lab), size) if n >= a.min]
    regions.sort(key=lambda r: -r['px'])
    trails = {}
    if a.paths:
        size = np.array(old.size) / 100
        for t, v in json.load(open(a.paths))['trails'].items():
            q = [np.array(v['label'], float)[None]] if v.get('label') else []
            for line in v.get('segments') or []:  # a point every 5 px or so
                p = np.array(line, float)
                for u, w in zip(p, p[1:]):
                    n = int(np.hypot(*((w - u) * size)) // 5) + 2
                    q.append(u + (w - u) * np.linspace(0, 1, n)[:, None])
            trails[t] = np.vstack(q) * size if q else np.zeros((0, 2))
    view = old.copy()
    d = ImageDraw.Draw(view)
    big, small = ImageFont.load_default(26), ImageFont.load_default(15)
    rows = []
    for i, r in enumerate(regions):
        x0, y0, x1, y1 = r['box']
        r['trails'] = sorted(t for t, q in trails.items() if len(q) and bool(
            ((q[:, 0] > x0 - 12) & (q[:, 0] < x1 + 12) & (q[:, 1] > y0 - 12) & (q[:, 1] < y1 + 12)).any()))
        d.rectangle((x0 - 4, y0 - 4, x1 + 4, y1 + 4), outline=(255, 0, 255), width=3)
        d.text((x1 + 6, y0 - 6), str(i), fill=(255, 0, 255), font=big, stroke_width=2, stroke_fill='white')
        print(i, r['box'], r['px'], 'px', ' '.join(r['trails']))
        X0, Y0, X1, Y1 = max(0, x0 - 45), max(0, y0 - 45), min(old.width, x1 + 45), min(old.height, y1 + 45)
        z = min(3.0, (ROW / 2 - 4) / (X1 - X0), 700 / (Y1 - Y0))
        w, h = max(1, round((X1 - X0) * z)), max(1, round((Y1 - Y0) * z))
        row = Image.new('RGB', (ROW, h + 20), (70, 70, 70))
        for k, im in enumerate((old, Image.fromarray(warp))):
            row.paste(im.crop((X0, Y0, X1, Y1)).resize((w, h), Image.LANCZOS), (k * ROW // 2, 20))
        ImageDraw.Draw(row).text((3, 1), f'{i}: {x0},{y0} old | new  ' + ' '.join(r['trails'])[:95], fill='white', font=small)
        rows.append(row)
    view.save(os.path.join(a.out, 'overview.jpg'), quality=80)
    json.dump(regions, open(os.path.join(a.out, 'regions.json'), 'w'), indent=0)
    sheets, h = [[]], 0
    for row in rows:
        if h + row.height > 1500 and sheets[-1]:
            sheets.append([])
            h = 0
        sheets[-1].append(row)
        h += row.height + 4
    for f in os.listdir(a.out):
        if f.startswith('sheet_'):
            os.remove(os.path.join(a.out, f))
    for n, s in enumerate(sheets):
        im = Image.new('RGB', (ROW, sum(r.height + 4 for r in s) or 1))
        y = 0
        for row in s:
            im.paste(row, (0, y))
            y += row.height + 4
        im.save(os.path.join(a.out, f'sheet_{n:02d}.jpg'), quality=88)
    print(f'{len(regions)} regions, {len(sheets)} sheets -> {a.out}')


if __name__ == '__main__':
    main()
