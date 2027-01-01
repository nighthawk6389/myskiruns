"""Eldora's trail map: its 2025-26 PDF (skimap.org 45873), one page (1296 x 972 pt) of outlined strokes and live text over James Niehues's
painting (2,817 px wide). names.py is the reading, lines.py the drawn lines, prepare.py joins them; read by tools/trailmap/pdf_resort.py.
Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('eldora_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 122, 1296, 848)  # what is shown: the mountain, without the logo above it and the legend below
SCALE = 3  # map px per pt: the painting has 2.1, the names and lines are drawn sharper
IMAGE = (3888, 2178)  # px
SOURCE = ("Eldora trail map PDF 2025-26 (skimap.org 45873): its outlined strokes, "
          "tools/trailmap/resorts/eldora/prepare.py; percent of the map image")

# The sectors of the resort's own trail list. Tops in feet: the ground at the top of the Sundance, Alpenglow and Indian Peaks lifts
# (tools/trailmap/lift_tops.py); Corona's, the map's Bryan Mountain summit
AREAS = [('little-hawk', 'Little Hawk Mountain', 9702), ('challenge', 'Challenge Mountain', 10368), ('indian-peaks', 'Indian Peaks', 10398),
         ('corona', 'Corona', 10800)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = set()  # the Woodward parks' signs stand on named runs
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name, with no line drawn: marker at its symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

ELSEWHERE = {}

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
