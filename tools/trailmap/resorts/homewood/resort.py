"""Homewood's 2026-27 trail map, a flat picture, with the lines of its 2017 map's PDF, the same drawing, laid on it. lines.py gives the drawn
lines, names.py is the reading, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are in units of 3 px of the picture
(lines.UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('homewood_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1400, 1205)  # what is shown: the whole picture
SCALE = 3  # map px per unit
SOURCE = ('Homewood trail map 2026-27 (skimap.org): the 2017 PDF\'s lines on it, tools/trailmap/resorts/homewood/prepare.py; '
          'percent of the map image')

# The four lifts with runs, and Quail Face. Tops in feet: the map's 7,880 for the Ellis Chair's and the Old Homewood Express's; the ground at
# the top of the Quail Chair, and of the Madden Chair, which the gondola replaces, ending just above it (tools/trailmap/lift_tops.py); and at
# the top of The Shoulder, Quail Face's highest run (OpenStreetMap's line)
AREAS = [('ellis', 'Ellis Chair', 7880), ('old-homewood-express', 'Old Homewood Express', 7880), ('quail-face', 'Quail Face', 7550),
         ('gondola', 'Homewood Gondola', 7280), ('quail', 'Quail Chair', 7060)]
AREA_OF = {nm: a for a, rows in _names.READING.items() for nm, _r, _ls in rows}
NAMES = sorted(AREA_OF)
GLADES = set()
NOT_GLADES = {'The Glades'}  # a run of that name, a white lane with a line
PARKS = set()  # none printed
AS_PRINTED = True  # names.py spells each run
NO_LINE = {'Hobbit Land': 'Its name and a black diamond in the trees, with no line drawn: marker at the diamond'}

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
