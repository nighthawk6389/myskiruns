"""Pico Mountain's trail map, one flat picture: names.py is its reading, prepare.py makes the lines; read by
tools/trailmap/pdf_resort.py. Points here are the picture's px."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('pico_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 3650, 3778)  # the whole picture
SCALE = 1
IMAGE = (3650, 3778)  # px
SOURCE = ("Pico Mountain trail map (picomountain.com, 2026-27): its drawn lines, and the middles of its gladed woods, "
          "tools/trailmap/resorts/pico/prepare.py; percent of the map image")

# The parts of the mountain on the resort's lift and trail status page. Tops in feet: the summit as printed on the map, the others the
# ground at the top of each one's lift (tools/trailmap/lift_tops.py)
AREAS = [('bonanza', 'Bonanza', 2061), ('knomes-knoll', 'Knomes Knoll', 2375), ('little-pico', 'Little Pico', 2617),
         ('outpost', 'Outpost', 2769), ('golden', 'Golden', 2834), ('summit', 'Summit', 3967)]
AREA_OF = {r[0]: a for a, rows in _names.READING.items() for r in rows}
NAMES = sorted(AREA_OF)
PARKS = {'Prospector', 'Panhandler'}  # an orange oval on the line, freestyle terrain by the 2018-19 guide's key
GLADES = {'Upper K.A. Glades', 'Upper Pike Glades', 'Mid Pike Glades', 'Birch Woods', 'Poma Woods', 'Sunset Woods', 'Outlaw',
          'Doozie'}  # a red tree, gladed by the same key; the status page marks the same eight
NOT_GLADES = {'Summit Glades', 'Summit Glade East', 'Summit Glade West', 'Birch Glades'}  # drawn as lines, with no tree, and not marked there
AS_PRINTED = True  # names.py spells each run
NO_LINE = {}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its line's, in names.py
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
DISPLAY = {'A Slope (blue)': 'A Slope'}  # printed twice, the double diamond from the top and the blue run below it
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}

# the status page's names of the map's, for check_lines.py
SPELT = {'Upper Giant Killer': 'Giant Killer - Upper', 'Lower Giant Killer': 'Giant Killer - Lower', 'Upper K.A.': 'K.A. - Upper',
         'Mid K.A.': 'K.A. - Mid', 'Lower K.A.': 'K.A. - Lower', 'Upper K.A. Glades': 'K.A. Glade - Upper', 'Sunset 71': 'Upper Sunset 71',
         'A Slope': 'A Slope - Upper', 'A Slope (blue)': 'A Slope - Lower', 'Gold Rush': 'Gold Rush - Upper',
         'Lower Gold Rush': 'Gold Rush - Lower', 'Home Run': 'Home Run - Upper'}
SPELT_OSM = {'Summit Glade East': 'Summit Glades East', 'Summit Glade West': 'Summit Glades West', 'Fools Gold': "Fool's Gold"}

# OpenStreetMap's lifts on the map, base and top, image px (osm_overlay.py)
LIFT_ENDS = {'Summit Express Quad': ((2062, 2320), (1595, 735)), 'Little Pico Triple': ((1957, 3250), (1144, 2034)),
             'Golden Express Quad': ((2466, 3170), (2567, 1586)), 'Knomes Knoll Triple': ((2602, 3130), (3248, 2541)),
             'Outpost Rope Tow': ((2773, 1849), (3198, 1738))}
