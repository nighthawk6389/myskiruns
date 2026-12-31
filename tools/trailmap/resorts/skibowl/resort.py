"""Mt. Hood Skibowl's trail map: the resort's own full-size picture, one flat image. lines.py finds the drawn lines, names.py is the
reading, prepare.py joins them; read by tools/trailmap/pdf_resort.py. Points are in units of 6 px of the picture (lines.UNIT)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('skibowl_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 6691 / 6, 4138 / 6)  # what is shown: the whole picture
SCALE = 4  # map px per unit
IMAGE = (4461, 2759)  # px
SOURCE = ('Mt. Hood Skibowl trail map 2026-27 (skibowl.com): its drawn lines, tools/trailmap/resorts/skibowl/prepare.py; '
          'percent of the map image')

# The four chairs, and the Outback as the map has it. Tops in feet: the map's for Skibowl Peak (the Upper Bowl chair's) and Tom Dick Peak
# (the Outback's), else the ground at the top of the chair (tools/trailmap/lift_tops.py)
AREAS = [('upper-bowl', 'Upper Bowl', 5027), ('outback', 'Outback', 5100), ('lower-bowl', 'Lower Bowl', 4358),
         ('multorpor', 'Multorpor', 4405), ('cascade', 'Cascade', 4260)]
AREA_OF = {nm: a for a, rows in _names.READING.items() for nm, _r, _ls in rows}
NAMES = sorted(AREA_OF)
GLADES = {'Outback Glades'}
PARKS = {nm for rows in _names.READING.values() for nm, r, _ls in rows if r == 'park'}
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name and two black diamonds, with no line drawn: marker at the diamonds'
           for rows in _names.READING.values() for nm, _r, ls in rows if all(map(_names.is_marker, ls))}
NO_LINE["Kev's Korner Terrain Park"] = 'Its sign beside the slope, with no line drawn: marker at the sign'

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
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond', 'park': 'square'}  # a park: its pill has no rating
