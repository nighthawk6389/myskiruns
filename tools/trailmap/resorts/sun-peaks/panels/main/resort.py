"""Sun Peaks, the main panel: the whole resort. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('sun_peaks', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (1692, 560, 5904, 4176)  # PDF points: the painting, from the West Bowl inset's foot to the ridge's sky
SCALE = 1.05  # map px per PDF point
SOURCE = ('Sun Peaks 2026-27 alpine trail map PDF (sunpeaksresort.com): 6 to 9 pt green, blue, black, yellow and red '
          'strokes, tools/trailmap/resorts/sun-peaks/prepare.py; percent of the map image')
SYMBOL_REACH = 32  # pt from a name's first or last letter to its symbol
END_REACH = 45
MATCH_ENDS = False  # a run's line is drawn whole, on under its name and symbol: the line under the letters is the run's
ALONG = 9  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
ALONG_SHORT = True
SYMBOL_ON_LINE = True  # (the names on two lines and those beside their line: the line under the symbol)
SYMBOL_OFF_LINE = 6

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


JOIN = TOP.JOIN
TWO_LINE = {' '.join(p) for p in JOIN}
JOIN_GAP = 40  # pt
NO_STRETCH = set()
LABEL_LINE = {'Downtown'}  # printed down the beginners' slope by the Morrisey Platter, which has no line
DROP = TOP.DROP
RENAME = TOP.RENAME
RENAME_AT = []
EXTRA = [('Trans Canada', 2214, 1031, 'square')]  # printed as outlines, not text (prepare.py writes the glades'
# numbers as their names)
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = TOP.RATING
DEFAULT_SYMBOL = TOP.DEFAULT_SYMBOL
DISPLAY = TOP.DISPLAY
GLADES, PARKS = TOP.GLADES, TOP.PARKS
NO_LINE = {}
