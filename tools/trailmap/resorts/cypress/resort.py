"""Cypress Mountain's 2026-27 trail maps, its two mountains, a panel each. Black Mountain: its PDF (skimap.org 45472), strokes over a large
painting. Mount Strachan: a flat picture, skimap.org's large copy with this season's changes (painting.py). lines.py finds the drawn lines,
names.py is the reading, prepare.py joins them. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and
decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('cypress_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same), and each picture's px
PANELS = [('black', 'Black Mountain'), ('strachan', 'Mount Strachan')]
SHOWN = {'black': (3600, 2352), 'strachan': (2485, 1625)}
SCALE = {'black': 3.6, 'strachan': 2.5}  # px per unit (lines.py)
SOURCE = {'black': ("Cypress Mountain trail map PDF 2026-27, Black Mountain (skimap.org 45472): its strokes, "
                    "tools/trailmap/resorts/cypress/prepare.py; percent of the map image"),
          'strachan': ("Cypress Mountain trail map 2026-27, Mount Strachan (cypressmountain.com): its drawn lines, "
                       "tools/trailmap/resorts/cypress/prepare.py; percent of the map image")}


def box(panel):
    return (0, 0, *(v / SCALE[panel] for v in SHOWN[panel]))


# The chairs of the resort's own trail list (report.json). Tops in feet: the map's own for the Eagle Express (Black Mountain), Raven Ridge,
# the Lions Express (Mid Mountain) and the Sky Quad (Mount Strachan), else the ground at the chair's top (tools/trailmap/lift_tops.py)
AREAS = [('eagle-express', 'Eagle Express', 3940), ('raven-ridge', 'Raven Ridge', 3872), ('sky-quad', 'Sky Quad', 4720),
         ('lions-express', 'Lions Express', 4220), ('midway', 'Midway Chair', 3419), ('easy-rider', 'Easy Rider', 3189)]
_ID = {name: a for a, name, _ft in AREAS}
# the list's names, where they are not the maps'
ELSEWHERE = {'The B-Hip': 'B-Hip', 'L.T.D': 'L.T.D. Glades', 'Elevator': 'Elevator Glades', 'Darkside': 'Darkside Glades',
             'Gibsons Glades': 'Gibson Glades', 'Cat Track': 'Cat Track (upper)'}
# the runs it leaves out
AREA_TOO = {'Ski Out': 'eagle-express', 'Access to Raven Ridge': 'raven-ridge', 'Area 51 Glades': 'sky-quad', 'Sunshine Face Glades': 'sky-quad',
            'Midway Park': 'midway'}

_READ = [row for rows in _names.READING.values() for row in rows]
NAMES = sorted({nm for nm, _r, _l in _READ})


def _plain(nm):
    return ''.join(c for c in nm.upper() if c.isalnum())


with open(os.path.join(_here, 'report.json')) as _f:
    _PART = {_plain(nm): _ID[chair] for nm, chair, _r in json.load(_f)['trails']}
AREA_OF = {nm: AREA_TOO.get(nm) or _PART[_plain(ELSEWHERE.get(nm, nm))] for nm in NAMES}
AS_PRINTED = True  # names.py spells each run
DISPLAY = {}
GLADES = {nm for nm in NAMES if nm.endswith(' Glades')} | {'L.T.D', 'Elevator', 'Darkside'}
NOT_GLADES = {'Glades'}  # a run of that name
PARKS = {nm for nm, r, _l in _READ if r == 'park'}
NO_LINE = {nm: 'Its symbol and name, with no line of its own: marker at the symbol' for nm in NAMES
           if all(_names.is_marker(ln) for n, _r, ls in _READ if n == nm for ln in ls)}
