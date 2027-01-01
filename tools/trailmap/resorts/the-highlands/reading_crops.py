"""The crops names.py was read on: the bare painting with this season's names faintly over it, under a grid in map px.

    python3 tools/trailmap/resorts/the-highlands/reading_crops.py MIX ZOOM NAME:x0,y0,x1,y1 ...   # after prepare.py

MIX is how much of the printed map shows (0 the bare painting, 1 the map). Writes $THE_HIGHLANDS_WORK/crop_NAME.png.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.abspath(os.environ.get('THE_HIGHLANDS_WORK', os.path.join(HERE, '../../../../work/the-highlands')))

if __name__ == '__main__':
    mix, zoom = map(float, sys.argv[1:3])
    im = Image.blend(*(Image.open(os.path.join(W, f)).convert('RGB') for f in ('bare.png', 'map.png')), mix)
    font = ImageFont.load_default(15)
    for a in sys.argv[3:]:
        name, box = a.split(':')
        x0, y0, x1, y1 = map(int, box.split(','))
        crop = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * zoom), int((y1 - y0) * zoom)), Image.LANCZOS)
        d = ImageDraw.Draw(crop, 'RGBA')
        for lo, hi, across in ((x0, x1, True), (y0, y1, False)):
            for v in range(-(-lo // 50) * 50, hi, 50):
                p = (v - lo) * zoom
                d.line([(p, 0), (p, crop.height)] if across else [(0, p), (crop.width, p)], fill=(255, 0, 0, 110 if v % 100 == 0 else 45))
                if v % 100 == 0:
                    for q in range(0, crop.height if across else crop.width, 420 if across else 600):
                        d.text((p + 2, q) if across else (q, p + 2), str(v), fill=(200, 0, 0, 255), font=font, stroke_width=2, stroke_fill='white')
        crop.save(os.path.join(W, f'crop_{name}.png'))
        print(name, crop.size)
