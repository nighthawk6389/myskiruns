"""Bridger Bowl's trail map: its November 2025 PDF, one vector page (1440 x 810 pt) over a painting of
3,028 px. names.py is the reading, lines.py the drawn lines, prepare.py joins them; read by
tools/trailmap/pdf_resort.py. Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('bridger_bowl_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1080, 810)  # what is shown: the map, without the legend and the notices to its right
SCALE = 4  # map px per pt
IMAGE = (4320, 3240)  # px
SOURCE = ("Bridger Bowl trail map PDF (bridgerbowl.com, November 2025): its strokes, "
          "tools/trailmap/resorts/bridger-bowl/prepare.py; percent of the map image")

# The lifts whose tops the runs leave. Tops in feet: the ground at each lift's top (tools/trailmap/lift_tops.py); the ridge's is
# the map's 'Summit Elevation'
AREAS = [('lower-mountain', 'Lower Mountain', 6746), ('alpine', 'Alpine', 7370), ('powder-park', 'Powder Park', 7405),
         ('bridger', 'Bridger', 8084), ('pierres-knob', "Pierre's Knob", 7770), ('ridge', "Schlasman's & the Ridge", 8800)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {'Terrain Park'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name, with no line drawn: marker at its symbol, or on the name where it has none'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

ELSEWHERE = {"Montagne's Meadow": 'Montagne Meadow'}  # the grooming map's names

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
