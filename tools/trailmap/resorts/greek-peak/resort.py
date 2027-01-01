"""Greek Peak's 2026-27 winter trail map: one flat PNG (2166 x 820 px) of the resort's, its trees, slopes, names, symbols and lifts drawn
together, and no line for a run. names.py is the reading, prepare.py traces it; read by tools/trailmap/pdf_resort.py. Points here are the
image's px."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('greek_peak_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 2166, 820)  # the whole image
SCALE = 1
IMAGE = (2166, 820)  # px
SOURCE = ("Greek Peak winter trail map 2026-27 (greekpeak.net): the middles of its painted slopes, "
          "tools/trailmap/resorts/greek-peak/prepare.py; percent of the map image")

# By the lift that serves them, tops in feet: the ground at each lift's top (lift_tops.py), the higher of two. Visions
# Express is Lift 1A, beside Lift 1
AREAS = [('visions', 'Visions Express & Lift 1', 2078), ('lift-2', 'Lift 2', 2076), ('lift-4', 'Lift 4', 2052),
         ('lift-5', 'Lift 5', 1890), ('base', 'Lift 3 & the carpets', 1485)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = set()  # the orange pills mark freestyle terrain on named runs
# lettered with a brown shadow on the map: eleven, as its own count
GLADES = {"Aesop's Glade", 'Alsos Glade', "Down n' Dirty", 'Keres', 'Labyrinth Glade', 'Lower Freebird', 'Lower Thanatos', 'Nemesis',
          'Spartan', 'Thanatos', 'Trident'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py lists every run under one')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on under their names already
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}

# OpenStreetMap's lifts on the map, base and top, in its px (osm_overlay.py)
LIFT_ENDS = {'Lift 1': ((1590, 736), (1771, 213)), 'Lift 1A - Visions Express': ((1547, 743), (1729, 195)), 'Lift 2': ((1452, 655), (1396, 117)),
             'Lift 3': ((1354, 750), (1287, 565)), 'Lift 4': ((1235, 494), (951, 180)), 'Lift 5': ((101, 586), (715, 369))}
