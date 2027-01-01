"""The crops names.py was read on: the map image under a grid in its px, with the resort's own rough lines or names.py's over it.

    python3 tools/trailmap/resorts/dodge-ridge/reading_crops.py ZOOM none|resort|names NAME:x0,y0,x1,y1 ...      # after prepare.py

resort: the lines of the resort's interactive trail map (https://app.calipassresorts.com/embed/DR/map?lists=false, fetched to embed.html): a few
points per run from its symbol on, enough to say whose a slope is. Writes $DODGE_RIDGE_WORK/c/NAME.png.
"""
import html
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import painting  # noqa: E402

W = os.path.abspath(os.environ.get('DODGE_RIDGE_WORK', os.path.join(HERE, '../../../../work/dodge-ridge')))
COLOURS = [(230, 0, 230), (200, 70, 0), (200, 0, 0), (120, 0, 170), (0, 110, 0), (0, 0, 0)]


def resort_lines():
    """[(name, [(x, y), ...]), ...] in map px"""
    page = os.path.join(W, 'embed.html')
    if not os.path.exists(page):
        subprocess.run(['curl', '-sSfL', '-A', 'Mozilla/5.0', '-o', page, 'https://app.calipassresorts.com/embed/DR/map?lists=false'], check=True)
    out = []
    for nm, body in re.findall(r'<g class="run [^"]*" data-n="([^"]*)"[^>]*>(.*?)</g>', open(page, encoding='utf-8').read(), re.S):
        d = re.search(r'class="line" d="([^"]+)"', body).group(1)
        out.append((html.unescape(nm), [(float(x) * painting.K, float(y) * painting.K) for x, y in re.findall(r'([\d.]+),([\d.]+)', d)]))
    return out


if __name__ == '__main__':
    zoom, which = float(sys.argv[1]), sys.argv[2]
    im = Image.open(os.path.join(W, 'map.png')).convert('RGB')
    font = ImageFont.load_default(14)
    os.makedirs(os.path.join(W, 'c'), exist_ok=True)
    over = resort_lines() if which == 'resort' else []
    if which == 'names':
        import names
        over = [(nm, ln) for runs in names.READING.values() for nm, (_r, lines) in runs.items() for ln in lines]
    for a in sys.argv[3:]:
        name, box = a.split(':')
        x0, y0, x1, y1 = map(int, box.split(','))
        crop = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * zoom), int((y1 - y0) * zoom)), Image.LANCZOS)
        d = ImageDraw.Draw(crop, 'RGBA')
        for lo, hi, across in ((x0, x1, True), (y0, y1, False)):
            for v in range(-(-lo // 50) * 50, hi, 50):
                p = (v - lo) * zoom
                d.line([(p, 0), (p, crop.height)] if across else [(0, p), (crop.width, p)], fill=(255, 0, 255, 90 if v % 100 else 170))
                d.text((p + 2, 1) if across else (1, p + 1), str(v), fill=(200, 0, 0), font=font, stroke_width=2, stroke_fill='white')
        for i, (nm, ln) in enumerate(over):
            q, c = [((x - x0) * zoom, (y - y0) * zoom) for x, y in ln], COLOURS[i % len(COLOURS)]
            inside = [(x, y) for x, y in q if 0 <= x < crop.width and 0 <= y < crop.height]
            if inside:
                if len(q) > 1:
                    d.line(q, fill=c, width=2)
                for x, y in q:
                    d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=c)
                d.text((inside[0][0] + 6, inside[0][1] - 16), nm, fill=c, font=font, stroke_width=2, stroke_fill='white')
        crop.save(os.path.join(W, 'c', f'{name}.png'))
        print(name, crop.size)
