"""Holiday Valley: a crop of the map with a grid in names.py's px, to read a run's points off.

    python3 tools/trailmap/resorts/holiday-valley/reading_crops.py x0,y0,x1,y1 [zoom] [step] [out.png]
    python3 tools/trailmap/resorts/holiday-valley/reading_crops.py          # the whole mountain in 18 crops

Writes in $HOLIDAY_VALLEY_WORK/crops. A grid line's number stands left of it, or under it.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import prepare as P  # noqa: E402

im = Image.open(P.image()).convert('RGB')
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 12)
folder = os.path.join(P.W, 'crops')
os.makedirs(folder, exist_ok=True)


def crop(box, zoom, step, out):
    c = im.crop([v * P.Z for v in box])
    c = c.resize((round((box[2] - box[0]) * zoom), round((box[3] - box[1]) * zoom)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    for lo, hi, across in ((box[0], box[2], True), (box[1], box[3], False)):
        for v in range(-(-lo // step) * step, hi + 1, step):
            p = (v - lo) * zoom
            d.line([(p, 0), (p, c.height)] if across else [(0, p), (c.width, p)], fill=(255, 0, 200))
            d.text((p - 27, 1) if across else (1, p + 1), str(v), fill=(200, 0, 0), font=font, stroke_width=2, stroke_fill='white')
    c.save(out)
    print(out, c.size)


if len(sys.argv) > 1:
    box = [int(v) for v in sys.argv[1].split(',')]
    zoom, step = (float(sys.argv[2]) if len(sys.argv) > 2 else 5), (int(sys.argv[3]) if len(sys.argv) > 3 else 20)
    crop(box, zoom, step, sys.argv[4] if len(sys.argv) > 4 else os.path.join(folder, '_'.join(map(str, box)) + '.png'))
else:
    for k in range(18):
        x, y = 160 + k % 6 * 280, 170 + k // 6 * 190
        crop((x, y, x + 300, y + 210), 5, 20, os.path.join(folder, f'{k + 1:02d}.png'))
