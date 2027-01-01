"""Mont Orford's trail map. The 2026-27 map (montorford.com's page of maps) is a 1440 px JPEG; the runs' lines, names and symbols are
the 2021-22 PDF's, the same drawing in vectors (skimap.org 21460), and the app's image is that page with this season's changes
(painting.py). names.py is the reading, prepare.py joins its lines; read by tools/trailmap/pdf_resort.py."""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mont_orford_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1317.6, 640)  # the 2021-22 page's points: the map, down to the road
SCALE = 2.8  # map px per PDF point
SOURCE = ("Mont Orford 2026-27 trail map: the 2021-22 PDF's strokes (skimap.org 21460: the same drawing), joined through their "
          "printed names, tools/trailmap/resorts/mont-orford/prepare.py; percent of the map image")

# the resort's list (report.json: its conditions page): every run with its number, its area, its rating and whether it is a glade
REPORT = json.load(open(os.path.join(HERE, 'report.json')))['trails']
# the list's four areas, each with its summit as the 2021-22 map prints it
AREAS = [('orford', 'Mont Orford', 2789), ('giroux-nord', 'Mont Giroux Nord', 2067), ('giroux-est', 'Mont Giroux Est', 2067),
         ('alfred-desrochers', 'Mont Alfred-Desrochers', 2083)]
RUNS = {nm: v for runs in _names.READING.values() for nm, v in runs.items()}
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
_glades = {no for _n, no, _a, _r, kind in REPORT if kind == 'glade'}
GLADES = {nm for nm, (no, _r, _l) in RUNS.items() if no in _glades}
PARKS = {nm for nm, (no, _r, _l) in RUNS.items() if no is None}
NO_LINE = {nm: 'An area of dots over other runs, with no line drawn: marker at its sign'
           for nm, (_n, _r, ls) in RUNS.items() if all(map(lambda v: len(v) == 1 and isinstance(v[0], list) and len(v[0]) == 1, ls))}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True  # joined through the names already: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py lists every run under one')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on through their names already (prepare.py)
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
