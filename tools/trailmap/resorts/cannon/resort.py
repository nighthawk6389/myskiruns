"""Cannon Mountain's trail map: its 2025-26 image (3600 x 2025 px), one flattened picture in every edition. lines.py finds the drawn
lines, names.py is the reading, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are in units of 4 px
(lines.UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('cannon_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (176, 3, 895, 415)  # what is shown: the map, without the key to its left and the facts below
SCALE = 4  # map px per unit
IMAGE = (2876, 1648)  # px
SOURCE = ("Cannon Mountain trail map (cannonmt.com, 2025-26): its painted lines, "
          "tools/trailmap/resorts/cannon/prepare.py; percent of the map image")

# The parts of the mountain in the resort's trail list (its glades by where they are). Tops in feet: the map's for the summit,
# else the ground at the top of the part's lift (tools/trailmap/lift_tops.py)
AREAS = [('tuckerbrook', 'Tuckerbrook Family Area', 2192), ('front-five', 'Front Five', 2584),
         ('mittersill', 'Mittersill', 3148), ('mid-mountain', 'Mid-Mountain', 3352), ('upper-mountain', 'Upper Mountain', 4080)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
# the list's Glades, and its freestyle terrain
GLADES = {'Amazon Glade', 'Animal Glade', 'Banshee Glade', 'Bobcat Glade', 'Candy Land', "DJ's Tramline", 'Echo Woods Glade',
          'Global Warming Glade', 'Go Green Glade', 'Golden Birches Glade', "Idiot's Delight", 'Kinsman Glade', 'Lakeview Glade',
          "Lil' Bertha", 'Lost Boys Glade', 'Mushroom Glade', 'Peregrine Parkway Glade', "Robin's Nest Glade", "Snowmakers' Glade",
          'The Creek', 'Turnpike Glade', 'Whiskey Towne', 'Wicked Haahhd'}
PARKS = {'Toss-Up Park'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name, with no line drawn: marker at its symbol, or on the name (Ride Around)'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the trail list's names
ELSEWHERE = {'Mittersill Lift Line': 'LIFT LINE', 'Dragons Drop': "DRAGONS' DROP", 'Blue Ball': 'BLUEBALL', 'Candy Land': 'CANDYLAND',
             'Amazon Glade': 'AMAZON', 'Golden Birches Glade': 'GOLDEN BIRCHES', 'Toss-Up Park': 'TOSS-UP FREESTYLE TERRAIN',
             **{f'{half} {nm}': f'{nm.upper()}, {half.upper()}' for nm in ('Red Ball', 'Turnpike', 'Fleitman Trail', "Baron's Run")
                for half in ('Upper', 'Lower')}}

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
