"""SilverStar's 2025-26 trail map, which its winter maps page still links this season: one PDF of three flattened
paintings, the front side, the back side (Putnam Creek) and the Alder Point inset. names.py is the map read on crops,
and prepare.py routes each run's line along the drawn one. Read by tools/trailmap/pdf_resort.py, panel by panel
(panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('silverstar_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front-side', 'Front Side'), ('back-side', 'Back Side'), ('alder-point', 'Alder Point')]
IMAGE = {'front-side': (2848, 1801), 'back-side': (2790, 2035), 'alder-point': (885, 801)}  # the PDF's images, by size
BOX = {'front-side': (150, 100, 2480, 1801), 'back-side': (0, 130, 2790, 1950), 'alder-point': (0, 0, 885, 801)}  # px kept
SCALE = 1

# the resort's lift and trail status page (report.json: [name, rating's icon, sector]); where it spells a run otherwise
# than the map, whose spelling the app has
_ROWS = json.load(open(os.path.join(_here, 'report.json')))['trails']
ELSEWHERE = {
    "Abbott's Gulch": "Abbot's Gulch", 'Fastback': 'Fast Back', 'Soreback': 'Sore Back', 'Busback': 'Bus Back',
    'Big Dipper': 'Big Dipper - Upper', 'Exhibition': 'Exhibition (Upper)', 'Lower Exhibition': 'Exhibition (Lower)',
    'Spruce Meadows': 'Spruce Meadow', 'Over the Hill': 'Over The Hill', "Bronco's Pitch": 'Broncos Pitch',
    'SilverStar Terrain Park': 'SilverStar Terrain Park - Main', 'Start Park': 'START Park Terrain Park',
    'Bannister Park': 'Bannister Terrain Park',
}
# its sectors, the three parks in the one each lies in, each with its top in feet: Comet's the summit as the map prints it
# (1915 m / 6283 ft), the others' the top of their highest lift (OpenStreetMap's lifts on the SRTM elevation model:
# lift_tops.py; Putnam Creek's is the Home Run Tee's)
AREAS = [('comet', 'Comet', 6283), ('attridge', 'Attridge', 6043), ('silver-woods', 'Silver Woods', 5331),
         ('putnam-creek', 'Putnam Creek', 5820), ('silver-queen', 'Silver Queen', 5417)]
_ID = {name: aid for aid, name, _e in AREAS}
_AREA = {n: _ID.get(a) for n, _i, a in _ROWS}
_READ = [row for rows in _names.READING.values() for row in rows]
_PARK_AREA = {'SilverStar Terrain Park': 'comet', 'Start Park': 'silver-queen', 'Bannister Park': 'silver-queen'}
AREA_OF = {nm: _PARK_AREA.get(nm) or _AREA[ELSEWHERE.get(nm, nm)] for nm, _r, _l in _READ}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES = {"Baker's Acres", 'Canntastic', 'Dandy Glades', 'Deer Park', 'Glade Runner', 'Gopher Glades', 'Lower Deer Park',
          'Paradise Glades', "Robin's Hood", 'Sherwood Forest', 'Silver Meadows', 'Spruce Meadows', 'Sunny Glades', 'Trinity Trees'}
PARKS = set(_PARK_AREA)
_SYMBOL = {'blue': 'blue square', 'black': 'black diamond', 'expert': 'double black diamond'}
NO_LINE = {nm: ('Named beside its park sign, with no line drawn: marker at the sign' if r == 'park'
                else f'Its name by a {_SYMBOL[r]} in the trees or on the slope, with no line drawn: marker at the symbol')
           for nm, r, lines in _READ if all(map(_names.is_marker, lines))}
