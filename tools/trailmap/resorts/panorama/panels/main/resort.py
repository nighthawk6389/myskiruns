"""Panorama, the main panel: the whole mountain. Read by
tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('panorama', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (236, 505, 1430, 1300)  # PDF points: the mountain, from its peak to the village
SCALE = 3.2  # map px per PDF point
SOURCE = ('Panorama trail map PDF (skimap.org 29614, September 2024): green, blue and black strokes, '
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
DROP = [('ELKHORN', (2626, 1034)),  # the Elkhorn Cabin
        ('SCHOBER’S GLADE', (3097, 977))]  # crossed by Upper Canadian Way: its marker goes on the name's lower end
RENAME = TOP.RENAME
# one name printed in two colours: the report's two runs
RENAME_AT = [
    ((2696, 971), 'MILLENNIUM', 'Millennium Black'),
    ((2029, 1774), 'SHOWOFF', 'Showoff Blue'),
    ((3120, 1451), 'SCHOBER’S DREAM', "Lower Schober's Dream"),
    ((2715, 1610), 'MILLENNIUM', 'Millennium Blue'),
    ((1794, 2080), 'SHOWOFF', 'Showoff Green'),
    ((1618, 1911), 'POWDER TRAIL', 'Powder Trail Blue'),
    ((1814, 1739), 'POWDER TRAIL', 'Powder Trail Green'),
    ((3150, 935), 'SCHOBER’S DREAM', "Upper Schober's Dream"),
]
EXTRA = [('Horseshoe Terrain Park', 1892, 1789, 'circle'),  # its orange sign
         ("Schober's Glade", 3128, 1014, 'diamond')]
SYMBOL_FIX = []
SYMBOL_OF = [((3050, 914), "Schober's Glade")]  # beside Upper Canadian Way's line, not its symbol
RATING = TOP.RATING
DEFAULT_SYMBOL = TOP.DEFAULT_SYMBOL
DISPLAY = TOP.DISPLAY
GLADES, PARKS = TOP.GLADES, TOP.PARKS
NO_LINE = {}
