"""Holiday Valley's trail map, one flat picture: names.py is its reading, prepare.py makes the lines; read by
tools/trailmap/pdf_resort.py. Points here are names.py's: px of the resort's own 2000 x 1000 picture."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('holiday_valley_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 2000, 1000)  # the whole picture
SCALE = 2  # px of the app's image (skimap.org's copy, twice the size of the resort's) per px of names.py
IMAGE = (4000, 2000)  # px
SOURCE = ("Holiday Valley trail map (holidayvalley.com, 2026-27): its drawn lines, and the middles of the slopes it only names, "
          "tools/trailmap/resorts/holiday-valley/prepare.py; percent of the map image")

# The resort lists its trails by difficulty alone: here by the lift each is skied from. Tops in feet: the ground at the top of each lift
# (tools/trailmap/lift_tops.py); the walking trails along the ridge with the highest one they pass.
AREAS = [('creekside', 'Creekside', 1682), ('sunrise', 'Sunrise', 1983), ('snowpine', 'SnowPine', 2033), ('cindys', "Cindy's", 2037),
         ('eagle', 'Eagle', 2148), ('chute', 'Chute', 2163), ('morning-star', 'Morningstar', 2258), ('mardi-gras', 'Mardi Gras', 2263),
         ('yodeler', 'Yodeler', 2268), ('spruce-lake', 'Spruce Lake', 2285), ('tannenbaum', 'Tannenbaum', 2319)]
AREA_OF = {r[0]: a for a, rows in _names.READING.items() for r in rows}
NAMES = sorted(AREA_OF)
PARKS = {"Fiddler's Elbow", 'Moonshadow', 'Rail Fun Park'}  # their symbol is in an orange pill: parks and pipes, by the 2023 map's key
GLADES = {'Gobbler Glade', 'Devils Glen', 'Ego Glade', 'Happy Glade'}  # a diamond on painted woods; "Gladed" in the snow report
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
DISPLAY = {'Northwind (blue)': 'Northwind'}  # printed twice, a green run and the blue one below it
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}

# the snow report's and OpenStreetMap's spellings of the map's names, for check_lines.py
SPELT = {'EZ Way': 'Easy Way', 'Bobsled': 'Bob Sled', 'West': 'Firecracker West', 'Lower Woodstock': 'Woodstock Lower', 'Northwind': 'Northwind Top',
         'Crystal': 'Crystal Bottom', 'Cross Country Walking Trail': 'Cross Country Walking Trail', 'Rail Fun Park': 'Mardi Gras Rail Park'}
SPELT_OSM = {'Bobsled': 'Boblsed', 'Northwind': 'Northwind Top', 'Northwind (blue)': 'Northwind Lower', 'Mistletoe': 'Mistletow',
             'Foxfire': 'Fox Fire', 'Firelane': 'Fire Lane', 'East': 'Firecracker East', 'West': 'Firecracker West',
             'School Haus East': 'School Haus'}

# OpenStreetMap's lifts on the map, base and top, image px (osm_overlay.py)
LIFT_ENDS = {name: tuple((2 * x, 2 * y) for x, y in ends) for name, ends in {
    'SnowPine Quad': ((242, 697), (485, 346)), 'Sunrise Quad': ((698, 765), (453, 395)), "Cindy's Quad": ((888, 659), (539, 324)),
    'Creekside Quad': ((793, 693), (677, 552)), 'Eagle Quad': ((969, 458), (833, 265)), 'Morning Star Express Quad': ((986, 435), (1194, 248)),
    'Mardi Gras Six Xpress': ((948, 689), (1257, 277)), 'Chute Quad': ((1374, 611), (1238, 349)), 'Yodeler Quad': ((1411, 469), (1294, 290)),
    'Tannenbaum Express Quad': ((1557, 419), (1437, 199)), 'Spruce Lake Quad': ((1592, 404), (1802, 200))}.items()}
