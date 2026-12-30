"""Bretton Woods, the rosebrook-glades panel: the inset printed under the map, read on crops (../../names.py: labels and
their runs' lines, routed by ../../prepare.py). Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('bretton_woods', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, 1338, 1689)  # the whole image, in px: the map's units here are its pixels
SCALE = 1
SOURCE = ('Bretton Woods 2026-27 trail map PDF (one flattened image): the lines read on crops and routed along the '
          'painted ones, tools/trailmap/resorts/bretton-woods/prepare.py; percent of the map image')
GROUPED = True  # every line piece carries its trail's name (names.py)
MATCH_ENDS = False
SYMBOL_REACH = 0  # the map prints no symbols: a run's rating is its line's colour, a glade's its letters' symbol
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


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
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
