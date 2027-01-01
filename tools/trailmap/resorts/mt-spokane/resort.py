"""Mt. Spokane's 2026-27 trail maps, its front and back sides, a panel each: the two PDFs of the resort's trail map page, strokes and outlined
names over VistaMap's paintings (18,735 and 9,933 px wide). lines.py is the drawn lines, names.py the reading, prepare.py joins them. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here).
Points are each PDF's."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    spec = importlib.util.spec_from_file_location('mt_spokane_' + name, os.path.join(_here, name + '.py'))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


_names, _lines = _load('names'), _load('lines')

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same), and each picture's px per pt
PANELS = [('front', 'Frontside'), ('back', 'Backside')]
SCALE = {'front': 2.25, 'back': 3.2}
SOURCE = {p: (f"Mt. Spokane {name.lower()} trail map PDF 2026-27 (mtspokane.com): its strokes, "
              "tools/trailmap/resorts/mt-spokane/prepare.py; percent of the map image") for p, name in PANELS}


def box(panel):
    return _lines.BOX[panel]


# The lifts of the resort's own trail report (report.json). Tops in feet: the summit as the maps print it for the two that end there, else the
# ground at the lift's top (tools/trailmap/lift_tops.py)
AREAS = [('vista-cruiser', 'Vista Cruiser', 5889), ('illuminator-parkway', 'Illuminator & Parkway Express', 5790),
         ('beginners-luck', "Beginner's Luck", 4545), ('hidden-treasure', 'Hidden Treasure', 5326), ('northwood', 'Northwood', 5889)]
# the report's names, where they are not the maps'
ELSEWHERE = {'B29': 'B-29', 'Siesta': 'Lower Siesta', 'To Vista Cruiser': 'Trail to Vista Cruiser',
             'Lost 200': 'Lost 200–Upper', 'Upper Nastar': 'Nastar-Upper', 'Lower Nastar': 'Nastar-Lower', 'Rock Slide': 'Rockslide',
             'Rulon Run': 'Rulon', 'Upper Northwest Passage': 'Upper NW Passage', 'Half Hitch Terrain Park': 'Half Hitch', "Lu's Laine": "Lu's Lane",
             'Skid Row': 'Skid Road', "Qualchan's Leap": "Qualchan's Leap-Upper"}
# the runs it leaves out, by the lift they are reached from; and two it lists under two lifts, beside the second
AREA_TOO = {'To Hidden Treasure': 'illuminator-parkway', 'Trail to Ridge Run': 'illuminator-parkway', 'To Parkway Express': 'hidden-treasure',
            'Lamonga': 'hidden-treasure', "Johnson's Run": 'beginners-luck', 'Short Shot': 'beginners-luck'}

_READ = [row for rows in _names.READING.values() for row in rows]
NAMES = sorted({nm for nm, _r, _l in _READ})


def _plain(nm):
    return ''.join(c for c in nm.upper() if c.isalnum())


with open(os.path.join(_here, 'report.json')) as _f:
    _PART = {}
    for _nm, _lift, _none in json.load(_f)['trails']:  # the first lift it is listed under
        _PART.setdefault(_plain(_nm), _lift)
AREA_OF = {nm: AREA_TOO.get(nm) or _PART[_plain(ELSEWHERE.get(nm, nm))] for nm in NAMES}
AS_PRINTED = True  # names.py spells each run
DISPLAY = {}
GLADES, NOT_GLADES = set(), set()  # none is printed as one
PARKS = {'Half Hitch Terrain Park', 'Lamonga', 'Lamonga Pass'}  # the orange bands, "freestyle terrain" in the key
NO_LINE = {nm: 'Its symbol and name, with no line of its own: marker at the symbol' for nm in NAMES
           if all(_names.is_marker(ln) for n, _r, ls in _READ if n == nm for ln in ls)}
