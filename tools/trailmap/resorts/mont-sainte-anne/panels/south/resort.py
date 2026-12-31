"""Mont-Sainte-Anne, the south panel (the south side). Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mont_sainte_anne', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, 1280, 1008)  # PDF points: the painting (the list is under it)
SCALE = 3  # map px per PDF point
WIDTHS = [(3.6, 3.8, ('green', 'blue', 'black')), (2.4, 2.6, ('green',))]  # pt: the runs' strokes; La Passe à Pierrot's
SKIP = []  # parts of the page that are not this panel's
SIZES = (13, 26)  # pt: a symbol's
ON = 6  # pt: a letter this near a line is printed on it
BESIDE = {  # names printed off their line, and lines with none of their own: a point on each (PDF points)
    "L'Oie Blanche": [(540, 788)],  # printed on two lines across it
    'Première Glisse': [(589, 827)],  # its name above its circle, the line below it: as long as the carpet beside it
    'La Passe à Alex': [(1118, 270)],  # its name along the ridge, its line down from the last letter
    'La Passe à Pierrot': [(824, 231)],  # a thin line, with an arrow from its name
    "L'Antre du Dragon": [(836, 260)],  # an arrow from its name
    'La Cachette': [(812, 284)],  # its name beside its line
    "L'Érablière": [(868, 415)],  # its name beside its line
    'La Yahoo': [(991, 407), (1023, 410)],  # two lines, crossing above its name, one each side of it
    'La Montmorency': [(937, 340)],  # its upper half, black, with its diamond (the lower is blue): OSM, and the list's 363 m
    'La Crête': [(378, 754)],  # its foot, blue, with a square of its own: OSM, and the list's 625 m, summit to base
}
SOURCE = ("Mont-Sainte-Anne's south side trail map PDF of December 2026 (mont-sainte-anne.com): 3.7 pt green, blue and black strokes, "
          'tools/trailmap/resorts/mont-sainte-anne/prepare.py; percent of the map image')
GROUPED = True  # each line carries its run's name, and each symbol its line's
WHOLE_LINES = True
SYMBOL_REACH = 26  # pt from a name's first or last letter to its symbol
END_REACH = 24  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 6  # pt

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
