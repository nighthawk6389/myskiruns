"""Mont-Tremblant, the south panel. Read by tools/trailmap/pdf_resort.py; ../../prepare.py extracts it."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mont_tremblant', os.path.join(_here, '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = (0, 0, 791, 647)  # PDF points: the painting of the South Side and Versant Soleil
SCALE = 4  # map px per PDF point
SOURCE = ("Mont-Tremblant's 2026-27 trail map PDF (tremblant.ca), its South Side and Versant Soleil: 0.9 pt green, blue "
          "and black strokes and the snowparks' orange ones, tools/trailmap/resorts/mont-tremblant/prepare.py; percent "
          'of the map image')
SYMBOL_REACH = 13  # pt from a name's first or last letter to its symbol
END_REACH = 10  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 4  # pt

NAMES, AREA_OF, AS_PRINTED = TOP.NAMES, TOP.AREA_OF, TOP.AS_PRINTED
is_name = TOP.is_name


def area(c):
    raise ValueError(f'a name at {c} with no face: give it one in AREA_OF')


JOIN, TWO_LINE, JOIN_GAP = TOP.JOIN, set(), 12
NO_STRETCH = {('Nansen Bas', (355, 1279)), ('Curé Deslauriers', (991, 1655)), 'Onésime', 'Toufou', 'La Garette',
              'Belvédère'}  # printed beside their lines, or across them
NO_STRETCH_BESIDE = True  # the green runs' lines run on under their boxes
LABEL_LINE = set()
DROP, RENAME = TOP.DROP, TOP.RENAME
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
RATING, DEFAULT_SYMBOL, DISPLAY = TOP.RATING, TOP.DEFAULT_SYMBOL, TOP.DISPLAY
GLADES, NOT_GLADES, PARKS, NOT_PARKS = TOP.GLADES, TOP.NOT_GLADES, TOP.PARKS, TOP.NOT_PARKS
NO_LINE = {}
