"""Taos Ski Valley, the ridges panel: Kachina Peak, Highline Ridge and West Basin Ridge, larger; read on crops
(../../names.py: names and their runs' lines, routed by ../../prepare.py). Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('taos', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, 1744, 441)  # the whole image, in px: the map's units here are its pixels
SCALE = 1
SOURCE = ('Taos Ski Valley trail map 2026-27 (skitaos.com, JPEG): the lines read on crops and routed along the drawn '
          'ones, tools/trailmap/resorts/taos/prepare.py; percent of the map image')
GROUPED = True  # every line piece carries its trail's name (names.py)
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED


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
RATING = {}
# 'park' is Bambi Glade: a green circle between two orange bars
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond', 'park': 'circle'}
