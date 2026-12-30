"""OpenStreetMap's named runs laid over a map image, tied to it by the lifts both draw: where each run of a painting
without lines begins, turns and ends (Kirkwood). A guide for the eye, not a trace: between the lifts it is off by tens
of px, so the run itself is read on the painting (show_slopes.py, slope_trace.py).

    python3 tools/trailmap/osm_check.py fetch kirkwood --bbox south,west,north,east      # work/<id>/osm.json
    python3 tools/trailmap/osm_overlay.py kirkwood [--grid 100] 1.5 a:0,420,1000,1330 ...

resort.LIFT_ENDS: {OSM's name of a lift: ((x, y) of its base, (x, y) of its top)}, map px; resort.OSM_TIES: more
points both show, [((lat, lon), (x, y))]. A thin-plate spline through them carries the runs over. Writes
work/<id>/c/osm_<name>.png.

Requires: pip install pillow numpy scipy
"""
import argparse
import importlib.util
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import RBFInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
Image.MAX_IMAGE_PIXELS = None
COLORS = [(230, 0, 230), (0, 130, 0), (200, 90, 0), (0, 60, 220), (200, 0, 0), (0, 130, 140), (110, 0, 170)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('resort')
    ap.add_argument('--grid', type=int, default=100, help='px')
    ap.add_argument('zoom', type=float)
    ap.add_argument('crops', nargs='+', help='name:x0,y0,x1,y1 (map px)')
    a = ap.parse_args()
    spec = importlib.util.spec_from_file_location('resort', os.path.join(HERE, 'resorts', a.resort, 'resort.py'))
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    W = os.environ.get(a.resort.upper().replace('-', '_') + '_WORK', os.path.join(HERE, '../../work', a.resort))
    ways = [w for w in json.load(open(os.path.join(W, 'osm.json')))['elements'] if w.get('geometry')]
    lat0 = ways[0]['geometry'][0]['lat']

    def metres(lat, lon):
        return (lon * 111320 * math.cos(math.radians(lat0)), lat * 111320)
    src, dst = [], []
    for w in ways:
        ends = R.LIFT_ENDS.get(w.get('tags', {}).get('name')) if 'aerialway' in w['tags'] else None
        if ends:  # drawn from the base up, as OpenStreetMap has them
            for p, q in zip((w['geometry'][0], w['geometry'][-1]), ends):
                src.append(metres(p['lat'], p['lon']))
                dst.append(q)
    for (lat, lon), q in getattr(R, 'OSM_TIES', []):
        src.append(metres(lat, lon))
        dst.append(q)
    src, mid = np.array(src), np.mean(src, axis=0)
    f = RBFInterpolator((src - mid) / 1000, np.array(dst, float), kernel='thin_plate_spline', smoothing=0.0005)
    print(f'{len(src)} ties, fitted within {np.abs(f((src - mid) / 1000) - dst).max():.0f} px')

    im0 = Image.open(os.path.join(W, 'map.png')).convert('RGB')
    font, z, g = ImageFont.load_default(14), a.zoom, a.grid
    os.makedirs(os.path.join(W, 'c'), exist_ok=True)
    runs = [(w['tags'].get('name', '?'), f((np.array([metres(p['lat'], p['lon']) for p in w['geometry']]) - mid) / 1000))
            for w in ways if 'piste:type' in w['tags']]
    for crop in a.crops:
        name, box = crop.split(':')
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
        im = im0.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * z), int((y1 - y0) * z)), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        for x in range(x0 - x0 % g + g, x1, g):
            d.line([((x - x0) * z, 0), ((x - x0) * z, im.height)], fill=(150, 150, 220))
            d.text(((x - x0) * z + 1, 0), str(x), fill=(150, 0, 150), font=font)
        for y in range(y0 - y0 % g + g, y1, g):
            d.line([(0, (y - y0) * z), (im.width, (y - y0) * z)], fill=(150, 150, 220))
            d.text((0, (y - y0) * z + 1), str(y), fill=(150, 0, 150), font=font)
        for i, (n, q) in enumerate(runs):
            q, c = [tuple((p - (x0, y0)) * z) for p in q], COLORS[i % len(COLORS)]
            d.line(q, fill=c, width=2)
            d.ellipse((q[0][0] - 4, q[0][1] - 4, q[0][0] + 4, q[0][1] + 4), outline=c, width=2)
            for k in {len(q) // 3, 2 * len(q) // 3}:
                d.text(q[k], n, fill=c, font=font, stroke_width=2, stroke_fill='white')
        out = os.path.join(W, 'c', f'osm_{name}.png')
        im.save(out)
        print(out, im.size)


if __name__ == '__main__':
    main()
