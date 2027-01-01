"""Mad River Glen's trail map: its 2026-27 picture at full size (14,758 px wide), flat, whose lines are found by their ink (lines.py).
names.py is the reading, prepare.py joins the lines; read by tools/trailmap/pdf_resort.py. Points are in units of 9 px of the picture."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mad_river_glen_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CROP = (0, 1422, 14751, 12411)  # px of the picture: the mountain, without the title over it and the notices below
CLIP = tuple(v / 9 for v in CROP)
SCALE = 2  # map px per unit: the picture has 9
IMAGE = (3278, 2442)  # px
SOURCE = ('Mad River Glen trail map (madriverglen.com, 2026-27): its drawn lines, tools/trailmap/resorts/mad-river-glen/prepare.py; '
          'percent of the map image')

# The parts of the mountain the resort's conditions page lists its trails under. Tops in feet: the map's own for the four chairs; for the
# Lower Single Chair the ground at its mid station, for the Lower Mountain at the top of Moody's and for Callie's Corner at its own, where
# OpenStreetMap has them, on the elevation model of tools/trailmap/lift_tops.py
AREAS = [('upper-single', 'Upper Single Chair', 3637), ('lower-single', 'Lower Single Chair', 2929), ('lower-mountain', 'Lower Mountain', 2805),
         ('upper-double', 'Upper Double Chair', 3065), ('birdland', 'Birdland Chair', 2600), ('practice-slope', 'Practice Slope Chair', 1940),
         ('callies-corner', 'Callie\'s Corner', 1673)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
GLADES = {nm for nm in NAMES if nm.endswith((' Glade', ' Glades'))}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {}

ELSEWHERE = {'S-Turn': 'S - Turn'}  # the conditions page's spelling

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True  # joined through the names already: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its line's colour, in names.py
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
DISPLAY = {nm: nm[:-8] for nm in NAMES if nm.endswith(' (green)')}  # green above, blue below: two runs of one name
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}
