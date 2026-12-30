"""Aspen Highlands, the inset of Highland Bowl from in front (top right). Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location('aspen_highlands',
                                               os.path.join(os.path.dirname(__file__), '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (429, 84, 706, 313)  # PDF points
SCALE = 6.375  # map px per PDF point
SOURCE = ('Aspen Highlands 2026-27 trail map PDF (aspensnowmass.com): its strokes, its expert runs\' outlines and the '
          'dotted way down, tools/trailmap/resorts/aspen-highlands/prepare.py; percent of the map image')
SYMBOL_REACH = 5  # pt (no symbols are read: the rating is the pill's colour)
END_REACH = 2.4  # pt from a name's end to the end of a line that runs into it
ALONG = 2.8  # pt: a name is printed on its own line or beside it, its pill along the line
ALONG_NEAREST = True
ALONG_SHORT = True
ALONG_FIRST = True  # names are set on their own line: that line is the name's
NO_STRETCH_BESIDE = True

is_name = TOP.is_name
NAMES, AREA_OF, AS_PRINTED, area = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED, TOP.area
COLOR_SYMBOL = TOP.COLOR_SYMBOL
JOIN = []
TWO_LINE = {' '.join(t if isinstance(t, str) else t[0] for t in p) for p in JOIN}
SPLIT = TOP.SPLIT
JOIN_GAP = 5.2  # pt
NO_STRETCH = set()
LABEL_LINE = set()
# the area names, the bowl's in a framed black box and Temerity's (its runs are on the whole mountain's map)
DROP = [('HIGHLAND BOWL', None), ('TEMERITY', None)]
RENAME = dict(TOP.RENAME)
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = TOP.RATING
DISPLAY = dict(TOP.DISPLAY)
GLADES = TOP.GLADES
PARKS = TOP.PARKS
NO_LINE = {}
