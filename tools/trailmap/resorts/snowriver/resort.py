"""Snowriver's trail map: its September 2025 PDF, one vector page (2870 x 886 pt) over a painting of 11,958 px with both mountains on
it, Jackson Creek Summit on the left and Black River Basin on the right, and a mile of road between them. Each is a panel here, as the
resort's own 2023 maps had them (panels/<panel>/resort.py). names.py is the reading, lines.py the drawn lines, prepare.py joins them;
read by tools/trailmap/pdf_resort.py. Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('snowriver_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)
READING, PANEL_OF = _names.READING, _names.PANEL_OF

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('jackson-creek', 'Jackson Creek Summit'), ('black-river', 'Black River Basin')]
CLIPS = {'jackson-creek': (190, 150, 1290, 780), 'black-river': (1560, 300, 2680, 800)}
SCALE = 4  # map px per pt: the painting has 4.2
SOURCE = ("Snowriver trail map PDF (snowriver.com, September 2025): its strokes, "
          "tools/trailmap/resorts/snowriver/prepare.py; percent of the map image")

# the parts of the two mountains in the mountain report. Tops in feet: the ground at the top of each one's highest lift
# (tools/trailmap/lift_tops.py): Ascender, Draw Stroke, Voyageur Express, Bear Creek, East T
AREAS = [('frontside', 'Black River Frontside', 1612), ('westside', 'Black River Westside', 1617), ('the-east', 'The East', 1723),
         ('bear-creek', 'Bear Creek', 1730), ('main-face', 'Main Face', 1744)]
AREA_OF = {nm: a for a, runs in READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
# the names with the glade sign, and the runs the report calls terrain parks
GLADES = {"Densow's Dream", 'Catamaran Cliffs', 'Bowline Bluff', 'River Ridge', 'U.P. A Creek', 'Coriolis Effect', 'Flash Flood', 'Gully Washer',
          'Hailstrike', "Goldi's Glade", "Papa's", 'Treasure Trove', 'Red Night', 'Blimey Bluff', 'Cool Runnings', "Boomer's Hideout",
          'Paddle Shaft', "Glader's Gulch", 'Microburst'}
PARKS = {'Privateer', 'Voyageur Funpark'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name, with no line drawn: marker at its symbol'
           for runs in READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the mountain report's names
ELSEWHERE = {'Ox Bow': 'Oxbow', 'Port Side': 'Portside', "Sailors' Delight": "Sailor's Delight", 'Yooperliite': 'Yooperlite',
             'Gitche Gumee Gulch': 'Gitchee Gumee Gulch'}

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
