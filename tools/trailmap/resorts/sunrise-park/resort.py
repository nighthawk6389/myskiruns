"""Sunrise Park's trail map, one flat picture, for tools/trailmap/pdf_resort.py: lines.py finds the drawn lines, names.py is the reading,
prepare.py joins them. Points are in units of 2.5 px of the picture (lines.UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('sunrise_park_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1000, 562.4)  # what is shown: the whole picture
SCALE = 2.5  # map px per unit
SOURCE = ('Sunrise Park trail map (sunrise.ski, made for 2024-25, this season\'s too): its drawn lines, '
          'tools/trailmap/resorts/sunrise-park/prepare.py; percent of the map image')

# The three mountains, as the resort's list of trails groups them, by the map's names for their tops, heights as printed
AREAS = [('sunrise-peak', 'Sunrise Peak', 10700), ('apache-peak', 'Apache Peak', 11100), ('cyclone-circle', 'Cyclone Circle', 10700)]
AREA_OF = {nm: a for a, rows in _names.READING.items() for nm, _r, _ls in rows}
NAMES = sorted(AREA_OF)
GLADES = {'Quakie'}  # "Quakie (Glade)" in the resort's list, as Sidewinder Glade is "Sidewinder (Glade)"
PARKS = set()  # none printed
AS_PRINTED = True  # names.py spells each run
NO_LINE = {}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True  # joined through the names already: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py lists every run under one')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on through their names already (prepare.py)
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
