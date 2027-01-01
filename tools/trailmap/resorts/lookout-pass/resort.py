"""Lookout Pass's trail map, its front side and the inset of its Northstar side, a panel each: page 2 of the brochure linked on the resort's
trail map page, strokes and outlined names over VistaMap's paintings, all vectors. lines.py is the drawn lines, names.py the reading,
prepare.py joins them. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES,
AREA_OF and the rest from here). Points are the page's."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location('lookout_pass_' + name, os.path.join(_here, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_names, _lines = _load('names'), _load('lines')

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same), and each picture's px per pt
PANELS = [('front', 'Front Side'), ('north', 'Northstar Side')]
SCALE = {'front': 3.3, 'north': 4.5}
SOURCE = {p: (f"Lookout Pass trail map brochure PDF, {name} (skilookout.com): its strokes, "
              "tools/trailmap/resorts/lookout-pass/prepare.py; percent of the map image") for p, name in PANELS}


def box(panel):
    return _lines.BOX[panel]


# The lifts the resort's snow report lists its trails under (report.json). Tops in feet, as the map prints them; the Success chair's is the
# ground at its top (tools/trailmap/lift_tops.py)
AREAS = [('eagle-peak', 'Eagle Peak Quad', 6150), ('timberwolf', 'Timberwolf Triple', 5650), ('peak-1', 'Peak 1 Quad', 5650),
         ('northstar', 'Northstar Double', 5650), ('success', 'Success Triple', 4813)]
# the report's names, where they are not the map's
ELSEWHERE = {'Quicksilver': 'Quick Silver', 'Silver & Gold Glades': 'Silver and Gold Glades'}

_READ = [row for rows in _names.READING.values() for row in rows]
NAMES = sorted({nm for nm, _r, _l in _READ})


def _plain(nm):
    return ''.join(c for c in nm.upper() if c.isalnum())


with open(os.path.join(_here, 'report.json')) as _f:
    _PART = {_plain(nm): lift for nm, lift, _rating in json.load(_f)['trails']}
AREA_OF = {nm: _PART[_plain(ELSEWHERE.get(nm, nm))] for nm in NAMES}
AS_PRINTED = True  # names.py spells each run
DISPLAY = {}
GLADES, NOT_GLADES = {nm for nm in NAMES if nm.endswith('Glades')}, set()
PARKS = {'Rolling Thunder', 'Huckleberry Jam Terrain Park', 'Progression Park'}  # the orange bands, a terrain park in the key
NO_LINE = {nm: 'A name and a symbol in the trees, with no line: marker at the symbol' for nm in NAMES
           if all(_names.is_marker(ln) for n, _r, ls in _READ if n == nm for ln in ls)}
