"""Bromont, the main panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('bromont', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 40, 4520, 2915)  # PDF points: the front, its painting without the top of its sky
SCALE = 1.05  # map px per PDF point
WIDTHS = (4.1, 4.3)  # pt: the runs' strokes
SKIP = [(3530, 145, 4414, 1062)]  # parts of the painting another panel takes
POINTED = {'Cantons', '- ondulations', 'Forêt des Cantons'}  # the second line of a pointed name
SOURCE = ("Bromont's 2026-27 trail map PDF (bromontmontagne.com), the front of the mountain: green, blue, black and orange strokes, "
          'tools/trailmap/resorts/bromont/prepare.py; percent of the map image')
GROUPED = True  # each symbol carries its run's number, so its name
SYMBOL_REACH = 4  # pt from a label (a number in its symbol) to its symbol
END_REACH = 16  # pt from a name's first or last letter to the end of its line
MATCH_ENDS = True  # a run's line breaks at its name, and only there
WHOLE_LINES = False  # (broken at its name: the short gaps either side of the name are joined)
ALONG = 3  # pt
ON_CIRCLE = 13  # pt: a number alone on its line, or just beside it, names it
SYMBOL_ON_LINE = False

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} with no area: give it one in AREA_OF')


JOIN = TOP.JOIN
TWO_LINE = {' '.join(p) for p in JOIN}
JOIN_GAP = 40  # pt
NO_STRETCH, LABEL_LINE = set(), set()
DROP, RENAME = [], TOP.RENAME
RENAME_AT = [((2493, 792), 'Max Parrot', 'Max Parrot (21)'), ((2751, 1177), 'Max Parrot', 'Max Parrot (12)')]
EXTRA = []
SYMBOL_FIX, SYMBOL_OF = [], []
RATING, DEFAULT_SYMBOL, DISPLAY = TOP.RATING, TOP.DEFAULT_SYMBOL, TOP.DISPLAY
GLADES, NOT_GLADES, PARKS = TOP.GLADES, TOP.NOT_GLADES, TOP.PARKS
NO_LINE = {}
