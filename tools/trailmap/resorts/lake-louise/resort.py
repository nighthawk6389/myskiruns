"""The Lake Louise Ski Resort's 2025-26 trail maps, which its status page still links this season: two JPEGs, the
front side with Larch and the back side, each a painting over a block of texts (no PDF, no larger copy). names.py is
the map read on crops, and prepare.py routes each run's line along the drawn one. Read by tools/trailmap/pdf_resort.py,
panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('lake_louise_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front-side', 'Front Side & Larch'), ('back-side', 'Back Side')]
JPEG = {'front-side': 'front.jpg', 'back-side': 'back.jpg'}
BOX = {'front-side': (19, 22, 1895, 1158), 'back-side': (16, 22, 1892, 1156)}  # the painting's part of each, in px
SCALE = 1

# the resort's run list (runs.json: [number, name, rating, area]); its five areas, each with its top in feet: Whitehorn
# Mountain's as the map prints it (2637 m / 8652 ft: the Summit Chair's top), the other two the top of their highest lift
# (OpenStreetMap's lifts on the SRTM elevation model: lift_tops.py)
_ROWS = json.load(open(os.path.join(_here, 'runs.json')))['runs']
AREAS = [('front-side', 'Front Side', 8652), ('west-bowl', 'West Bowl', 8652), ('back-bowls', 'Back Bowls', 8652),
         ('larch', 'Larch', 7720), ('richardsons-ridge', "Richardson's Ridge", 7746)]
_ID = {name: aid for aid, name, _e in AREAS}
_AREA = {number: _ID[a] for number, _n, _r, a in _ROWS}
_READ = [row for rows in _names.READING.values() for row in rows]
AREA_OF = {nm: _AREA.get(number, 'front-side') for number, nm, _r, _l in _READ}  # the three parks: the front side
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES = {'Eagle Trees', 'East Bowl Trees', 'Exhibition Trees', 'Pika Trees', 'Ptarmigan Glades'}
PARKS = {nm for number, nm, _r, _l in _READ if number is None}
_SYMBOL = {'black': 'black diamond', 'expert': 'double black diamond'}
NO_LINE = {nm: ('Named on an orange sign that points at its ground, with no line drawn: marker at the sign' if r == 'park'
                else f'Its name under a {_SYMBOL[r]} on the open slope or in the trees, with no line drawn: marker at '
                     'the symbol')
           for _n, nm, r, lines in _READ if all(map(_names.is_marker, lines))}
