"""Panorama, the taynton-bowl panel: the Taynton Bowl from its other side (framed at the top of the page). Read by
tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('panorama', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (187, 48.4, 885, 448)  # PDF points: the inset, inside its frame, without the notice at its left
SCALE = 4.5  # map px per PDF point
SOURCE = ('Panorama trail map PDF (skimap.org 29614, September 2024), Taynton Bowl inset: green, blue and black strokes, '
          'tools/trailmap/resorts/panorama/prepare.py; percent of the map image')
SYMBOL_REACH = 9  # pt from a name's first or last letter to its symbol
END_REACH = 9
MATCH_ENDS = False  # a run's line is drawn whole, on under its name and symbol: the line under the letters is the run's
ALONG = 2.4  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
ALONG_SHORT = True
SYMBOL_ON_LINE = True
SYMBOL_OFF_LINE = 2.4

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


JOIN = TOP.JOIN
TWO_LINE = {' '.join(p) for p in JOIN}
JOIN_GAP = 8  # pt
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
