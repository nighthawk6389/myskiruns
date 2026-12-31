"""Red River Ski & Summer Area's three winter trail maps (redriverskiarea.com's trail maps page: a PDF each, of 2025, one drawing by
Senan Gorman): the front side, the backside and the base. All vectors: every run is one stroke in its rating's colour, green,
blue or black, that runs on under its name, whose letters are outlines; there are no symbols by the names. names.py is the reading,
prepare.py takes the lines; read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py, which take the rest
from here)."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('red_river_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front-side', 'Front Side'), ('backside', 'Backside'), ('base-camp', 'Base Camp')]
PAGE = {  # panel -> its PDF, the page (PDF points), map px per point, the runs' stroke widths (pt)
    'front-side': ('front.pdf', (0, 0, 1116, 1474), 2.6, (4.2, 4.7)),
    'backside': ('summit.pdf', (0, 0, 1798, 997), 2, (10, 11)),
    'base-camp': ('base.pdf', (0, 0, 1260, 828), 2.5, (4.45, 4.6)),
}
# The two sides of the mountain, as the maps are titled: a run on the front's map is there, the rest on the backside. Both start at the
# top, the Silver Chair's: 10,350 ft (the resort's hours and stats page; its Base Camp map is the foot of the front)
AREAS = [('front-side', 'Front Side', 10350), ('backside', 'Backside', 10350)]
ON = {p: set(_names.NAMED[p]) | set(_names.BY_NAME[p]) for p, _n in PANELS}
AREA_OF = {n: 'backside' for n in ON['backside']} | {n: 'front-side' for n in ON['front-side'] | ON['base-camp']}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run as the maps print it (they print them in capitals)
PARKS = {n for p in _names.BY_NAME.values() for n, (c, _pts) in p.items() if c == 'orange'}
GLADES = {'Sluice Box Glades'}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}

GROUPED = True  # every line piece carries its run's name (names.py)
WHOLE_LINES = True  # each stroke is whole: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # no symbols: a run's rating is its colour
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} on no side: names.py lists every run')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on under their names, and the four with none have their stretch from prepare.py
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
RATING = {}
NO_LINE = {}

if __name__ == '__main__':
    print(len(NAMES), 'runs', {p: len(v) for p, v in ON.items()}, 'parks', sorted(PARKS))
