"""Apex Mountain Resort's trail map: its December 2023 PDF, the newest there is (skimap.org 27990), printed flat: its lines and
names are shapes in tiles. The December 2022 PDF (24376) is the same drawing, with the lines as live strokes: compared pixel by
pixel, the two differ only in three numbers on the photograph of the village. So the lines are the 2022 one's, the image the
2023 one's, laid on the 2022 page (PAGE_2023). names.py is the reading, lines.py the drawn lines, prepare.py joins them; read by
tools/trailmap/pdf_resort.py."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('apex_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

PAINTING, _PX = (61.446, 61.001, 1046.577, 754.054), 3302  # the painting on the 2022 page (pt), and its width in px
CLIP = (62.446, 62.001, 1045.577, 753.054)  # what is shown: without the painting's soft edge, the legend and the tables below it
SCALE = _PX / (PAINTING[2] - PAINTING[0])  # map px per PDF point, the painting's own
IMAGE = tuple(int((CLIP[i + 2] - CLIP[i]) * SCALE) for i in (0, 1))  # px
# that box's corner on the 2023 page (pt, as shown) and the map px per pt of that page, across and down: both pages rendered from
# whole pixels and registered (SIFT as tools/trailmap/register_pages.py: 7162 inliers, median residual 0.21 px, no shift left)
PAGE_2023 = (10.0190, 58.6070), (5.26142, 5.26150)
SOURCE = ("Apex 2023 trail map: the 2022 PDF's strokes (skimap.org 24376), the same drawing, joined through their printed names, "
          "tools/trailmap/resorts/apex/prepare.py; percent of the map image")

# By the lift a run is skied from, and the Wildside (the inset). Tops in feet: Quickdraw's is Beaconsfield Mountain's, printed on the
# map, where the Wildside's runs start too; the others' are the ground at the lift's top (tools/trailmap/lift_tops.py)
AREAS = [('quickdraw', 'Quickdraw', 7197), ('stocks', "Stock's Chair", 6424), ('tbar', 'T-Bar', 6181),
         ('wildside', 'Wildside', 7197), ('carpet', 'Magic Carpet', 5492)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES = {'Hidden Gold', 'Fools Gold', 'Any Which Way Glades', "Granny's Glades"}
PARKS = {'Okanagan Park', 'Claim Jumper Terrain Park', 'Prospector Park', 'Little Nuggets'}
NO_LINE = {nm: 'A glade: its symbol and name, with no line drawn: marker at the symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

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
