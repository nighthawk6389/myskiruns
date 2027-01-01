"""Mt. Rose, the main map: the whole mountain; read on crops
(../../names.py: the names and their runs' lines, made by ../../prepare.py). Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mt_rose', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP, SCALE = TOP.CLIPS['main'], TOP.SCALES['main']
SOURCE = ("Mt. Rose Ski Tahoe trail map, the main map (2024-25 PDF, skimap.org 29808): its drawn lines, and "
          'the middles of the slopes it only names, tools/trailmap/resorts/mt-rose/prepare.py; percent of the map image')
GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0

NAMES, AREA_OF, AS_PRINTED, MARK_ON_EACH = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED, TOP.MARK_ON_EACH


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: give its run one in ../../resort.py')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on through their names already (names.py)
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
GLADES, PARKS, NO_LINE = TOP.GLADES, TOP.PARKS, TOP.NO_LINE
RATING = {'Pony Express': 'circle'}  # a name in the trees with no symbol: OpenStreetMap's rating, as the runs on both sides of it are
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
