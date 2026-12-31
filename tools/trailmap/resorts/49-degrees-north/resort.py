"""49 Degrees North's 2026-27 trail map as its trail map page draws it (https://www.ski49n.com/mountain-info/trail-map-stats):
James Niehues's painting, an SVG with a group per run, and the names and symbols in one transparent image over them.
prepare.py composes and reads them, with names.py; read by tools/trailmap/pdf_resort.py. The downloadable map, the same
season's, is 1309 px wide; it alone draws Boothill, whose ink is laid on the painting from there."""
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('fortynine_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

UNITS = (1098, 665)  # the page's map in its own units
VIEW = (0, 45, 1098, 665)  # the part kept: some of the sky off
SCALE_SVG = 3.5  # map px per unit
CLIP = (0, 0, (VIEW[2] - VIEW[0]) * SCALE_SVG, (VIEW[3] - VIEW[1]) * SCALE_SVG)  # the map's units here are its px
SCALE = 1
# the downloadable map (px) in the page's units: tools/trailmap/register_pages.py on the composed map, 163 SIFT inliers,
# median residual 0.17 units: x = a u + b v + c, y = d u + e v + f
DOWNLOAD = (0.8311482, -0.0001329, 4.9175, -0.0000073, 0.8315522, -26.3384)
SOURCE = ("49 Degrees North 2026-27 interactive map's run lines (ski49n.com), "
          'tools/trailmap/resorts/49-degrees-north/prepare.py; percent of the map image')

# the run list's basins (report.json: trail_status.py). Heights: both of Chewelah Peak's basins start at its top, 5,774 ft;
# the Sunrise Quad's top is OpenStreetMap's lift line on the USGS's 10 m elevation model (tools/trailmap/lift_tops.py)
AREAS = [('west', 'West Basin', 5774), ('central', 'Central Basin', 5774), ('sunrise', 'Sunrise Basin', 5752)]
AREA_OF = {nm: basin for nm, (_g, basin, _s, _l) in _names.RUNS.items()}
NAMES = sorted(AREA_OF)
AS_PRINTED = True
GLADES = set(_names.GLADES) | {'Hobbit Forest'}
PARKS = set()
NO_LINE = {'Hobbit Forest': 'Its name among the trees, with no line drawn: marker at the name'}

GROUPED = True  # every line piece and symbol carries its run's name
WHOLE_LINES = True  # the lines run on under their names: only ends that touch are joined
MATCH_ENDS = False
SYMBOL_REACH = 0
END_REACH = 0
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py lists every run with one')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}
REPORT = json.load(open(os.path.join(HERE, 'report.json')))['trails']
