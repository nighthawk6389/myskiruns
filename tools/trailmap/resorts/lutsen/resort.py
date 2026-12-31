"""Lutsen Mountains' two trail maps (lutsen.com's trail-map page: a one-page PDF each, by VistaMap, September 2025): Ullr
and Eagle Mountains from the lake side, Moose and Mystery Mountains from the other, the base between them on both. A
painting under vectors: runs are 1.5 or 2 pt strokes in green, blue and black, broken for their names, each name's symbol
at its upper end; roads and catwalks are dashed, Caribou Curve (a "fun slope") teal, Timberjack (freestyle) orange. Names
are outlined capitals, the gladed areas' brown with a tree sign and no line. Read by tools/trailmap/pdf_resort.py, panel
by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here); prepare.py
extracts them."""
import json
import os
import re

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('eagle', 'Ullr & Eagle'), ('moose', 'Moose & Mystery')]
PDF = {'eagle': 'UE.pdf', 'moose': 'MM.pdf'}
SIZE = {'eagle': (2662.1, 1399.5), 'moose': (2744.5, 1546.2)}  # the page, PDF points
LEGEND = {'eagle': (2200, 795, 2648, 1162), 'moose': (59, 1128, 503, 1491)}
SCALE = 1.8  # map px per PDF point

_REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))
# the report's four mountains, each with its top as the maps print it
AREAS = [('ullr', 'Ullr Mountain', 1541), ('eagle', 'Eagle Mountain', 1656), ('moose', 'Moose Mountain', 1689),
         ('mystery', 'Mystery Mountain', 1695)]
_ID = {name: aid for aid, name, _e in AREAS}
# on the report and on neither map (its Bull Run is the maps' Upper and Lower Bull Run)
REPORT_ONLY = {'Catwalk (Return to Eagle Ridge)', 'Crosscut', 'Huff and Puff', 'Bull Run'}
AREA_OF = {n: _ID[a] for n, a, _r in _REPORT['trails'] if n not in REPORT_ONLY}
AREA_OF.update({'Upper Bull Run': 'moose', 'Lower Bull Run': 'moose'})
NAMES = sorted(AREA_OF)
AS_PRINTED = False  # spelled as the report has them
RENAME = {"CHRIS'S COULOIR": "Chris' Couloir", "GEORGE'S": "George's Run", 'BRIDGE RUN': 'Upper Bridge Run'}
JOIN = [('SPLIT', 'ROCK'), ('MANITOU', 'BOWL'), ('SHORT', 'SHOT'), ('BIG', 'BUNNY'), ('LIFT', 'LINE'),
        ('CARIBOU', 'CURVE'), ('CARIBOU', 'RETURN'), ('SECOND', 'CUT'), ('FIRST', 'CUT'), ('GLADE', 'ACCESS'),
        ('LOG', 'CHUTE'), ('LOWER', 'MEADOWS'), ('MIDDLE', 'MEADOWS')]
# of these, the ones printed on two lines (the others are one line with a wide space)
TWO_LINE = {'SPLIT ROCK', 'MANITOU BOWL', 'SHORT SHOT', 'LIFT LINE', 'CARIBOU RETURN', 'SECOND CUT', 'FIRST CUT', 'GLADE ACCESS'}
# the brown names with a tree sign ("gladed area")
GLADES = {"Molly's Folly", "Charlotte's Web", 'Dipsy Doodle', 'Highline', 'Red Rider', 'White Wolf', 'The Stash',
          'Black Spruce', "Dave's Glade", 'Maple Glade', 'Sugar Maple', 'Buckshot', 'Moose Tracks', 'Red Fox',
          'Cedar Ridge', "Bear's Den", 'Moose Maze', 'Bobcat', 'Lynx'}
NOT_GLADES = {'Moose Glade', 'Glade Access'}  # cut runs
PARKS = {'Timberjack'}  # freestyle terrain, orange
RATING = {}
DEFAULT_SYMBOL = {'Timberjack': 'square'}  # an orange S/M pill for a symbol: the report's intermediate
DISPLAY = {}
MARK_ON_EACH = True


def _key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


_KEYS = {_key(n) for n in [*NAMES, *RENAME, *(p for parts in JOIN for p in parts)]}


def is_name(label):
    return _key(label['text']) in _KEYS


if __name__ == '__main__':
    print(len(NAMES), 'names:', NAMES)
