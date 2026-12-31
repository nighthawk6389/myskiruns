"""Monarch Mountain's 2025-26 trail maps, a PDF of one flat picture each: the front side, No Name Basin (new that winter) and Mirkwood
Basin, a panel each. lines.py finds the drawn lines, names.py is the reading, prepare.py joins them. Read by tools/trailmap/pdf_resort.py,
panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('monarch_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same), and each picture's px
PANELS = [('front', 'Front Side'), ('noname', 'No Name Basin'), ('mirkwood', 'Mirkwood Basin')]
SHOWN = {'front': (3311, 2207), 'noname': (3588, 2392), 'mirkwood': (2424, 1616)}
SCALE = 3  # px per unit (lines.UNIT)


def box(panel):
    return (0, 0, *(v / SCALE for v in SHOWN[panel]))


# The parts of the mountain in the resort's snow report (report.json). Tops in feet: the maps' own for the Panorama chair and Mirkwood
# Basin, else the ground at the top of the part's highest lift (Garfield, Caterpillar, Breezeway, Tomichi: tools/trailmap/lift_tops.py)
AREAS = [('frontside', 'Frontside', 11625), ('learning', 'Learning Areas', 10896), ('panorama', 'Panorama Ridge', 11824),
         ('breezeway', 'Breezeway', 11654), ('no-name', 'No Name Basin', 11668), ('mirkwood', 'Mirkwood Basin', 11952)]
_TAB = {'Frontside Terrain': 'frontside', 'Learning Areas': 'learning', 'Panorama Ridge': 'panorama', 'Breezeway Terrain': 'breezeway',
        'No Name Basin': 'no-name', 'Mirkwood Basin': 'mirkwood'}
# the report's names, where they are not the maps'
ELSEWHERE = {'Tango': 'Upper Tango', 'Zorro': 'Zoro', 'Elation Ridge': 'Elation', 'Butterfly': 'Butterfly (Lessons Only)'}

_READ = [row for rows in _names.READING.values() for row in rows]
NAMES = sorted({nm for nm, _r, _l in _READ})


def _plain(nm):
    return ''.join(c for c in nm.upper() if c.isalnum())


with open(os.path.join(_here, 'report.json')) as _f:
    _PART = {_plain(nm): _TAB[tab] for nm, tab, _r in json.load(_f)['trails']}
AREA_OF = {nm: _PART[_plain(ELSEWHERE.get(nm, nm))] for nm in NAMES}
AS_PRINTED = True  # names.py spells each run
DISPLAY = {}
GLADES = {'Sunset Glades', 'North Star Glades', 'Mirkwood Trees', 'East Trees'}
NOT_GLADES = {'Glade'}  # a run of that name, the green way down
PARKS = {nm for nm, r, _l in _READ if r == 'park'}
NO_LINE = {nm: 'Its name in the trees, with no line drawn: marker at its diamond' for nm in NAMES
           if all(_names.is_marker(ln) for n, _r, ls in _READ if n == nm for ln in ls)}
