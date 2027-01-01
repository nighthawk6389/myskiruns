"""Waterville Valley's trail map: a painting of James Niehues's with the names, symbols and lifts printed over it and no line for a run.
painting.py makes the picture, names.py is the reading, prepare.py makes the lines; read by tools/trailmap/pdf_resort.py. Points here
are px of this season's picture (2,250 px wide)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('waterville_valley_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (525, 0, 2250, 1530)  # the painting, without the strip of rules under it and most of the boxes beside it
SCALE = 1.6  # map px per px of the picture
IMAGE = (2760, 2448)  # px
SOURCE = ("Waterville Valley trail map (waterville.com, 2025-26): the middles of its painted slopes, "
          "tools/trailmap/resorts/waterville-valley/prepare.py; percent of the map image")

# The map's two mountains, and apart from them its summit T-bar's slopes and its learning slopes; tops in feet: the map's own for the
# summit, the ground at the top of the lifts for the others (tools/trailmap/lift_tops.py)
AREAS = [('high', 'High Country', 4004), ('tecumseh', 'Mount Tecumseh', 3450), ('green', 'Green Peak', 2855), ('base', 'Base Area', 1995)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {'FunRun', 'Exhibition', 'Stillness', 'Progression Park'}  # an orange pill, freestyle terrain, beside each one's name
GLADES = {'Sugar Shack Glades'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {'Sugar Shack Glades': 'a name in the woods: the map paints no slope there',
           'Progression Park': "the learning terrain on Leroy's Loop: a name and its sign"}

# the snow report's spelling
ELSEWHERE = {'Piano Man': 'Pianoman'}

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

# OpenStreetMap's lifts on the map, base and top (osm_overlay.py)
_LIFTS = {'Tecumseh Express': ((1467, 1243), (1722, 430)), 'Valley Run High Speed Quad': ((1385, 1264), (1163, 755)),
          'Northside Double': ((2087, 692), (1745, 404)), 'Lower Meadows Double': ((1146, 1377), (1085, 1194)),
          'Sunnyside Triple': ((1238, 813), (1643, 421)), 'Green Peak Triple': ((1277, 1260), (712, 702))}
LIFT_ENDS = {nm: tuple(((x - CLIP[0]) * SCALE, (y - CLIP[1]) * SCALE) for x, y in ends) for nm, ends in _LIFTS.items()}
