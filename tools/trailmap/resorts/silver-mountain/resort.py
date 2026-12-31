"""Silver Mountain Resort's trail map: the resort's own picture of it, small and flat. lines.py finds the drawn lines, names.py is the
reading, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are in units of 2 px (lines.UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('silver_mountain_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 960, 599)  # what is shown: the whole image
SCALE = 2  # map px per unit
IMAGE = (1920, 1198)  # px
SOURCE = ("Silver Mountain Resort trail map (silvermt.com, 2026): its drawn lines, "
          "tools/trailmap/resorts/silver-mountain/prepare.py; percent of the map image")

# The chairs, and the beginners' Prospector Adventure, as the resort's trail status page has them. Tops in feet: Kellogg Peak's as the map
# prints it, else the ground at the top of the lift (tools/trailmap/lift_tops.py)
AREAS = [('chair-1', 'Chair 1', 5652), ('chair-2', 'Chair 2', 6300), ('chair-3', 'Chair 3', 5656), ('chair-4', 'Chair 4', 6037),
         ('chair-5', 'Chair 5', 5652), ('prospector', 'Prospector Adventure', 5651)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
GLADES = {nm for nm in NAMES if nm.endswith(' Glades')}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name and symbol, with no line drawn: marker at the symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the status page's names; a run it has in parts goes by its upper one
ELSEWHERE = {'Claim Jumper': 'Clam Jumper', 'The Ridge': 'Upper Ridge', 'Wardner Peak Traverse': 'Wardner Traverse', 'Sunrise': 'Sunrise Upper',
             **{nm: 'Upper ' + nm for nm in ('Centennial', 'Gold', 'North Star', 'Northern Lights', 'Quicksilver', 'Steep & Deep', 'T2D2',
                                             'Terrible Edith')}, 'Tamarack': 'West Tamarack'}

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
