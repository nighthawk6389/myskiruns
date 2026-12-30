"""Whitefish Mountain Resort, the North Side panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('whitefish', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 380, 5110, 4150)  # PDF points: the mountain, without the sky and the forest below
SCALE = 0.62  # map px per PDF point
SOURCE = ("Whitefish Mountain Resort's 2026-27 North Side trail map PDF (skimap.org 49292): its 18.7 pt green, blue, black and "
          'orange strokes, tools/trailmap/resorts/whitefish/prepare.py; percent of the map image')
SYMBOL_PT = (60, 100)  # the symbols' sizes, pt
SYMBOL_REACH = 170  # pt from a name's first or last letter (or its middle) to its symbol
SYMBOL_CENTRE = True  # a name printed level, centred under its symbol (the bowls', faces' and chutes')
END_REACH = 8
MATCH_ENDS = False  # a run's line is drawn whole, on under its name and symbol
WHOLE_LINES = True
ALONG = 20  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
SYMBOL_ON_LINE = True

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name
area = TOP.area_of_panel('north-side')
JOIN, TWO_LINE = TOP.JOIN, TOP.TWO_LINE
JOIN_GAP = 125  # pt
NO_STRETCH = set()
LABEL_LINE = set()
DROP = []
RENAME = TOP.RENAME
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = TOP.RATING
DEFAULT_SYMBOL = TOP.DEFAULT_SYMBOL
DISPLAY = TOP.DISPLAY
GLADES, PARKS = TOP.GLADES, TOP.PARKS
NO_LINE = {}
