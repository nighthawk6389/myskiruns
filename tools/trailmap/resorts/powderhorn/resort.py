"""Powderhorn's trail map: the 2022-23 PDF (James Niehues' painting), the newest one in skimap.org's archive (map 27918), its whole
page the app's map. Its runs are strokes in their rating's colour, its names outlined letters in the same colour. names.py is the
reading, prepare.py joins its lines; read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('powderhorn_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 1000, 1000)  # the page's points
SCALE = 2.6  # map px per PDF point: the painting's own, last season's copy (painting.py), is 2.4
SOURCE = ("Powderhorn 2022-23 trail map PDF (skimap.org 27918): its strokes, joined through their printed names, "
          "tools/trailmap/resorts/powderhorn/prepare.py; percent of the map image")

# The map names no areas and the resort's trail report can't be read (its site turns automated visitors away): the three chairs,
# each with the runs that come down from its top. The map prints one summit, 9,850 ft; these are the chairs' tops, OpenStreetMap's
# lift lines on the USGS's 10 m elevation model (tools/trailmap/lift_tops.py)
AREAS = [('flat-top', 'Flat Top Flyer', 9825), ('west-end', 'West End', 9831), ('easy-rider', 'Easy Rider', 8428)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run, as the map does
GLADES = {n for n in NAMES if n.endswith(' Glade')}
PARKS = set()  # two orange bars by Upper and Lower Peacemaker, without names: no trails
NO_LINE = {}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True  # joined through the names already: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its line's colour, in names.py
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
