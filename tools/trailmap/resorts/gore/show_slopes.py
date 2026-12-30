"""Check sheets of the slopes slopes.py traces: each path (magenta, its ends ringed) and the 2022-23 export's strokes
(cyan, with their piece ids) on a zoomed crop with a 50 px grid, on the bare painting or on this season's map.

    python3 tools/trailmap/resorts/gore/show_slopes.py [--map] 3 northstar:1180,620,1560,800 ...

Writes $GORE_WORK/c/<name>.png. Run prepare.py first.

Requires: pip install pillow (and slope_trace.py's)
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '../..')]
W = os.environ.get('GORE_WORK', os.path.join(HERE, '../../../../work/gore'))


def main():
    args = [a for a in sys.argv[1:] if a != '--map']
    z = float(args[0])
    im0 = Image.open(os.path.join(W, 'map.png' if '--map' in sys.argv else 'painting.png')).convert('RGB')
    font = ImageFont.load_default(13)
    pieces = json.load(open(os.path.join(W, 'pieces.json')))['polylines']
    os.makedirs(os.path.join(W, 'c'), exist_ok=True)
    for a in args[1:]:
        name, box = a.split(':')
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
        im = im0.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.LANCZOS)
        d = ImageDraw.Draw(im)

        def at(p):
            return (p[0] - x0) * z, (p[1] - y0) * z
        for x in range(x0 - x0 % 50 + 50, x1, 50):
            d.line([at((x, y0)), at((x, y1))], fill=(150, 150, 220))
            d.text((at((x, 0))[0] + 1, 0), str(x), fill=(150, 0, 150), font=font)
        for y in range(y0 - y0 % 50 + 50, y1, 50):
            d.line([at((x0, y)), at((x1, y))], fill=(150, 150, 220))
            d.text((0, at((0, y))[1] + 1), str(y), fill=(150, 0, 150), font=font)
        for p in pieces:
            q = [at((c[0] * im0.width / 100, c[1] * im0.height / 100)) for c in p['points']]
            slope = 'name' in p
            d.line(q, fill=(255, 0, 255) if slope else (0, 200, 255), width=3 if slope else 2)
            d.text(q[len(q) // 2], p['name'] if slope else str(p['id']), fill=(120, 0, 120) if slope else (0, 0, 0),
                   font=font, stroke_width=2, stroke_fill='white')
            for e in (q[0], q[-1]) if slope else ():
                d.ellipse((e[0] - 5, e[1] - 5, e[0] + 5, e[1] + 5), outline=(255, 0, 0), width=2)
        out = os.path.join(W, 'c', f'{name}.png')
        im.save(out)
        print(out, im.size)


if __name__ == '__main__':
    main()
