"""Grand Targhee's 2026-27 trail map (grandtarghee.com's trail-maps page: one PDF page, VistaMap's painting under
vectors): the runs 1 pt strokes in their colours (green, blue, near-black), the traverses 1.5 pt dashed ones, every
name in a gap of its run's line in outlined near-black glyphs, its symbol on the line at the name's upper end; a few
tree runs and bowls a name and a diamond with no line. Read by tools/trailmap/pdf_resort.py; prepare.py extracts
it."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = (0, 0, 1816.93, 997.35)  # PDF points: the whole page
SCALE = 2.75  # map px per PDF point
SOURCE = ('Grand Targhee 2026-27 trail map PDF (grandtarghee.com): green, blue and black 1 and 1.5 pt strokes, '
          'tools/trailmap/resorts/grand-targhee/prepare.py; percent of the map image')
SYMBOL_REACH = 13  # pt from a name's first or last letter (or its middle) to its symbol
SYMBOL_CENTRE = True  # the names with no line print their diamond under their middle
END_REACH = 9  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 4  # pt: a name printed beside its line

# the resort's lifts & trails report (report.json: every run under its lift, with its rating). It lists a long run's
# upper, middle and lower parts apart; the map prints one name (Rendezvous and Rolling Thunder twice on their lines)
REPORT = json.load(open(os.path.join(HERE, 'report.json')))['trails']
# its lifts (the app's areas), each with its top: the summit's elevation printed by it (Fred's Mountain 9,862',
# Peaked Mountain 9,830', Mary's Nipple 9,920', which is hiked), else OpenStreetMap's lift line on the USGS's 10 m
# elevation model (tools/trailmap/lift_tops.py)
AREAS = [('dreamcatcher', 'Dreamcatcher', 9862), ('colter', 'Colter', 9830), ('sacajawea', 'Sacajawea', 8884),
         ('blackfoot', 'Blackfoot', 9264), ('shoshone', 'Shoshone', 8300), ('marys-nipple', "Mary's Nipple", 9920)]
_AREA_ID = {name: aid for aid, name, _e in AREAS} | {"Mary's": 'marys-nipple'}
AREA_OF, NAMES = {}, []
for _n, _a, _r in REPORT:
    _n = re.sub(r' (Upper|Middle|Lower)$', '', _n)
    if _a in _AREA_ID and _n not in AREA_OF:
        AREA_OF[_n] = _AREA_ID[_a]
        NAMES.append(_n)
# printed on the map, not in the report: the trees below Ermine, reached from Colter
AREA_OF['Thunder Trees'] = 'colter'
NAMES.append('Thunder Trees')


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


# text in the names' glyphs that isn't a run: the peaks and their elevations (larger letters), the runs printed on
# lifts' signs are maroon
PEAKS = {'MOUNT', 'MOUNTA', 'MORAN', 'WEN', 'GRAND', 'TETON', 'DDLETETON', "MARY'S", 'PPLE', 'PEAKED'}


def is_name(label):
    t = label['text']
    return t not in PEAKS and not re.search(r"\d'$", t) and not (t == "FRED'S" and label['c'][1] < 300)


# names printed in parts, in reading order
JOIN = [('POWDER', 'CACHE'), ('LOST', 'WARR-OR'), ('ALLEY OO P', 'ALLEY'), ("FRED'S", 'CHUTE'),
        ('HAPPY HUNTING', 'GROUNDS'), ('LITTLE', 'BIG HORN'), ('L-TTLE BEAVER', 'TRAVERSE'),
        ('CHIEF JOSEPH', 'TRAVERSE')]
JOIN_GAP = 12  # pt
TWO_LINE = {' '.join(p) for p in JOIN}
# a name with no line, printed beside Bobcat's (its marker, no stretch along its letters)
NO_STRETCH = {'Middle Earth'}
LABEL_LINE = set()
DROP = []
# the glyphs' shapes are read turned any way, so I and the hyphen are one shape; the exhibitions are abbreviated on
# the map, and three names shortened or spelled another way
RENAME = {'LOST WARR-OR': 'Lost Warrior', 'ALLEY OO P ALLEY': 'Alley Oop Alley',
          'L-TTLE BEAVER TRAVERSE': 'Little Beaver Traverse', 'D REAMWEAVER': 'Dreamweaver',
          'L. EXHIBITION': 'Lower Exhibition', 'U. EXHIBITION': 'Upper Exhibition',
          'NORTH POLE': 'North Pole Terrain Park', 'SITTING BULL': 'Sitting Bull Ridge'}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
# the circle on North Pole's green line, out of its name's reach
SYMBOL_OF = [((1220, 1651), 'North Pole Terrain Park')]
RATING = {}
DEFAULT_SYMBOL = {}
PARKS = {'North Pole Terrain Park'}  # an orange band with its name along it
GLADES = set()
DISPLAY = {}
NO_LINE = {}
