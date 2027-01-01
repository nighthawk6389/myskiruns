"""Windham's trail map: its 2024-25 PDF (skimap.org 30715), one page (1864 x 1171 pt) of strokes and outlined names over VistaMap's painting
(8,032 px wide). names.py is the reading, lines.py the drawn lines, prepare.py joins them; read by tools/trailmap/pdf_resort.py.
Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('windham_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (50, 196, 1750, 956)  # what is shown: the mountain and the learning area, without the sky, the village and the key
SCALE = 2.25  # map px per pt: the painting has 4.3
IMAGE = (3825, 1710)  # px
SOURCE = ("Windham trail map PDF 2024-25 (skimap.org 30715): its strokes, "
          "tools/trailmap/resorts/windham/prepare.py; percent of the map image")

# The lift each run is reached from. Tops in feet: the ground at the lift's top (tools/trailmap/lift_tops.py)
AREAS = [('east-peak', 'East Peak Express', 3072), ('westside', 'Westside Six', 3019), ('wonderama', 'Wonderama Express', 2408),
         ('whiteway', 'Whiteway Express', 2076), ('learning', 'K Lift & Carpets', 1744)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
PARKS = {nm for runs in _names.READING.values() for nm, (r, _l) in runs.items() if r == 'park'} | {
    'Lower Warpath Path', 'Lower Whirlwind Park', 'Wilbur Park'}  # drawn through a park's orange area, with its pill
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its symbol and name, with no line of its own: marker'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

ELSEWHERE = {}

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
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond',
                'park': 'square'}
