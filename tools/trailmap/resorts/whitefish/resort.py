"""Whitefish Mountain Resort's 2026-27 trail maps (skimap.org 49291 to 49293: a one-page PDF each for the Front Side,
the North Side and Hellroaring Basin): James Niehues's paintings under vectors. Each run is one stroke in its colour,
drawn on under its name (live text in the same colour; some names on Hellroaring Basin's map and a few on the Front
Side's are outlines) and its symbol; the easiest routes down have a yellow casing, the night skiing's runs a purple one,
the terrain parks are orange. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and
decisions.py, which take NAMES, AREA_OF and the rest from here); prepare.py extracts them."""
import json
import os
import re

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front-side', 'Front Side'), ('north-side', 'North Side'), ('hellroaring', 'Hellroaring Basin')]
# the map's sides, each with the summit's elevation as printed (6,817 ft: the three share the summit)
AREAS = [('front-side', 'Front Side', 6817), ('north-side', 'North Side', 6817),
         ('hellroaring', 'Hellroaring Basin', 6817)]
# the trail report (report.json: the snow report page's runs, by lift): each lift's side
_SIDE = {'Chair 7 - Big Creek Express': 'north-side', 'Chair 11 - Flower Point': 'north-side',
         'Bigfoot T-Bar 2': 'north-side', 'Chair 8 - Hellroaring': 'hellroaring'}
REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
NAMES = sorted({n for n, _l, _r in REPORT})
AS_PRINTED = True  # names are shown as the report spells them, the others as printed
AREA_OF = {n: _SIDE.get(lift, 'front-side') for n, lift, _r in REPORT}


def area_of_panel(panel):
    def area(c):
        return panel
    return area


def key(name):
    """A name with case, spaces and punctuation left out (pdf_resort.py's spelling_key)."""
    return re.sub(r'[^a-z0-9]', '', name.lower())


# names printed on two lines (Snow Making Ponds on three)
JOIN = [('Snow', 'Making', 'Ponds'), ('Elephants', 'Graveyard'), ('Upper', 'Langley'), ('Don’s', 'Descent'),
        ('Evan’s', 'Heaven'), ('Trapper’s', 'Trail'), ('Over', 'The Hill Gang'), ('Good', 'Medicine'),
        ('Bad', 'Medicine'), ('Powder', 'Bowl'), ('Little', 'Bavaria'), ('Huckleberry', 'Patch'),
        ('Ptarmigan', 'Bowl'), ('Alpinglow', 'Alley'), ('Minnow', 'Park'), ('One Grand', 'Parade'),
        ('Gray’s Golf', 'Course')]
TWO_LINE = {' '.join(p) for p in JOIN}
# as the report names them (NAMES spells the rest by their letters)
RENAME = {'2nd Street': '2nd Street Park', 'The Depot': 'Depot Terrain Park', 'Bench Run': 'Bench Runs',
          'Mully’s Moguls': "Mully's Moguls"}  # (the last is not on the report)
_KEYS = {key(n) for n in [*NAMES, *RENAME, *(p for parts in JOIN for p in parts)]}
# the terrain parks have a pill (XS, M, ML, SML: their features' sizes) for a symbol: the report's ratings
DEFAULT_SYMBOL = {'Minnow Park': 'circle', '2nd Street Park': 'square', 'Central Avenue': 'square',
                  'Depot Terrain Park': 'square'}
RATING = {}
DISPLAY = {}
MARK_ON_EACH = True  # Good Medicine's name is on two maps
GLADES = set()
PARKS = {'2nd Street Park', 'Central Avenue', 'Depot Terrain Park', 'Minnow Park'}  # orange names and pills


def is_name(label):
    return key(label['text']) in _KEYS
