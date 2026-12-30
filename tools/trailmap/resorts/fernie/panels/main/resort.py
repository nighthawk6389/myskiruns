"""Fernie, the full map. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('fernie', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = TOP.clip(118, 40, 3668, 2196)  # its title down to the key, with both insets
SCALE = TOP.K  # the image as it comes
SOURCE = ("Fernie's 2026-27 trail map (skifernie.com, an image); lines from the 2025-26 PDF of the same artwork, "
          'tools/trailmap/resorts/fernie/prepare.py; percent of the map image')
GROUPED = True  # each symbol carries its run's number, so its name
SYMBOL_REACH = 4  # pt from a label (a number in its symbol) to its symbol
END_REACH = 4
MATCH_ENDS = False
WHOLE_LINES = True
ALONG = 3  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
SYMBOL_ON_LINE = True
SYMBOL_OFF_LINE = 2
ON_CIRCLE = 4  # pt: a number alone on its line names it

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a number at {c} with no area: give it one in AREA_OF')


JOIN, TWO_LINE, JOIN_GAP = [], set(), 1
NO_STRETCH, LABEL_LINE = set(), set()
DROP, RENAME, RENAME_AT = [], {}, []
EXTRA = [('Lower Boomerang Ridge', 2787, 1456, 'square')]  # 67 is black and blue in the key; its blue line has no number
SYMBOL_FIX, SYMBOL_OF = [], []
RATING, DEFAULT_SYMBOL, DISPLAY = TOP.RATING, TOP.DEFAULT_SYMBOL, TOP.DISPLAY
GLADES, NOT_GLADES, PARKS = TOP.GLADES, TOP.NOT_GLADES, TOP.PARKS
NO_LINE = TOP.NO_LINE
