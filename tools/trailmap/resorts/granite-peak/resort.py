"""Granite Peak's trail map: its September 2025 PDF, one vector page (2755 x 1516 pt) over a painting of
12,065 px. names.py is the reading, lines.py the drawn lines, prepare.py joins them; read by
tools/trailmap/pdf_resort.py. Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('granite_peak_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (110, 140, 2710, 1476)  # what is shown: the page without its margin and the sky's upper part; the key stays
SCALE = 1.9  # map px per pt
IMAGE = (4940, 2538)  # px
SOURCE = ("Granite Peak trail map PDF (skigranitepeak.com, September 2025): its strokes, "
          "tools/trailmap/resorts/granite-peak/prepare.py; percent of the map image")

# The lifts of the mountain report. Tops in feet: the ground at each lift's top (tools/trailmap/lift_tops.py)
AREAS = [('cupid', 'Cupid Express', 1748), ('blitzen', 'Blitzen & Santa', 1751),
         ('comet', 'Comet Express', 1814), ('dasher', 'Dasher Express', 1868)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
# the names with the glade sign, and the runs the key's 'FREESTYLE TERRAIN' has that the report calls terrain parks too
GLADES = {"Berg's Boundary", "Prange's Glade", 'Robin Hood', 'Sherwood', 'Rock Pile Woods', 'Enchanted Forest', 'Kingdom', 'Beyond', 'Westwood'}
PARKS = {'The Grom Park', 'Sky High', 'Aspen', 'Gem Stone', 'Red Quartz'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name, with no line drawn: marker at its symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the mountain report's names
ELSEWHERE = {'Elk Run': 'Elk', 'Meadow Ridge': 'MeadowRidge', 'Shadowridge': 'ShadowRidge', 'Timber Wolf': 'Timberwolf',
             "Prange's Glade": "Prange's Galde", 'Wedge Woods': 'Wedge Wood'}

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
