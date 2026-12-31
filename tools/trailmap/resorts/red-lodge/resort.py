"""Red Lodge Mountain's trail map: its 2025-26 PDF, flat pictures, shown from the 2024 PDF's twice as sharp copy of the same artwork
(prepare.py). lines.py finds the drawn lines, names.py is the reading, prepare.py joins them; read by
tools/trailmap/pdf_resort.py. Points are in units of 4 px (lines.UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('red_lodge_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (440, 17, 1444, 697)  # what is shown: the map with its key and notices, without the facts to its left and the frame
SCALE = 4  # map px per unit
IMAGE = (4016, 2720)  # px
SOURCE = ("Red Lodge Mountain trail map (redlodgemountain.com, 2025-26): its painted lines, "
          "tools/trailmap/resorts/red-lodge/prepare.py; percent of the map image")

# The chairs the resort's snow report lists its runs under. Tops in feet: the map's for the two peaks, else the ground at the
# top of the chair (tools/trailmap/lift_tops.py)
AREAS = [('triple-chair', 'Triple Chair', 8511), ('willow-creek', 'Willow Creek', 8340), ('stache-express', 'The Stache Express', 7965),
         ('grizzly-peak', 'Grizzly Peak', 9416), ('cole-creek', 'Cole Creek', 9390), ('palisades', 'Palisades', 8096)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
GLADES = {'Palisades Park Glade Area'}
PARKS = set()
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name and symbol, with no line drawn: marker at the symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the snow report's names
ELSEWHERE = {'Bigfoot': 'Big Foot', 'Widow Maker': 'Widowmaker', 'Big Freds': "Big Fred's", 'Buckin Chute': "Buckin' Chute",
             'Headwaters': "Headwater's Chutes", 'Palisades Park Glade Area': 'Palisades Park'}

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
