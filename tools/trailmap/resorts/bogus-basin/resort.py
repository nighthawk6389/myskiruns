"""Bogus Basin's trail map: its November 2026 PDF, one vector page (5040 x 3456 pt) over a painting. names.py is the
reading, lines.py the drawn lines, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are quarters of the
page's points (lines.py, UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('bogus_basin_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

UNIT = 4  # pt, lines.py's
CLIP = (9.25, 9.25, 1250.75, 783.75)  # what is shown: inside the frame, without the legend's lower part
SCALE = 3.6  # map px per unit: 0.9 per pt, half the painting's own
IMAGE = (4469, 2788)  # px
SOURCE = ("Bogus Basin 2026-27 trail map PDF (media.bogusbasin.org, November 24, 2026): its strokes and its cat tracks' bands, "
          "tools/trailmap/resorts/bogus-basin/prepare.py; percent of the map image")

# By lift, as the trail report lists the runs. Tops in feet: printed on the map for Deer Point, Shafer Butte (Pine Creek Express)
# and Pioneer Lodge (Morning Star Express, Bitterroot); the others' are the ground at the lift's top (tools/trailmap/lift_tops.py)
AREAS = [('deerpoint', 'Deer Point Express', 7070), ('superior', 'Superior Express', 7470), ('pinecreek', 'Pine Creek Express', 7590),
         ('morningstar', 'Morning Star Express', 6800), ('bitterroot', 'Bitterroot', 6800), ('coach', 'Coach', 6502)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES = {'Corn Patch', 'The Triangle', "Emery's Bowls", 'Buckhorn', 'Eureka', 'Deadwood', 'Mother Lode', 'Stump Bowl'}
NO_LINE = {nm: ('Tree skiing' if nm in GLADES else 'A bowl') + ': its symbol and name, with no line drawn: marker at the symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

ELSEWHERE = {'Triumph': 'Lower Triumph'}  # the trail report's name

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
