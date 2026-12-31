"""Sunlight Mountain Resort's trail map: the resort's own JPEG, one flat picture. lines.py finds the drawn lines, names.py is the
reading, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are in units of 3 px (lines.UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('sunlight_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1000, 505)  # what is shown: the whole image
SCALE = 3  # map px per unit
IMAGE = (3000, 1515)  # px
SOURCE = ("Sunlight Mountain Resort trail map (sunlightmtn.com, 2024-25, the one it shows in 2026-27): its drawn lines, "
          "tools/trailmap/resorts/sunlight/prepare.py; percent of the map image")

# The three chairs, and the East Ridge as the map's sign there has it. Tops in feet: the map's for Compass Peak, else the ground at the
# top of the chair (tools/trailmap/lift_tops.py), and of Defiance, the East Ridge's highest run (the same model)
AREAS = [('primo', 'Primo', 9895), ('segundo', 'Segundo', 9300), ('tercero', 'Tercero', 8653), ('east-ridge', 'East Ridge', 9421)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
GLADES = {nm for nm in NAMES if nm.endswith(' Glades')}
PARKS = {nm for runs in _names.READING.values() for nm, (r, _ls) in runs.items() if r == 'park'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name and symbol in the trees, with no line drawn: marker at the symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the status page's names
ELSEWHERE = {'Midland Traverse': 'Midland Express', 'E. Wishbone Alley': 'E. Wishbone', "Tom J's Glades": 'Tom J Glades'}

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
DISPLAY = {'Columbine (blue)': 'Columbine'}  # printed twice, a green run and the blue one it turns into
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
