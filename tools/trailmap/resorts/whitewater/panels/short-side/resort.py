"""Whitewater, the Short Side photograph: the five double-diamond runs down to Backside Ski Out, from the resort's own second image
(../../lines.py, ../../names.py, ../../prepare.py). Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('whitewater', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

_w, _h, SCALE = TOP.SHOWN['short-side']
CLIP = (0, 0, _w, _h)  # the whole picture
SOURCE = ('Whitewater trail map 2026-27 (whitewatermountainresort.com): its drawn lines, '
          'tools/trailmap/resorts/whitewater/prepare.py; percent of the map image')
GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True  # joined through the names already: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is the printed list's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0

NAMES, AREA_OF, AS_PRINTED, DISPLAY = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED, TOP.DISPLAY


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: give its run one in ../../resort.py')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on through their names already (prepare.py)
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
GLADES, PARKS, NO_LINE = TOP.GLADES, TOP.PARKS, TOP.NO_LINE
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
