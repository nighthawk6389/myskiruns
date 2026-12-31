"""Bolton Valley's trail map: its 2024-25 PDF, one page (1170 x 864 pt) of vector artwork, the runs painted as white slopes
(yellow where they are lit at night) with a thin stroke down the easier ones. names.py is the reading, lines.py what the PDF
draws, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('bolton_valley_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (14, 14, 1144, 734)  # what is shown: the mountain, without the legend and most of the notices
SCALE = 3.4  # map px per pt
IMAGE = (3842, 2448)  # px
SOURCE = ("Bolton Valley trail map PDF (boltonvalley.com, 2024-25): its strokes and the middles of its slopes, "
          "tools/trailmap/resorts/bolton-valley/prepare.py; percent of the map image")

# By the lift that serves them (the map and the trail report name no parts), tops in feet: the ground at each lift's top (lift_tops.py)
AREAS = [('snowflake', 'Snowflake', 2389), ('mid-mountain', 'Mid Mountain & Mighty Mite', 2467), ('timberline', 'Timberline', 2498),
         ('wilderness', 'Wilderness', 3087), ('vista', 'Vista', 3119)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {nm for runs in _names.READING.values() for nm, (r, _ls) in runs.items() if r == 'park'}
GLADES = {'Glades', 'Vista Glades', 'TNT', 'Deer Path', 'Lost Boyz', "Adam's Solitude", 'Outlaw Woods', 'Wilderness Woods',
          'Wilderness Woods (lower)', 'Sleepy Hollow', 'Moose Woods', 'Devils Playground', 'Cobrass Woods', 'Twice as Nice Woods', "Doug's Woods"}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'A painted patch of glades, with no line drawn: marker at its sign'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

ELSEWHERE = {'Lower Bentley': 'Lower Bently', 'Upper Showoff': 'Show Off - Upper', 'Lower Showoff': 'Show Off - Lower'}  # the trail report's spelling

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
DISPLAY = {'Wilderness Woods (lower)': 'Wilderness Woods'}  # two glades of one name, a black and a blue
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
