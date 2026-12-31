"""Ski Santa Fe's trail map: the resort's own PDF (its current map, issued in 2024) is one flattened image, whole the app's
map. The lines and names come from the 2019-20 PDF of the same artwork (skimap.org 16467), the last with vectors,
registered on it (AFFINE); what this map draws otherwise is in lines.py (a line's colour) and names.py (a name, the terrain
parks). names.py is the reading, prepare.py joins its lines; read by tools/trailmap/pdf_resort.py."""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('ski_santa_fe_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

IMAGE = (3780, 3347)  # px: the image in the 2024 PDF
# the 2019-20 page (pt) on it (px): tools/trailmap/register_pages.py, 2268 SIFT inliers, median residual 0.11 px:
# x = a pt_x + b pt_y + c, y = d pt_x + e pt_y + f (the shear, under 0.02 px across the page, left out)
AFFINE = (3.3336709, 0.0000139, -841.0580, -0.0000022, 3.3335391, 64.6708)
SCALE = (AFFINE[0] + AFFINE[4]) / 2  # map px per PDF point
_x0, _y0 = -AFFINE[2] / AFFINE[0], -AFFINE[5] / AFFINE[4]
CLIP = (_x0, _y0, _x0 + IMAGE[0] / SCALE, _y0 + IMAGE[1] / SCALE)  # the 2019-20 page's points
SOURCE = ("Ski Santa Fe 2024 trail map: the 2019-20 PDF's strokes (skimap.org 16467) registered on it and joined through "
          "their printed names, tools/trailmap/resorts/ski-santa-fe/prepare.py; percent of the map image")

# the trail report (report.json: skisantafe.com's list): every trail with its area and rating
REPORT = json.load(open(os.path.join(HERE, 'report.json')))['trails']
# its two areas, with the highest elevation in each: the resort's summit, 12,075 ft, and the top of the Santa Fe Express, whose
# trails are the Lower Mountain's (OpenStreetMap's lift line on the USGS's 10 m elevation model, tools/trailmap/lift_tops.py)
AREAS = [('upper', 'Upper Mountain', 12075), ('lower', 'Lower Mountain', 11199)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run, as the report does
GLADES = {n for n in NAMES if n.endswith(' Glade')} | {'Dr. Rich', 'North Burn', 'South Burn', 'Easter Bowl', 'Sunset Bowl'}
PARKS = {n for n, _a, r in REPORT if r == 'TerrainPark'}
NO_LINE = {nm: 'Its symbol and name on the slope, with no line drawn: marker at the symbol'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}
NO_LINE.update({nm: 'An orange bar on the slope, with no line drawn: marker at the bar' for nm in PARKS})
NO_LINE['Chipmunk Corner'] = "The children's area at Lift 5, with no line drawn: marker at its name"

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
