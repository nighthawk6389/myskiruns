"""Check sheets for runs painted as slopes with no line (a resort's slopes.py, traced by slope_trace.py: Gore,
Kirkwood): each path (magenta, its ends ringed) and the other line pieces (cyan, with their ids) on a zoomed crop
with a grid in map px, on the bare painting or on the map. Before any slope is read, the grid to read its points on.

    python3 tools/trailmap/show_slopes.py gore [--map] [--grid 50] 3 northstar:1180,620,1560,800 ...

Writes work/<resort>/c/<name>.png ($<RESORT>_WORK overrides). Run the resort's prepare.py first.

Requires: pip install pillow (and slope_trace.py's)
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
Image.MAX_IMAGE_PIXELS = None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('resort')
    ap.add_argument('--map', action='store_true', help='on the map (default: the bare painting)')
    ap.add_argument('--grid', type=int, default=50, help='px')
    ap.add_argument('zoom', type=float)
    ap.add_argument('crops', nargs='+', help='name:x0,y0,x1,y1 (map px)')
    a = ap.parse_args()
    z, g = a.zoom, a.grid
    W = os.environ.get(a.resort.upper().replace('-', '_') + '_WORK', os.path.join(HERE, '../../work', a.resort))
    # the painting on the map's own grid: Gore's painting.png, Kirkwood's bare.png
    bare = next(f for f in ('bare.png', 'painting.png', 'map.png') if os.path.exists(os.path.join(W, f)))
    im0 = Image.open(os.path.join(W, 'map.png' if a.map else bare)).convert('RGB')
    font = ImageFont.load_default(13)
    pieces = json.load(open(os.path.join(W, 'pieces.json')))['polylines']
    os.makedirs(os.path.join(W, 'c'), exist_ok=True)
    for crop in a.crops:
        name, box = crop.split(':')
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
        im = im0.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.LANCZOS)
        d = ImageDraw.Draw(im)

        def at(p):
            return (p[0] - x0) * z, (p[1] - y0) * z
        for x in range(x0 - x0 % g + g, x1, g):
            d.line([at((x, y0)), at((x, y1))], fill=(150, 150, 220))
            d.text((at((x, 0))[0] + 1, 0), str(x), fill=(150, 0, 150), font=font)
        for y in range(y0 - y0 % g + g, y1, g):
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
