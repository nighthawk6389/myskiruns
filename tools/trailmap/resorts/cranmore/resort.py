"""Cranmore's trail map: its 2026-27 image, one flat picture whose lines are found by their ink (lines.py). names.py is the reading,
prepare.py joins the lines; read by tools/trailmap/pdf_resort.py. Points are in units of 1.5 px of the image."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('cranmore_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 912, 864)  # the whole picture
SCALE = 1.5  # map px per unit
IMAGE = (1368, 1296)  # px
SOURCE = ('Cranmore trail map (cranmore.com, 2026-27): its painted lines, tools/trailmap/resorts/cranmore/prepare.py; '
          'percent of the map image')

# The resort lists its trails by difficulty alone: here by the lift each is skied from. Tops in feet: the ground at the top of each lift
# (tools/trailmap/lift_tops.py)
AREAS = [('lookout-triple', 'Lookout Triple', 1672), ('skimobile-express', 'Skimobile Express', 1671),
         ('schneider-triple', 'Schneider Triple Chair', 1655), ('south-quad', 'South Quad', 1087),
         ('c-more-double', 'C-More Double & the carpets', 720)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {nm for runs in _names.READING.values() for nm, (r, _ls) in runs.items() if r == 'park'}
GLADES = {nm for nm in NAMES if nm.endswith((' Glade', ' Glades'))}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: ('A glade' if nm in GLADES else 'A learning area') + ', with no line drawn: marker at its ' + (
    'name' if nm == 'Gentoo Lane' else 'symbol')
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the trail report's spelling
ELSEWHERE = {'Quick Way': 'Quickway', 'Redline Glade': 'Red Line Glade', 'Gibson Chutes Glades': 'Gibson Chutes'}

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
