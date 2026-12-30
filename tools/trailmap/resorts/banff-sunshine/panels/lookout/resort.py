"""Banff Sunshine, the lookout panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('banff_sunshine', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 10, 693.2, 544.2)  # PDF points: the painting without its sky's top
SCALE = 4  # map px per PDF point
SOURCE = ("Banff Sunshine's Lookout trail map PDF (skibanff.com, November 2024): 0.7 to 1.4 pt green, blue and black "
          'strokes, 3 pt for the easiest ways down, tools/trailmap/resorts/banff-sunshine/prepare.py; percent of the '
          'map image')
GROUPED = True  # each symbol carries its run's number, so its name
SYMBOL_REACH = 14  # pt from a name's first or last letter to its symbol
END_REACH = 8
MATCH_ENDS = False  # a run's line is drawn whole, on under its name and number
WHOLE_LINES = True
ALONG = 3  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
SYMBOL_ON_LINE = True
SYMBOL_OFF_LINE = 1.5
ON_CIRCLE = 3  # pt: a number alone on its line names it too

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


JOIN = TOP.JOIN
TWO_LINE = {' '.join(p) for p in JOIN}
JOIN_GAP = 12  # pt
NO_STRETCH = set()
LABEL_LINE = set()
DROP = TOP.DROP
RENAME = TOP.RENAME
RENAME_AT = [((1184, 1252), 'Ecstasy', 'Bronze Ecstasy')]  # the blue one (../../resort.py's KEY_IN)
EXTRA = []  # prepare.py writes the numbers printed without a name as their names
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = TOP.RATING
DEFAULT_SYMBOL = TOP.DEFAULT_SYMBOL
DISPLAY = TOP.DISPLAY
GLADES, NOT_GLADES, PARKS = TOP.GLADES, TOP.NOT_GLADES, TOP.PARKS
NO_LINE = {}
