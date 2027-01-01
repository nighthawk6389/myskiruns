"""Belleayre's trail map: one flat picture in the resort's December 2026 sheet, 4,757 px wide in the edition before (painting.py). names.py is the
reading, lines.py the drawn lines, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are units of 4 px of the picture."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('belleayre_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1189.25, 791.25)  # the whole picture
SCALE = 3.2  # map px per unit: four fifths of the picture's own
IMAGE = (3806, 2532)
SOURCE = ("Belleayre trail map, December 2026 and 2024-26 (skimap.org's copies): its drawn lines, "
          "tools/trailmap/resorts/belleayre/prepare.py; percent of the map image")

# The lift each run is reached from: the map names no areas. Tops in feet: printed on the map for the three summits (3,429', 3,360', 3,325'); for the
# Lightning Quad the ground at its top (tools/trailmap/lift_tops.py)
AREAS = [('gondola', 'Catskill Thunder Gondola & Hawk Quad', 3429), ('overlook', 'Overlook Quad', 3360),
         ('belleayre', 'Belleayre Express', 3325), ('lower', 'Lightning Quad & the carpets', 2502)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
PARKS = _names.PARKS
GLADES = {nm for nm in NAMES if nm.endswith((' Glade', ' Glades'))}
NO_LINE = {nm: 'A learning area, with no line drawn: marker at its name'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}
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
