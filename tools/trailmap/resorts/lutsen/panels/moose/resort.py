"""Lutsen Mountains, the moose panel (Moose and Mystery). Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('lutsen', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, *TOP.SIZE['moose'])  # PDF points: the page
SCALE = TOP.SCALE
SOURCE = ("Lutsen Mountains' 2025-26 Moose and Mystery trail map PDF (lutsen.com): 1.5 and 2 pt green, blue and black strokes, "
          'tools/trailmap/resorts/lutsen/prepare.py; percent of the map image')
SYMBOL_REACH = 19  # pt from a name's first or last letter to its symbol
END_REACH = 15  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 4  # pt

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


JOIN, TWO_LINE = TOP.JOIN, TOP.TWO_LINE
JOIN_GAP = 24  # pt
NO_STRETCH = set()
LABEL_LINE = {'Adrenaline', 'Freefall'}  # cut slopes with no line: the stretch along the name down each
DROP = []
RENAME = TOP.RENAME
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
RATING, DEFAULT_SYMBOL, DISPLAY = TOP.RATING, TOP.DEFAULT_SYMBOL, TOP.DISPLAY
GLADES, NOT_GLADES, PARKS = TOP.GLADES, TOP.NOT_GLADES, TOP.PARKS
NO_LINE = {'First Cut': 'A short cut between Moose Meadows and Moose Glade, no line: marker at the name'}
