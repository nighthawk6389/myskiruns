"""Wolf Creek's trail map: its January 2026 PDF, one vector page (2592 x 901 pt) over a painting of
3,741 px. names.py is the reading, lines.py the drawn lines, prepare.py joins them; read by
tools/trailmap/pdf_resort.py. Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('wolf_creek_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (560, 105, 2320, 800)  # what is shown: the ski area, without the painting's far left, the legend and the title
SCALE = 2.75  # map px per pt: twice the painting's, for the names
IMAGE = (4840, 1911)  # px
SOURCE = ("Wolf Creek trail map PDF (wolfcreekski.com, January 27, 2026): its strokes, "
          "tools/trailmap/resorts/wolf-creek/prepare.py; percent of the map image")

# The base areas of the grooming report (its Charity Jane, Alberta & Elma shortened), and the hike-to terrain above them. Tops in
# feet: printed on the map for Alberta Peak and the Treasure Stoke Chairlift (The Summit); the others' are the ground at the
# highest lift's top (tools/trailmap/lift_tops.py)
AREAS = [('ridge', 'Alberta Peak & Knife Ridge', 11904), ('alberta', 'Alberta & Charity Jane', 11504),
         ('bonanza', 'Bonanza & Treasure', 11775), ('raven', 'Raven', 11344), ('nova', 'Nova & Lynx', 10801)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
NO_LINE = {nm: 'Its name, with no line drawn: marker at its symbol, or at the foot of the name where it has none'
           for runs in _names.READING.values() for nm, (_r, ls) in runs.items() if all(map(_names.is_marker, ls))}

# the grooming report's names
ELSEWHERE = {'Lower Treasure': 'Treasure', 'Looky Loo': 'Lookie Loo', 'C. Elliott Parkway': 'C. Elliot Parkway',
             'Kelly Boyce Trail': 'Kelly Boyce', 'Schuss Boom!': 'Schuss Boom', 'Powder Puff': 'Upper Powder Puff'}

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
