"""Big White's 2026-27 alpine trail map (Rad Smith's painting; bigwhite.com's maps page): one Illustrator page, the
painting under vectors. Every run is a line 3.5 pt wide in its rating's colour, an outline drawn whole, on under its
name; the names outlined capitals in the same colour, the glades' and open slopes' in small black letters with no line.
prepare.py extracts it; read by tools/trailmap/pdf_resort.py."""
import json
import os
import re

CLIP = (100, 50, 3560, 2290)  # PDF points: the page less its margins and the copyright line
SCALE = 1.25  # map px per PDF point (the painting has 1)
SOURCE = ('Big White 2026-27 alpine trail map PDF (bigwhite.com): its outlined green, blue and black trail lines read '
          'by their centre lines (tools/trailmap/pdf_outline_lines.py), tools/trailmap/resorts/big-white/prepare.py; '
          'percent of the map image')
SYMBOL_REACH = 34  # pt from a name's first or last letter to its symbol
END_REACH = 30
MATCH_ENDS = False  # a run's line is drawn whole, on under its name and symbol: the line under the letters is the run's
ALONG = 8  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
ALONG_SHORT = True
SYMBOL_ON_LINE = True
SYMBOL_OFF_LINE = 6

# the resort's grooming report (report.json, tools/trailmap/reports/bigwhite_grooming.py): every run, the lift it
# lists it under and its rating
REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
NOT_RUNS = {'Nordic Trails', 'Ice Skating Rink', "Kid's Carpet Beginner Area"}
# the lifts, each with its top as the resort's Mountain Stats page gives it
AREAS = [('alpine-t-bar', 'Alpine T-Bar', 7497), ('cliff', 'Cliff Chair', 7415), ('falcon', 'Falcon Chair', 7382),
         ('gem-lake', 'Gem Lake Express', 7290), ('bullet', 'Bullet Express', 7057),
         ('powder', 'Powder Chair', 7054), ('ridge-rocket', 'Ridge Rocket Express', 6873),
         ('black-forest', 'Black Forest Express', 6683), ('telus-park', 'TELUS Park Chair', 6545),
         ('plaza', 'Plaza Chair', 5790), ('laras-gondola', "Lara's Gondola", 5781)]
_AREA_ID = {"Lara's Gondola": 'laras-gondola', 'Bullet Express Quad': 'bullet',
            'Ridge Rocket Express Quad': 'ridge-rocket', 'Black Forest Express Quad': 'black-forest',
            'Plaza Quad Chair': 'plaza', 'Alpine T-Bar': 'alpine-t-bar', 'Powder Quad Chair': 'powder',
            'Gem Lake Express Quad': 'gem-lake', 'TELUS Park Chair': 'telus-park', 'Cliff Chair': 'cliff',
            'Falcon Double Chair': 'falcon'}
# the map's names where the report's differ
PRINTED = {'Trappers Trail': 'Trappers', 'Meadow Lark': 'Meadowlark', 'Easy Out': 'Rocket Easy Out',
           'Lower Gem Lift': 'Lower Gem', 'Upper Gem Lift': 'Upper Gem Lift Line', 'Lower Speculation': 'Speculation',
           'Ogopogo': 'Ogopogo Trail', 'Distributor (Upper)': 'Upper Distributor',
           'Black and Blue Glades': 'Black & Blue Glades'}


def _name(n):
    """A run the report lists in upper and lower parts is one trail, as the map prints it (the Distributors' parts,
    printed apart with their own symbols, are two)."""
    return PRINTED.get(n) or re.sub(r' \((Upper|Lower)\)$', '', n)


# Alpine Highway 33 and Alpine Sun Run, listed under the T-Bar, are the tops of Highway 33 and Sun Run
AREA_OF = {_name(n): _AREA_ID[a] for n, a, _r in REPORT if n not in NOT_RUNS and not n.startswith('Alpine ')}
AREA_OF.update({'Ribbon Glades': 'gem-lake', 'Loose Moose Lodge': 'plaza'})  # on the map only (a children's trail)
NAMES = sorted(AREA_OF)
JOIN = [*((g, 'Glades') for g in ('Lightning', 'Thunder', 'Talon', 'Falcon', 'Corkscrew', 'Powder', 'Blackout',
                                  'Sapphire', 'Paradise', 'Flagpole', 'Black & Blue')),
        ('Never', 'Never', 'Glades'), ('Sun Rype', 'Bowl'), ('Easter', 'Chutes'), ('TELUS', 'Park')]
JOIN_GAP = 30
RENAME = {'T BAR EASY OUT': 'T-Bar Easy Out', 'EAST ER GULLY': 'Easter Gully', 'A LLY OOP': 'Ally Oop',
          'Sun Rype Bowl': 'Sun-Rype Bowl'}


def _key(t):
    return re.sub(r'[^a-z0-9&]', '', t.lower())


_KEYS = {_key(n) for n in [*NAMES, *RENAME, *(p for parts in JOIN for p in parts)]}


def is_name(label):
    return _key(label['text']) in _KEYS


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


TWO_LINE = {' '.join(p) for p in JOIN}
NO_STRETCH = set()
LABEL_LINE = {'Loose Moose Lodge'}  # its line shows only between the words of its name
DROP = []
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = [((1694, 511), 'Showdown')]  # printed as near to Village Way's name
RATING = {}
# printed with no symbol: the report's rating (Ribbon Glades: OpenStreetMap's)
DEFAULT_SYMBOL = {**{g: 'diamond' for g in NAMES if g.endswith(' Glades')}, 'Easter Chutes': 'diamond',
                  'Sun-Rype Bowl': 'square', 'Enchanted Forest': 'square', 'TELUS Park': 'circle'}
DISPLAY = {}
GLADES = {n for n in NAMES if n.endswith(' Glades')}
PARKS = {'TELUS Park'}
NO_LINE = {}
