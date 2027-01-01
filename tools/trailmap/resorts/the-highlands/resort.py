"""The Highlands' winter trail map: one page of the resort's PDF (1404 x 648 pt), a painting of Rad Smith's with the names, symbols and
lifts printed over it as text and vectors, and no line for a run. names.py is the reading, prepare.py traces it; read by
tools/trailmap/pdf_resort.py. Points here are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('the_highlands_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1404, 648)  # the whole page
SCALE = 2.5  # map px per pt
IMAGE = (3510, 1620)  # px
SOURCE = ("The Highlands winter trail map PDF (December 2024, the one its site links in 2026-27): the middles of its painted slopes, "
          "tools/trailmap/resorts/the-highlands/prepare.py; percent of the map image")

# By the lift that serves them, tops in feet: the ground at each lift's top (lift_tops.py). Challenger's is the higher of its two, Amy's
AREAS = [('camelot', 'Camelot', 1272), ('heather', 'Heather', 1300), ('challenger', "Challenger & Amy's", 1249), ('north-peak', 'North Peak', 1313)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {nm for runs in _names.READING.values() for nm, (r, _l) in runs.items() if r == 'park'}  # an orange pill
GLADES = {nm for nm in NAMES if nm.endswith('Glade')} | {'Maple Hollow'}  # Maple Hollow's symbol and name lie on a strip of trees, as theirs do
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

# OpenStreetMap's lifts on the map, base and top, in its px (osm_overlay.py)
LIFT_ENDS = {'Camelot 6': ((427, 1133), (1296, 286)), 'Heather Express': ((930, 1145), (1495, 287)), 'Challenger': ((1415, 1107), (1598, 488)),
             "Amy's": ((1658, 1130), (1909, 428)), 'Interconnect': ((1773, 1115), (2786, 313)), 'North Face': ((3324, 926), (2829, 308))}
