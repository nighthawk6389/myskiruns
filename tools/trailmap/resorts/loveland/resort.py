"""Loveland's trail map: skiloveland.com publishes the season's as a 1920 x 960 px JPEG only (TrailMap-96x48, October
2025, still its map in 2026-27), the artwork of its 2015-16 PDF (a painting by Kevin Mastin under vectors, skimap.org's
map 9223) with the runs' lines unchanged. Runs are 1.5 pt strokes in green, blue and black, the Easiest Way Down's and
the cat tracks' dashed, broken for their names, each name in its run's colour along it; bowls and chutes are a name under a
symbol, between black lines down their edges. The lines and names are the PDF's, registered on the JPEG (REG); the
symbols, half of them new since, and the names it moved or added (GONE, ADDED) are read on the JPEG. Read by
tools/trailmap/pdf_resort.py; prepare.py extracts it."""
import json
import os
import re

SCALE = 1.5  # map px per point of the PDF's page
# where the PDF's page lies on the JPEG (register_pages.py: 2836 inliers, median residual 0.21 px):
# x' = a x + b y + c, y' = d x + e y + f
REG = (0.7450677, -0.0000528, -27.9834, -0.0000410, 0.7446173, -256.5159)
JPG_SIZE = (1920, 960)
CLIP = (37.56, 344.5, 2614.2266666666665, 1633.1666666666667)  # PDF points: what the JPEG shows
SIZE = (3865, 1933)  # map px
INSETS = [(388, 806, 796, 917), (1398, 688, 1843, 915)]  # the JPEG's facility insets and key, px
SOURCE = ('Loveland trail map: the 2015-16 PDF (skimap.org map 9223), green, blue and black 1.5 pt strokes, registered '
          'on the 2025-26 image, tools/trailmap/resorts/loveland/prepare.py; percent of the map image')

SYMBOL_REACH = 24  # pt from a name to its symbol (over a bowl's name, or on the line before a run's)
SYMBOL_CENTRE = True
END_REACH = 9  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 6  # pt: a name printed beside its line
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}

# the JPEG's symbols, px (checks/diamonds.py finds them); 'EX' (Extreme Terrain) is two diamonds with the letters in them
EX = 'double-diamond'
SYMBOLS = [
    ('diamond', 857.4, 117.8), ('diamond', 1569.5, 145.2), ('diamond', 1211.8, 148.0),
    ('diamond', 1662.1, 305.8), ('diamond', 800.9, 309.9), ('diamond', 1399.5, 324.4),
    ('diamond', 1670.5, 352.0), ('diamond', 1642.5, 357.0), ('diamond', 1266.5, 384.8), ('diamond', 1350.0, 392.6),
    ('diamond', 722.6, 393.5), ('diamond', 1307.8, 426.9), ('diamond', 884.4, 487.1), ('diamond', 901.2, 528.5),
    ('diamond', 873.4, 550.8), ('diamond', 1304.1, 628.5),
    ('double-diamond', 1610.1, 128.8), ('double-diamond', 1266.5, 146.4), ('double-diamond', 1248.4, 218.1),
    ('double-diamond', 1573.8, 230.5), ('double-diamond', 664.2, 362.0), ('double-diamond', 653.0, 413.8),
    ('double-diamond', 796.6, 509.6), ('double-diamond', 1369.5, 561.1), ('double-diamond', 824.6, 563.5),
    (EX, 922.1, 153.0), (EX, 1055.8, 157.2), (EX, 1463.8, 169.4), (EX, 1500.8, 168.2), (EX, 1677.1, 213.0),
    (EX, 654.8, 334.0), (EX, 1337.6, 433.8), (EX, 1369.5, 489.6), (EX, 985.5, 503.8),
    # Rock Chutes' other lines, and two with no run's name by them: Porcupine Ridge's cirque, the ridge by Lift 9's top
    (EX, 1646.5, 110.8), (EX, 1656.1, 162.1), (EX, 756.6, 166.5), (EX, 1226.1, 119.5),
]
# (left out: the diamond halfway between Jelly Roll and Castle Rock and the one between Challenger and North Star, each for
# both: names in black are black runs anyway, COLOR_SYMBOL)
LOOSE_SYMBOLS = 'expert terrain with no name on the map'

# names the JPEG no longer prints there (its East Ropes moved down for Tunnel Face; Porcupine Saddle moved up), and
# the ones it prints anew: (text, colour, the letters' line, JPEG px)
GONE = {'East Ropes', 'Porcupine', 'Saddle', 'Zig-Zag'}
ADDED = [('Tunnel Face', 'black', [(1354, 503), (1385, 503)]), ('East Ropes', 'black', [(1355, 576), (1384, 576)]),
         ('Porcupine Saddle', 'black', [(840, 133), (878, 133)]),
         ('Zig-Zag', 'green', [(89, 546), (178, 546)])]

JOIN = [('The', 'Plunge'), ('Upper', "Richard's"), ('No. 4', 'Headwall'), ('Fail Safe', 'Trees'), ('West', 'Ropes'),
        ('Primer', 'Bowl'), ('Patrol', 'Bowl'), ("Bennett's", 'Bowl'), ('Cat Walk', 'Trees'), ("Cat's Nix", 'Trees')]
TWO_LINE = {' '.join(p) for p in JOIN}
JOIN_GAP = 40  # pt: a name's second line, centred under the first
AS_PRINTED = True
RENAME = {'Dueces Wild': 'Deuces Wild',  # the map's slip: the report and the card game have it so
          "Upper Richard's": "Upper Richard's Run"}
DISPLAY = {}
GLADES = {'Cat Walk Trees', 'Fail Safe Trees', "Cat's Nix Trees"}
PARKS = {'Royal Flush', 'Straight Flush'}  # the report's terrain parks: the orange ovals on their lines
# as their symbols, printed off to one side (Velvet Hammer's: the EX between it and Super Nova's line)
RATING = {'Marmot': 'double-diamond', 'Tickler': 'double-diamond', 'Velvet Hammer': 'double-diamond'}
NO_LINE = {'East Ropes': 'a glade: its name and symbol, no line', 'West Ropes': 'a glade: its name and symbol, no line',
           'Tunnel Face': 'a glade: its name and symbol, no line'}

NOT_NAMES = {'Rock House', 'Ptarmigan', 'Roost', 'Ginny Lee', 'Cabin', 'E-Tow Cabin', 'National', 'Forest Area', 'Closure',
             'Loveland Pass', 'Golden Bear', 'Access Tunnel', 'Return to Base Area', 'Backcountry', 'Access Point',
             'Eisenhower/Johnson', 'Tunnels', 'EXIT 216', 'Loveland Ski Area is located', 'in Arapaho National Forest'}


def is_name(label):
    return label['text'] not in NOT_NAMES and any(ch.isalpha() for ch in label['text']) and len(label['text']) > 2


# the report's tables, one for each lift (its magic carpet's, Lift 3's and Lift 7's are Loveland Valley's), each with
# its lift's top as the report prints it (the Valley's: Lift 3's)
AREAS = [('chets-dream', "Chet's Dream", 11838), ('lift-2', 'Lift 2', 11240), ('ptarmigan', 'Ptarmigan', 12050),
         ('lift-4', 'Lift 4', 12195), ('lift-6', 'Lift 6', 11865), ('lift-8', 'Lift 8', 12131),
         ('lift-9', 'Lift 9 & the Ridge', 12700), ('valley', 'Loveland Valley', 11454)]
_TABLE = {"Chet's Dream": 'chets-dream', 'Lift 2': 'lift-2', 'PTARMIGAN LIFT': 'ptarmigan', 'Lift 4': 'lift-4',
          'Lift 6': 'lift-6', 'Lift 8': 'lift-8', 'Lift 9': 'lift-9', 'Lift 3': 'valley', 'Rainbow Magic Carpet': 'valley'}
# the map's names the report has otherwise (the report's South Chute # 1 and # 2 and North Chutes # 1 and # 2 are lines of
# the map's South Chutes and North Chutes)
REPORT_AS = {"Upper Richard's Run": 'Upper Richards Run', "Richard's Run": 'Lower Richards Run', 'Firecut': 'Fire Cut',
             'North Turtle Creek': 'No. Turtle Creek', 'South Turtle Creek': 'So. Turtle Creek',
             'North Blackjack': 'No. Blackjack', 'South Blackjack': 'So. Blackjack', 'No. 4 Headwall': '# 4 Headwall',
             'Fail Safe': 'Fail Safe Catwalk', 'Wild Child': 'Wild Child Chutes', 'North Star': 'North Star Bowl',
             'Cat Walk': 'Catwalk', 'North Chutes': 'North Chutes # 1'}
_REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))


def _key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


REPORT_KEYS = {_key(n): _TABLE[lift] for n, lift, _r in _REPORT['trails']}
# on the map and not on the report, with the lift of the runs beside them
AREA_OF = {"Cat's Nix Trees": 'chets-dream', 'Tunnel Face': 'lift-8'}
AREA_OF.update({m: REPORT_KEYS[_key(r)] for m, r in REPORT_AS.items()})


class _Areas(dict):
    def get(self, name, default=None):
        return super().get(name) or REPORT_KEYS.get(_key(name)) or default


AREA_OF = _Areas(AREA_OF)


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')
