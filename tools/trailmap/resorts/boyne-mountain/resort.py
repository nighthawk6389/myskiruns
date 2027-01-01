"""Boyne Mountain's 2023-24 trail map, one flat picture in a PDF (James Niehues's painting), with its interactive map's SVG as the vector
layer (resorts-interactive.com map 192: every run's line, letters and symbol grouped under its name). prepare.py joins them, names.py is
the reading; read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('boyne_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 2963, 1297)  # the map without its key below: the map's units here are its px
SCALE = 1
# the SVG's units on the picture (px): registered on its painting (background.png, a small copy of the same picture: median 0.32 px),
# then fitted on the picture's green ink (tools/trailmap/vicomap.py fit-ink: median 0.47 px to the nearest ink)
VICOMAP_AFFINE = (0.8109421, -0.0000164, 19.4342, -0.0000351, 0.8111258, 17.9987)
SOURCE = ("Boyne Mountain 2023-24 trail map (boynemountain.com's PDF) with its interactive map's SVG lines (resorts-interactive.com "
          'map 192), tools/trailmap/resorts/boyne-mountain/prepare.py; percent of the map image')

# The map names no parts: the runs are grouped by the lift that serves them. Tops in feet: the ground at each lift's top
# (OpenStreetMap's lift lines on the USGS's 10 m model, tools/trailmap/lift_tops.py)
AREAS = [('superbowl', 'Superbowl', 1120), ('meadows', 'Meadows', 1136), ('victor-hemlock', 'Victor & Hemlock', 1148),
         ('mountain-express', 'Mountain Express', 1153), ('boyneland', 'Boyneland', 893), ('ramshead', 'Ramshead', 1148),
         ('disciples-ridge', 'Disciples Ridge', 1128), ('alpine', 'Alpine', 1139)]
AREA_OF = {**{nm: a for nm, _g, a in _names.RUNS}, **_names.PARKS}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES = set(_names.GLADES)
PARKS = set(_names.PARKS)
NO_LINE = {}

GROUPED = True  # every line piece and symbol carries its run's name
WHOLE_LINES = True  # the lines run on under their names
MATCH_ENDS = False
SYMBOL_REACH = END_REACH = ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py lists every run with one')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}  # Be Keen and Ron's Run print no symbol
