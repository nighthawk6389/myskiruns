"""A resort's lift tops, for its area elevations (resort.AREAS) where the resort publishes none: each lift's two ends
as OpenStreetMap draws the lift, and the ground there on an elevation model through api.opentopodata.org: the USGS's
10 m one (NED; US resorts only), or with --dataset srtm30m the 30 m SRTM (Revelstoke). The map's own printed
elevations and the resort's come first; this is for the rest.

    python3 tools/trailmap/osm_check.py fetch <id> --bbox south,west,north,east     # work/<id>/osm.json
    python3 tools/trailmap/lift_tops.py <id> [--dataset srtm30m]

Prints each lift's two ends (m) and its top in feet. Run once and write the results into the resort's resort.py,
with where they came from (Crested Butte, Mount Snow).
"""
import argparse
import json
import os
import subprocess
import time

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))


def ground(points, dataset):
    q = '|'.join(f'{lat},{lon}' for lat, lon in points)
    out = subprocess.run(['curl', '-sS', '-m', '60', f'https://api.opentopodata.org/v1/{dataset}?locations={q}'],
                         capture_output=True, text=True).stdout
    return [r['elevation'] for r in json.loads(out)['results']]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('resort')
    ap.add_argument('--dataset', default='ned10m')
    args = ap.parse_args()
    d = json.load(open(os.path.join(REPO, 'work', args.resort, 'osm.json')))
    for e in d.get('elements', d):
        t = e.get('tags', {})
        if e.get('type') != 'way' or 'aerialway' not in t or not e.get('geometry'):
            continue
        g = e['geometry']
        a, b = ground([(g[0]['lat'], g[0]['lon']), (g[-1]['lat'], g[-1]['lon'])], args.dataset)
        print(f"{t.get('name')}: ends {a:.0f} m, {b:.0f} m; top {max(a, b) / 0.3048:,.0f} ft")
        time.sleep(1.1)  # the public API allows one request a second


if __name__ == '__main__':
    main()
