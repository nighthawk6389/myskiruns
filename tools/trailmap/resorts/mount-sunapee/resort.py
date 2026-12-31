"""Mount Sunapee's trail map: its 2025-26 picture, flat, a painting of James Niehues's with the names, symbols and lifts printed over it
and no line for a run. names.py is the reading, prepare.py makes the lines; read by tools/trailmap/pdf_resort.py. Points here are the
picture's px."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mount_sunapee_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (598, 0, 3075, 1906)  # the painting
SCALE = 1
IMAGE = (2477, 1906)  # px
SOURCE = ("Mount Sunapee trail map (mountsunapee.com, 2025-26): the middles of its painted slopes, "
          "tools/trailmap/resorts/mount-sunapee/prepare.py; percent of the map image")

# The parts of the mountain on the resort's trail status page (its parks with the slopes they are on); tops in feet: the ground at the top
# of each one's lift (tools/trailmap/lift_tops.py), the summit's the map's own
AREAS = [('south', 'South Peak', 1665), ('spruce', 'Spruce', 1679), ('north', 'North Peak', 2246), ('sunbowl', 'Sun Bowl', 2712),
         ('summit', 'Summit', 2743)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {'Jet Stream', 'Pipeline'}  # an orange pill, freestyle terrain, beside each one's name
# painted tree by tree, as the ones named Glades are (OpenStreetMap has all nine as gladed); the map's key has no sign for them
GLADES = {nm for nm in NAMES if nm.endswith('Glades')} | {"Hawe's Hideout", 'Dare Ya', 'Double Dare Ya'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {}

# the trail status page's spelling
ELSEWHERE = {"Hawe's Hideout": 'Hawes Hideout', "Smooth Sailin'": "Smooth Sail'n", 'Lift Line': 'Liftline', 'Eastside': 'East Side',
             'Flying Goose': 'Lower Flying Goose', 'Williamson Trail': 'Williamson', 'Upper Blast-Off': 'Upper Blastoff',
             'Lower Blast-Off': 'Lower Blastoff'}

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

# OpenStreetMap's lifts on the map, base and top, map px (osm_overlay.py)
LIFT_ENDS = {'Sunbowl Express Quad': ((310, 1104), (1085, 156)), 'Spruce Triple': ((1131, 1761), (706, 1298)),
             'North Peak Triple': ((1499, 1610), (910, 769)), 'Sunapee Express Quad': ((1642, 1502), (1185, 160)),
             'Clipper Ship Quad': ((1826, 1641), (2397, 1382))}
