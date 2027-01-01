"""Magic Mountain's trail map: one flat picture, 3,000 px wide, in a PDF of its own. names.py is the reading, lines.py the drawn lines and name tags,
prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are units of 3 px of the picture."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('magic_mountain_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

IMAGE = (3000, 2171)
SCALE = 3  # map px per unit
CLIP = (0, 0, IMAGE[0] / SCALE, IMAGE[1] / SCALE)  # the whole picture
SOURCE = ("Magic Mountain trail map (the resort's PDF of December 2025, its trail map page's in January 2027): its drawn lines, "
          "tools/trailmap/resorts/magic-mountain/prepare.py; percent of the map image")

# The lift each run is reached from: the map has only "East Side" and "West Side" over the sky. Tops in feet: the summit is the resort's own
# (2,850 feet); for the Green Chair and the tow the ground at their tops (tools/trailmap/lift_tops.py)
AREAS = [('summit', 'Red Chair & Black Line Quad', 2850), ('green', 'Green Chair', 2185), ('learning', 'Abracadabra & the learning area', 1504)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES = _names.GLADES
NO_LINE = {}
NOT_GLADES = set()
ELSEWHERE = {}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True  # one line a run already: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py has every run\'s')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines already run through their names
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
