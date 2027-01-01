"""Ski Apache's trail map, one flat picture in a PDF: names.py is its reading, prepare.py makes the lines; read by tools/trailmap/pdf_resort.py.
Points here are px of that picture."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('ski_apache_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1178, 903)
SCALE = 1
IMAGE = (1178, 903)  # px of the app's image
SOURCE = ("Ski Apache trail map (the 2020 PDF, skimap.org 24613, its map the 2024 edition's): its drawn lines, "
          "tools/trailmap/resorts/ski-apache/prepare.py; percent of the map image")

# The map lists no areas: here by the lift each run is skied from. Tops in feet: the ground at the top of each lift
# (tools/trailmap/lift_tops.py)
AREAS = [('apache-bowl', 'Apache Bowl (Chair 6)', 11453), ('chair-1', 'Gondola & Chair 1', 11409), ('lincoln', 'Lincoln (Chair 2)', 11096),
         ('elk', 'Elk (Chair 8)', 10591), ('capitan', 'Capitan (Chair 4)', 10236), ('base', 'Base & Chair 7', 10164)]
AREA_OF = {r[0]: a for a, rows in _names.READING.items() for r in rows}
NAMES = sorted(AREA_OF)
PARKS = {n for n in NAMES if n.endswith(' Park') and 'Snow' not in n}  # the three orange ones
GLADES = set()
AS_PRINTED = True  # names.py spells each run
NO_LINE = {'South Face': 'A name and a blue square on the open slope between Apache Bowl and the gondola, with no line drawn: marker at the square',
           'Baby Bear': 'A name and a black diamond between Bear and the Elk lift, with no line drawn: marker at the diamond',
           'Competition Park': 'An orange box over the foot of Capitan Heavy, with no line drawn: marker at its pill'}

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
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}

# OpenStreetMap's spelling of a run, for check_lines.py
SPELT_OSM = {'Sierra Blanca': 'Upper Sierra Blanca', 'Sierra Blanca Trail': 'Sierra Blanca', 'Upper Peebles': 'Upper Pebbles',
             'Lower Peebles': 'Lower Pebbles', 'Moonshine Gulch': 'Moonshine', 'Screaming Eagle': 'Screaming', 'Top Notch': 'Top'}

# the lifts on the map under OpenStreetMap's names, base and top (osm_overlay.py)
LIFT_ENDS = {'Apache Arrow Gondola': ((534, 848), (764, 157)), 'Triple Chair #1': ((910, 534), (768, 170)),
             'Lincoln Double Chair #2': ((594, 803), (751, 266)), 'Quad Chair #3': ((564, 818), (593, 737)),
             'Capitan Quad Chair #4': ((527, 795), (437, 610)), 'Triple Chair #5': ((433, 816), (524, 813)),
             'Apache Bowl Triple Chair #6': ((601, 288), (645, 177)), 'Triple Chair #7': ((634, 759), (875, 517)),
             'Elk Quad Chair #8': ((126, 785), (343, 484))}
