"""Welch Village's two trail maps of 2026-27, each one flat picture: the front side and the Back Bowl, a panel each. lines.py finds the drawn lines,
names.py is the reading, prepare.py joins them. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py,
which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('welch_village_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same), and each picture's px
PANELS = [('front', 'Front Side'), ('back', 'Back Bowl')]
SHOWN = {'front': (1500, 1000), 'back': (1275, 1032)}
SCALE = {'front': 1.5, 'back': 3}  # px per unit (lines.UNIT of a copy lines.ZOOM times the size)


def box(panel):
    return (0, 0, *(v / SCALE[panel] for v in SHOWN[panel]))


# The three areas of the resort's snow report (report.json), two of them named on the map. Tops in feet: the ground at the top of each one's
# highest lift (Look Out Quad, Cannon Valley Quad, Belle Creek Quad: tools/trailmap/lift_tops.py); the resort gives the hill's summit as 1,060
AREAS = [('west', 'West Slopes', 1032), ('east', 'East Slopes', 1029), ('back-bowl', 'Back Bowl', 1031)]
_TAB = {name: a for a, name, _top in AREAS}

_READ = [row for rows in _names.READING.values() for row in rows]
NAMES = sorted({nm for nm, _r, _l in _READ})


def _plain(nm):
    return ''.join(c for c in nm.upper().removeprefix('THE ') if c.isalnum())


with open(os.path.join(_here, 'report.json')) as _f:
    _PART = {_plain(nm): _TAB[part] for nm, part, _r in json.load(_f)['trails']}
AREA_OF = {nm: _PART[_plain(nm)] for nm in NAMES}
AS_PRINTED = True  # names.py spells each run
DISPLAY = {}
GLADES = {'Black Forest'}
NOT_GLADES = set()
PARKS = {'Terrain Park', 'Ski Bob'}
NO_LINE = {}
