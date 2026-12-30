"""Whitefish Mountain Resort, the Front Side panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('whitefish', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 660, 4755, 3100)  # PDF points: the mountain, without the sky and the forest below
SCALE = 0.9  # map px per PDF point
SOURCE = ("Whitefish Mountain Resort's 2026-27 Front Side trail map PDF (skimap.org 49291): its 8.4 pt green, blue, black and "
          'orange strokes, tools/trailmap/resorts/whitefish/prepare.py; percent of the map image')
SYMBOL_PT = (30, 48)  # the symbols' sizes, pt
SYMBOL_REACH = 80  # pt from a name's first or last letter (or its middle) to its symbol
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
area = TOP.area_of_panel('front-side')
JOIN, TWO_LINE = TOP.JOIN, TOP.TWO_LINE
JOIN_GAP = 60  # pt
NO_STRETCH = set()
LABEL_LINE = set()
DROP = []
RENAME = TOP.RENAME
RENAME_AT = []
# names drawn as outlines, read on crops: a point on each, map px; the two carpets', printed in red along the lifts,
# are runs of the trail report (green there; no symbol printed)
EXTRA = [('Interstate', 1518, 776), ('Middle Fork', 1398, 1442), ('Barndance', 1398, 1574), ('Under Easy', 1884, 1746),
         ('Under Easy', 2126, 1710), ('Lower Inspiration', 2126, 1646), ('Ski Way', 843, 1373),
         ('Depot Terrain Park', 800, 1403), ('Big Easy Carpet Area', 1450, 1770, 'circle'),
         ('2 Easy Carpet Area', 1590, 1718, 'circle')]
SYMBOL_FIX = []
# the outlined names' symbols, and those nearer another name than their own
SYMBOL_OF = [((1425, 774), 'Interstate'), ((1493, 1385), 'Middle Fork'), ((1303, 1519), 'Barndance'),
             ((1967, 1714), 'Under Easy'), ((2210, 1686), 'Under Easy'), ((2217, 1597), 'Lower Inspiration'),
             ((923, 1420), 'Ski Way'), ((407, 1247), 'Hope Slope'),
             ((1460, 1223), 'Big Ravine'), ((1432, 1292), 'Headwall'), ((1363, 1150), 'Wood Lot'),
             ((3348, 571), 'First Creek'), ((3378, 699), 'N.B.C.'), ((3124, 1081), 'Haskill Slide'),
             ((3027, 1170), 'Movie Land')]
RATING = TOP.RATING
DEFAULT_SYMBOL = TOP.DEFAULT_SYMBOL
DISPLAY = TOP.DISPLAY
GLADES, PARKS = TOP.GLADES, TOP.PARKS
NO_LINE = {}
