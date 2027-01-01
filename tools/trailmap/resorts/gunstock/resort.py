"""Gunstock's trail map, one flat print: names.py is its reading, prepare.py makes the lines; read by tools/trailmap/pdf_resort.py. Points
here are px of the 1500 x 1159 print."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('gunstock_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (330, 0, 1500, 1047)  # the mountain, right of the legend and above the footer
SCALE = 1
IMAGE = (1170, 1047)  # px of the app's image
PRINT = (1500, 1159)
WEB = (906, 848)  # the web map's painting
# the web map's px on the print: the two are one painting. 407 of 422 matched points (SIFT) lie within 1.5 px of this, 0.38 px rms
WEB_TO_PRINT = (1.3540, 284.35, 11.50)  # scale, x, y
SOURCE = ("Gunstock trail map (2024, skimap.org 32450): its drawn lines, and the web map's (gunstock.com, 2026-27) for the runs it doesn't "
          "draw, tools/trailmap/resorts/gunstock/prepare.py; percent of the map image")

# The resort lists its trails by difficulty alone: here by the lift each is skied from. Tops in feet: the ground at the top of each lift
# (tools/trailmap/lift_tops.py)
AREAS = [('panorama', 'Panorama', 2244), ('tiger', 'Tiger', 1674), ('pistol', 'Pistol', 1522), ('ramrod', 'Ramrod', 1367),
         ('penny-pitou', 'Penny Pitou & the carpets', 1103)]
AREA_OF = {r[0]: a for a, rows in _names.READING.items() for r in rows}
NAMES = sorted(AREA_OF)
PARKS = {'Adventure Slope', 'Blundersmoke', 'Blundersmoke Chute', 'Park Chute', 'Sidearm'}  # orange lines: terrain parks, by the key
GLADES = {n for n in NAMES if n.endswith('Glades')}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {}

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

# the web map's (and trail report's) name of a run the map names otherwise, for check_lines.py
SPELT = {'Flintlock': 'The Flats'}

# OpenStreetMap's lifts on the map, base and top (osm_overlay.py)
LIFT_ENDS = {'Panorama High Speed Quad': ((968, 820), (831, 65)), 'Pistol Triple': ((808, 815), (548, 457)), 'Ramrod Quad': ((1049, 763), (1086, 486)),
             'Tiger Triple': ((1200, 764), (1141, 332)), 'Penny Pitou Silver Medal Quad': ((1131, 830), (1419, 691))}
