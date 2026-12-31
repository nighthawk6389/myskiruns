"""Attitash's trail map: its 2025-26 image, flat, with the lines of the 2023-24 web export laid on it (lines.py). names.py is the
reading, prepare.py joins the lines; read by tools/trailmap/pdf_resort.py. Points are in units of lines.IMAGE_UNIT px of the
image: points of this season's PDF."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('attitash_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (28, 27, 1448, 837)  # what is shown: the painting and the key, without the trim marks and the sponsors below
SCALE = 2.8  # map px per unit
IMAGE = (3976, 2268)  # px
SOURCE = ("Attitash trail map (attitash.com, 2025-26): the 2023-24 web export's strokes laid on it, "
          "tools/trailmap/resorts/attitash/prepare.py; percent of the map image")

# The two peaks of the resort's trail report; tops in feet: the ground at the top of each one's summit chair, The Mountaineer and
# the Flying Bear (tools/trailmap/lift_tops.py)
AREAS = [('attitash-peak', 'Attitash Peak', 2281), ('bear-peak', 'Bear Peak', 2093)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {nm for runs in _names.READING.values() for nm, (r, _ls) in runs.items() if r == 'park'}
GLADES = {nm for nm in NAMES if nm.endswith(' Glade')}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'A glade, with no line drawn: marker at its sign'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the trail report's spelling
ELSEWHERE = {'Stony Brook': 'Stoney Brook', 'Stony Brook Bypass': 'Stoney Brook Bypass', "Wilfred's Gawm": "Wildfred's Gawm",
             'The Learning Center': 'Learning Center', 'Snow Dancer': 'Snowdancer', "Cub's Cut": 'Cubs Cut',
             'Crawford Path': 'Crawfords Path', 'Bearfoot Creek Trail': 'Bearfoot Creek'}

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
