"""Ragged Mountain's trail map, one flat picture: names.py is its reading, prepare.py makes the lines; read by
tools/trailmap/pdf_resort.py. Points here are the picture's px."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('ragged_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 2630, 1709)  # the whole picture
SCALE = 1
IMAGE = (2630, 1709)  # px
SOURCE = ("Ragged Mountain trail map (skimap.org 20090, the resort's map of 2020-21, unchanged in its newest there): its drawn lines, "
          "tools/trailmap/resorts/ragged/prepare.py; percent of the map image")

# The two peaks named on the map, and the learning slopes at the foot of the second. Tops in feet: the ground at the top of each one's lift,
# the Summit Six Express, the Spear Mountain Express and the Barnyard Triple (tools/trailmap/lift_tops.py)
AREAS = [('ragged', 'Ragged Mountain', 2207), ('spear', 'Spear Mountain', 2123), ('base', 'Learning Area', 1304)]
AREA_OF = {r[0]: a for a, rows in _names.READING.items() for r in rows}
NAMES = sorted(AREA_OF)
PARKS = {r[0] for rows in _names.READING.values() for r in rows if r[1] == 'park'}  # an orange oval
# The runs with a tree of the key's on them or by their name, and those through the woods where the map has set its trees, between the two
# peaks and below Cardigan: gladed in OpenStreetMap too (Double Take's woods under Miss Behavin''s name). 16; the resort counts 17
GLADES = {'Double Take', 'Triple Take', 'Raggae Glades', 'Moose Alley', 'Exhibition Glades', "Karen's Dream", "Pel's Pass", 'Rags to Riches', "Miss Behavin'",
          'Not Too Shabby', 'Ragged Edge', 'The Abyss', "Gobbler's Knob", "Devil's Den", 'Tree Hugger', 'Ridge Runner'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {r[0]: 'Its name and symbol, with no line drawn: marker at the name' for rows in _names.READING.values() for r in rows if not r[2]}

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

SPELT_OSM = {'Lower Crew Cut': 'Lower Crewcut', 'Jug Handle': 'Jughandle', 'Meadows': 'Meadows Learning Area', "Mikey's Run": 'Mikey`s Run',
             'New Found Ridge': 'New Found Ridge', 'Rags to Riches': 'Riches'}
