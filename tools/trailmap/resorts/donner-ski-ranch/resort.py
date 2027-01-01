"""Donner Ski Ranch's trail map: one PDF page (720 x 720 pt), a painting of 3,006 px with outlined strokes, every run a number in the key below
it, live text. names.py is the reading, lines.py the drawn lines, prepare.py joins and checks them; read by tools/trailmap/pdf_resort.py.
Points are the PDF's."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('donner_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 720, 486)  # what is shown: the painting, without the key below it
SCALE = 5  # map px per pt: a little more than the painting's own 4.2
SOURCE = ("Donner Ski Ranch trail map PDF (donnerskiranch.com): its outlined strokes, "
          "tools/trailmap/resorts/donner-ski-ranch/prepare.py; percent of the map image")

# The key's two lists. Tops in feet: the ground at the top of Chair 1 and of Chair 2 (tools/trailmap/lift_tops.py)
AREAS = [('front-side', 'Front Side', 7745), ('back-side', 'Back Side', 7725)]
AREA_OF = {nm: 'front-side' if n in _names.FRONT else 'back-side' for n, (nm, _r, _l) in _names.READING.items()}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES, NOT_GLADES, PARKS, NO_LINE = set(), set(), set(), {}
ELSEWHERE = {}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True  # one line a run already: only ends that touch are joined again
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py has every run\'s')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on under their numbers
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
