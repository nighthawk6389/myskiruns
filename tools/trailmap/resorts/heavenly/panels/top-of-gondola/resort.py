"""Heavenly, the Top of Gondola inset (the area round Tamarack Lodge drawn larger, under the main painting; the page's
part in ../../prepare.py). Trail lines are blue and green outlines, 2.7 pt wide; names are dark outlined glyphs, or live
text where this edition adds or changes them, the symbol just before the name, printed along their line or beside it;
the lifts' and buildings' names are printed alike. Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location('heavenly', os.path.join(os.path.dirname(__file__), '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = TOP.PAGE['top-of-gondola']  # the panel's part of the page (pt)
SCALE = TOP.SCALE  # map px per PDF point
SOURCE = ('Heavenly 2026-27 trail map PDF (skimap.org 51080), Top of Gondola inset; its outlined blue and '
          'green lines, tools/trailmap/resorts/heavenly/prepare.py; percent of the map image')
SYMBOL_REACH = 12  # pt from a name's first or last character to its symbol
END_REACH = 9  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 7  # pt: a name printed beside its line, about a character's height off it
ALONG_NEAREST = True
ALONG_FIRST = True
NO_STRETCH_BESIDE = True


def is_name(label):
    """The inset's names are drawn first on the page, lifts and buildings among them (DROP), those this edition adds
    or changes at its end."""
    return label['seq'] < 700 or 11140 < label['seq'] < 11155


# names printed in parts (on two lines), in reading order; Black Bear Carpet's three lines (a lift)
JOIN = [('EASY', 'STREET'), ('BIG', 'EASY'), ('TO', 'NEVADA'), ('TUBING', 'HILL'), ('BLACK', 'BEAR', 'CARPET')]
JOIN_GAP = 20  # pt between the parts' glyph centres (the inset's letters are twice the main map's)
TWO_LINE = set()
NO_STRETCH = set()
LABEL_LINE = set()
# the panel's title (its letters read as ONDO), lifts (names in red boxes: the Big Easy lift, the Red Fir tow, the
# Black Bear carpet, the Tubing lift, the Gondola), the tubing hill, the buildings, and the pointers to the two sides
DROP = [(t, None) for t in ('ONDO', 'TO NEVADA', 'TO CALIFORNIA', 'TUBING LIFT', 'GONDOLA', 'BEAR CAVE',
                            'WINTER ACTIVITIES', 'BLACK BEAR CARPET', 'TUBING HILL')
        ] + [('BIG EASY', (1132, 736)), ('RED FIR', (1220, 472))]
RENAME = {'LOWER VON SCHMIDT': 'Von Schmidt Lower', 'BLACK BEAR': 'Black Bear Hollow'}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DEFAULT_SYMBOL = {}
DISPLAY = {}
GLADES = set()
PARKS = set()
NO_LINE = {}
NAMES = TOP.NAMES
AREA_OF = TOP.AREA_OF
KEEP_ID = TOP.KEEP_ID


def area(c):
    """A name the trail report doesn't list: the inset is the Top of Gondola area."""
    return 'top-of-gondola'
