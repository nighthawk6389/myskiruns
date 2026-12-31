"""Saddleback's trail map: its 2026-27 PDF (the leaflet's second page, 1476 x 756 pt), a painting of James Niehues's with the names, symbols and
lifts printed over it as text and vectors, and no line for a run. names.py is the reading, prepare.py traces it; read by
tools/trailmap/pdf_resort.py. Points here are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('saddleback_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

PAGE = 1  # the first page is the leaflet's cover side
CLIP = (309, 21, 1461, 741)  # the painting
SCALE = 3.5  # map px per pt
IMAGE = (4032, 2520)  # px
SOURCE = ("Saddleback trail map PDF (2026-27, on skimap.org): the middles of its painted slopes, "
          "tools/trailmap/resorts/saddleback/prepare.py; percent of the map image")

# By the lift that serves them, tops in feet: the ground at each lift's top (lift_tops.py)
AREAS = [('base', 'South Branch & Sandy', 2675), ('cupsuptic', 'Cupsuptic', 3287), ('rangeley', 'Rangeley', 3603), ('kennebago', 'Kennebago Steeps', 3997)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = set()
GLADES = {nm for nm in NAMES if nm.endswith('Glades')} | {'Dark Wizard Headwall', 'Upper Governor'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Glades painted as open forest, with no slope to follow: marker at their symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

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


def _px(x, y):
    return round((x - CLIP[0]) * SCALE), round((y - CLIP[1]) * SCALE)


# OpenStreetMap's lifts on the map, base and top (osm_overlay.py)
LIFT_ENDS = {'Kennebago Quad': (_px(715, 308.5), _px(801.3, 112.2)), 'South Branch Quad': (_px(755.5, 646.6), _px(814.2, 501.4)),
             'Rangeley Express': (_px(795, 522), _px(969, 202)), 'Cupsuptic': (_px(966.3, 467.1), _px(1001.2, 272.5)),
             'Sandy': (_px(833, 517), _px(900, 463))}
