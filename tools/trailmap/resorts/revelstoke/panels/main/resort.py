"""Revelstoke, the main panel: the whole mountain. Read by
tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('revelstoke', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (560, 440, 5440, 5720)  # PDF points: the mountain, from its peak to the village
SCALE = 0.8  # map px per PDF point
SOURCE = ('Revelstoke 2026-27 trail map PDF (revelstokemountainresort.com): 9 pt green, blue and black '
          'strokes, tools/trailmap/resorts/revelstoke/prepare.py; percent of the map image')
SYMBOL_REACH = 70  # pt from a name's first or last letter to its symbol
END_REACH = 60
MATCH_ENDS = False  # a run's line is drawn whole, on under its name and symbol: the line under the letters is the run's
ALONG = 12  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
ALONG_SHORT = True
SYMBOL_ON_LINE = True  # (the names beside their line: the line under the symbol)
SYMBOL_OFF_LINE = 12

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


JOIN = TOP.JOIN
TWO_LINE = {' '.join(p) for p in JOIN}
JOIN_GAP = 70  # pt
NO_STRETCH = set()
LABEL_LINE = set()
DROP = TOP.DROP
RENAME = TOP.RENAME
RENAME_AT = []
# the blue run beside the Stellar chair, in the resort's report but not named on the map (decisions.py)
EXTRA = [('Pole Drop', 1221, 1809, 'square')]
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = TOP.RATING
DEFAULT_SYMBOL = TOP.DEFAULT_SYMBOL
DISPLAY = TOP.DISPLAY
GLADES, PARKS = TOP.GLADES, TOP.PARKS
NO_LINE = {}
