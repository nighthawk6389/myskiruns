"""Whitefish Mountain Resort, the Hellroaring Basin panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('whitefish', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 730, 2743, 2130)  # PDF points: the basin, without the sky and the forest below
SCALE = 1.25  # map px per PDF point
SOURCE = ("Whitefish Mountain Resort's 2026-27 Hellroaring Basin trail map PDF (skimap.org 49293): its 7.9 pt green, blue, black and "
          'orange strokes, tools/trailmap/resorts/whitefish/prepare.py; percent of the map image')
SYMBOL_PT = (28, 45)  # the symbols' sizes, pt
SYMBOL_REACH = 75  # pt from a name's first or last letter (or its middle) to its symbol
SYMBOL_CENTRE = True  # a name printed level, centred under its symbol (the bowls', faces' and chutes')
END_REACH = 8
MATCH_ENDS = False  # a run's line is drawn whole, on under its name and symbol
WHOLE_LINES = True
ALONG = 9  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
SYMBOL_ON_LINE = True

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name
area = TOP.area_of_panel('hellroaring')
JOIN, TWO_LINE = TOP.JOIN, TOP.TWO_LINE
JOIN_GAP = 55  # pt
NO_STRETCH = set()
LABEL_LINE = set()
DROP = []
RENAME = TOP.RENAME
RENAME_AT = []
# names drawn as outlines, read on crops: a point on each, map px
EXTRA = [('Hell Fire', 939, 471), ('Hell Fire', 1353, 1450), ('Glory Hole', 1554, 414), ('Glory Hole', 1657, 1186),
         ("Connie's Coulee", 1751, 389), ('Sling Shot', 1401, 477), ('Picture Chutes', 1383, 674), ('Teepee', 1890, 787),
         ('The Back 9', 907, 714), ('Toni Matt', 2064, 414), ('Big Ravine', 2274, 750), ('1000 Turns', 2150, 860),
         ('Good Medicine', 2526, 817)]
SYMBOL_FIX = []
# the outlined names' symbols, and those nearer another name than their own
SYMBOL_OF = [((810, 488), 'Hell Fire'), ((1251, 1386), 'Hell Fire'), ((1557, 343), 'Glory Hole'),
             ((1680, 1009), 'Glory Hole'), ((1750, 302), "Connie's Coulee"), ((1403, 408), 'Sling Shot'),
             ((1384, 616), 'Picture Chutes'), ((1891, 729), 'Teepee'), ((910, 644), 'The Back 9'),
             ((1998, 307), 'Toni Matt'), ((2245, 625), 'Big Ravine'), ((2048, 596), '1000 Turns'),
             ((2523, 754), 'Good Medicine'), ((1896, 894), 'Wing and a Prayer'), ((1017, 827), 'RadJack')]
RATING = TOP.RATING
DEFAULT_SYMBOL = TOP.DEFAULT_SYMBOL
DISPLAY = TOP.DISPLAY
GLADES, PARKS = TOP.GLADES, TOP.PARKS
NO_LINE = {}
