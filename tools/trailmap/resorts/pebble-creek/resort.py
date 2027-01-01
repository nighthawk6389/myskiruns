"""Pebble Creek's trail map, one flat JPEG: names.py is its reading, prepare.py makes the lines; read by tools/trailmap/pdf_resort.py.
Points here are px of the image cut to the painting (CLIP), names.py's of the whole JPEG."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('pebble_creek_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (38, 38, 1961, 1461)  # the painting inside the blue frame, px of the JPEG
SCALE = 1
IMAGE = (1923, 1423)  # px of the app's image
SOURCE = ("Pebble Creek trail map (pebblecreekskiarea.com, updated September 3, 2025): its drawn lines, "
          "tools/trailmap/resorts/pebble-creek/prepare.py; percent of the map image")

# The map lists no areas: here by the lowest lift each run can be skied from. Tops in feet: the ground at the top of each lift
# (tools/trailmap/lift_tops.py)
AREAS = [('skyline', 'Skyline Lift', 8506), ('sunshine', 'Sunshine Lift', 7811), ('aspen', 'Aspen Lift', 6758)]
AREA_OF = {r[0]: a for a, rows in _names.READING.items() for r in rows}
NAMES = sorted(AREA_OF)
PARKS = set()
GLADES = {'Way Out Woods', 'South Bowl Glades'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {'Way Out Woods': 'A name round its black diamond in the trees between Upper Green and Far Out, with no line drawn: marker at the diamond'}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py lists every run under one')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on under their names already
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

# OpenStreetMap's spelling of a run, for check_lines.py
SPELT_OSM = {'Lift Line': 'Liftline', 'South Bowl Glades': 'South Bowl Glade', 'South Bowl Traverse': 'South Bowl Cat Track',
             'Upper Green': 'Upper Green Canyon'}

# the lifts on the map under OpenStreetMap's names, base and top, px of the cut image (osm_overlay.py)
LIFT_ENDS = {'Skyline Lift': ((648, 1130), (1052, 263)), 'Sunshine Lift': ((823, 1114), (1207, 687)), 'Aspen Lift': ((274, 1283), (588, 1009))}
