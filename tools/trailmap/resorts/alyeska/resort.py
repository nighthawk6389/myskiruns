"""Alyeska's trail map: its December 2024 winter PDF, one page (1494 x 1224 pt) of outlined strokes and live text over James
Niehues's painting (some 4,000 px wide). names.py is the reading, lines.py the drawn lines, prepare.py joins them; read by
tools/trailmap/pdf_resort.py. Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('alyeska_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (11, 11, 1221, 786)  # what is shown: the mountain, without the legend, the village's lower half and the notices
SCALE = 3.2  # map px per pt: the painting's own
IMAGE = (3872, 2480)  # px
SOURCE = ("Alyeska trail map PDF (alyeskaresort.com, December 2024): its outlined strokes, "
          "tools/trailmap/resorts/alyeska/prepare.py; percent of the map image")

# The parts of the mountain the map names in large type, and the beginners' lifts. Tops in feet: the map's Max's and Alyeska Peak, else
# the ground at the top of the tram, Glacier Bowl Express, Ted's Express and Bear Cub Quad (tools/trailmap/lift_tops.py)
AREAS = [('bear-cub', 'Bear Cub & Chair 7', 592), ('race-trail', 'Race Trail', 1633), ('north-face', 'North Face', 2312),
         ('upper-bowl', 'Upper Bowl', 2749), ('lower-bowl', 'Lower Bowl', 3302), ('headwall', 'Headwall', 3939)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {'The Refinery Terrain Park', 'North Slope Terrain Park', 'Pump Station 3 Terrain Park'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name, with no line drawn: marker at its symbol, a park\'s on its name'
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
