"""Aspen Highlands, the whole mountain (the page; its two insets, the legend and the logo hold no lines of it). Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location('aspen_highlands',
                                               os.path.join(os.path.dirname(__file__), '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, 729, 1034)  # PDF points
SCALE = 3  # map px per PDF point
SOURCE = ('Aspen Highlands 2026-27 trail map PDF (aspensnowmass.com): its strokes, its expert runs\' outlines and the '
          'dotted way down, tools/trailmap/resorts/aspen-highlands/prepare.py; percent of the map image')
SYMBOL_REACH = 10  # pt (no symbols are read: the rating is the pill's colour)
END_REACH = 4  # pt from a name's end to the end of a line that runs into it
ALONG = 5  # pt: a name is printed on its own line or beside it, its pill along the line
ALONG_NEAREST = True
ALONG_SHORT = True
ALONG_FIRST = True  # names are set on their own line: that line is the name's
NO_STRETCH_BESIDE = True

is_name = TOP.is_name
NAMES, AREA_OF, AS_PRINTED, area = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED, TOP.area
COLOR_SYMBOL = TOP.COLOR_SYMBOL
# names printed in parts, in reading order (a part is its text, or (text, (x, y)): the label near that point, map px)
JOIN = [('PYRAMID', 'PARK'), ('HEATHER-', 'BEDLAM'), (('PROSPECTOR', (1103, 1870)), 'GULCH'), ('SHERWOOD', 'FOREST'),
        ('MOMENT', 'CHUTES'), (('UPPER', (1039, 2575)), ('JEROME', (1036, 2593))), (('GOLDEN', (1269, 2265)), 'BARREL'),
        (('LOWER', (936, 2528)), ('GOLDEN', (937, 2546)), ('HORN', (935, 2564))), ('CANOPY', 'CRUISER'),
        (('GOLDEN', (879, 2245)), ('HORN', (879, 2262)), 'WOODS')]
TWO_LINE = {' '.join(t if isinstance(t, str) else t[0] for t in p) for p in JOIN}
SPLIT = TOP.SPLIT
JOIN_GAP = 9  # pt
NO_STRETCH = {'Bear Hollow Road'}  # its pill stands beside its line
LABEL_LINE = set()
# the area names in a framed black box
DROP = [('HIGHLAND BOWL', None), ('TEMERITY', None), ('STEEPLECHASE', None), ('OLYMPIC BOWL', None)]
RENAME = dict(TOP.RENAME)
RENAME_AT = []
# two lines with no name printed (panels/main/decisions.py says how they are known): the report's rating
EXTRA = [('Cakewalk', 959, 1987, 'square'), ('Oly Bowl Catwalk', 1240, 1204, 'diamond')]
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = TOP.RATING
DISPLAY = dict(TOP.DISPLAY)
GLADES = TOP.GLADES
PARKS = TOP.PARKS
NO_LINE = {}
