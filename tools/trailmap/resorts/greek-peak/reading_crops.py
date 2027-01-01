"""The crops names.py was read on: the map under a grid in map px.

    python3 tools/trailmap/resorts/greek-peak/reading_crops.py STEP ZOOM NAME:x0,y0,x1,y1 ...   # after prepare.py

STEP is the grid's, in px: 50 at zoom 3 or 4 for the slopes, 20 at zoom 5 to 8 for the winding glades. Writes $GREEK_PEAK_WORK/crop_NAME.png.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.abspath(os.environ.get('GREEK_PEAK_WORK', os.path.join(HERE, '../../../../work/greek-peak')))

if __name__ == '__main__':
    step, zoom = int(sys.argv[1]), float(sys.argv[2])
    im = Image.open(os.path.join(W, 'map.png')).convert('RGB')
    font = ImageFont.load_default(13)
    for a in sys.argv[3:]:
        name, box = a.split(':')
        x0, y0, x1, y1 = map(int, box.split(','))
        crop = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * zoom), int((y1 - y0) * zoom)), Image.LANCZOS)
        d = ImageDraw.Draw(crop)
        for lo, hi, across in ((x0, x1, True), (y0, y1, False)):
            for v in range(-(-lo // step) * step, hi, step):
                p = (v - lo) * zoom
                d.line([(p, 0), (p, crop.height)] if across else [(0, p), (crop.width, p)], fill=(255, 0, 200))
                d.text((p + 2, 0) if across else (0, p + 1), str(v), fill=(200, 0, 0), font=font, stroke_width=2, stroke_fill='white')
        crop.save(os.path.join(W, f'crop_{name}.png'))
        print(name, crop.size)
