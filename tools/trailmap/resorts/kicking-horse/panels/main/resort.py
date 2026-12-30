"""Kicking Horse, the main panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('kicking_horse', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (997, 40, 1728, 792)  # PDF points: the painting without its sky's top
SCALE = 4  # map px per PDF point
SOURCE = ("Kicking Horse's 2026-27 trail map PDF (kickinghorseresort.com), its painting: 1.5 pt green, light blue and black strokes, 3 pt for the easiest way down, "
          'tools/trailmap/resorts/kicking-horse/prepare.py; percent of the map image')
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
# printed only as "65-74" by one diamond in the gladed area under Redemption Ridge: markers in that area, in the key's
# order (nothing says which glade is which)
EXTRA = [(n, 2005 + 36 * (i % 5), 800 + 45 * (i // 5), 'diamond') for i, n in enumerate(TOP.GROUP)]
SYMBOL_FIX, SYMBOL_OF = [], []
RATING, DEFAULT_SYMBOL, DISPLAY = TOP.RATING, TOP.DEFAULT_SYMBOL, TOP.DISPLAY
GLADES, NOT_GLADES, PARKS = TOP.GLADES, TOP.NOT_GLADES, TOP.PARKS
NO_LINE = {n: 'One of the ten glades printed as "65-74", with no line: marker in their gladed area' for n in TOP.GROUP}
