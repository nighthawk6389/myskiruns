"""Mont-Sainte-Anne, the summit panel (the plan of the summit). Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mont_sainte_anne', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (563.2, 383.8, 768.9, 589.5)  # PDF points: inside the plan's frame
SCALE = 8  # map px per PDF point
WIDTHS = [(2.1, 2.2, ('green', 'blue', 'black'))]  # pt: the runs' strokes
SKIP = []  # parts of the page that are not this panel's
SIZES = (0, 0)  # (it has no symbols)
ON = 3.5  # pt: a letter this near a line is printed on it
BESIDE = {'La Bélanger': [(628, 440)]}  # its other way in, west of the trees (PDF points)
SOURCE = ("The plan of the summit on Mont-Sainte-Anne's north side trail map PDF of January 2024 (mont-sainte-anne.com): 2.2 pt green, blue and black strokes, "
          'tools/trailmap/resorts/mont-sainte-anne/prepare.py; percent of the map image')
GROUPED = True  # each line carries its run's name, and each symbol its line's
WHOLE_LINES = True
SYMBOL_REACH = 10  # pt from a name's first or last letter to its symbol
END_REACH = 14  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 4  # pt

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} on no side: give it one in AREA_OF')


JOIN, TWO_LINE, JOIN_GAP = TOP.JOIN, set(), 12
NO_STRETCH, LABEL_LINE = set(NAMES), set()  # every line runs on under its name
DROP, RENAME = TOP.DROP, TOP.RENAME
RENAME_AT = []
EXTRA = []
SYMBOL_FIX, SYMBOL_OF = [], []
RATING, DEFAULT_SYMBOL, DISPLAY = TOP.RATING, TOP.DEFAULT_SYMBOL, TOP.DISPLAY
GLADES, NOT_GLADES, PARKS = TOP.GLADES, TOP.NOT_GLADES, TOP.PARKS
NO_LINE = {}
