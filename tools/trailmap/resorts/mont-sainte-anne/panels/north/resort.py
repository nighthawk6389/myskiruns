"""Mont-Sainte-Anne, the north panel (the north and west sides). Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mont_sainte_anne', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, 792, 612)  # PDF points: the page
SCALE = 4.6  # map px per PDF point
WIDTHS = [(2.1, 2.2, ('green', 'blue', 'black'))]  # pt: the runs' strokes
SKIP = [(560, 366, 780, 600), (36, 246, 76, 264)]  # the plan of the summit (its own panel); "Rejoint La Familiale", an arrow
SIZES = (6, 13)  # pt: a symbol's
ON = 3.5  # pt: a letter this near a line is printed on it
BESIDE = {  # names printed off their line, and lines with none of their own: a point on each (PDF points)
    'La Passe à Gio': [(518, 144)],  # its name under its line
    'La Grande Ouest': [(524, 122)],  # its top, black, with a square of its own: OSM, and the 2020 list's 305 m
    'La Quanik': [(381, 119)],  # above L'Escapade, whose line crosses it: the 2020 list's 323 m, summit to base
    'La Soumande': [(406, 121)],  # the same
}
SOURCE = ("Mont-Sainte-Anne's north and west sides trail map PDF of January 2024 (mont-sainte-anne.com): 2.2 pt green, blue and black strokes, "
          'tools/trailmap/resorts/mont-sainte-anne/prepare.py; percent of the map image')
GROUPED = True  # each line carries its run's name, and each symbol its line's
WHOLE_LINES = True
SYMBOL_REACH = 15  # pt from a name's first or last letter to its symbol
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
