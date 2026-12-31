"""The Summit at Snoqualmie, the Summit Central panel: Summit Central, with the Silver Fir side; its right edge repeats the crossovers and Wildside;
read on crops (../../names.py: the names and their runs' lines, made by ../../prepare.py). Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('snoqualmie', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, 2626, 1049)  # the whole image, in px: the map's units here are its pixels
SCALE = 1
SOURCE = ('The Summit at Snoqualmie trail map 2026-27, Summit Central (summitatsnoqualmie.com): its drawn lines, and the middles of the slopes it '
          'only names, tools/trailmap/resorts/snoqualmie/prepare.py; percent of the map image')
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
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}

# OpenStreetMap's lifts on the panel, base and top, and other points both show, map px (osm_overlay.py)
LIFT_ENDS = {'Silver Fir': ((334, 920), (722, 229)),
             'Easy Street': ((716, 769), (842, 486)),
             "Reggie's": ((934, 529), (1054, 748)),
             'Central Express': ((1559, 775), (1036, 220)),
             'Triple 60': ((1847, 697), (1940, 264)),
             'Gallery': ((1901, 709), (1970, 456)),
             'Holiday': ((2038, 769), (2087, 517))}
OSM_TIES = []
