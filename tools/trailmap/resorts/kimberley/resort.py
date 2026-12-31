"""Kimberley's trail map (skikimberley.com's resort-map page: a PDF of June 2023, the edition the resort still shows): a
painting of its four mountain faces under vectors. Runs are thin lines in green, blue and black with no name on them:
each carries its number in its symbol (a circle, a square, one or two diamonds), and a key names the numbers face by
face. Read by tools/trailmap/pdf_resort.py; prepare.py extracts it."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = (34.8, 18.5, 1028.9, 607.5)  # PDF points: the painting
SCALE = 3.6
SOURCE = ("Kimberley's trail map PDF (skikimberley.com, June 2023, shown in 2026-27), tools/trailmap/resorts/kimberley/prepare.py; "
          'percent of the map image')
# the key's four faces, each with its top in feet: its chair's top, from the ground there (tools/trailmap/lift_tops.py)
AREAS = [('northstar', 'Northstar Mountain', 5863), ('tamarack', 'Tamarack Ridge', 5548), ('vimy', 'Vimy Ridge', 6253),
         ('black-forest', 'Black Forest', 6253)]

# the map's key, face by face
_KEY = {
    'northstar': {
        '1': "Moe's", '1a': 'Canada Way', '2': 'Boundary', '3': 'School House', '4': 'Dreadnaught', '5': 'Rosa',
        '6': 'Ego Alley', '7': 'Main', '8': 'Buckhorn', '9': 'Lodge Face', '10': 'Blueberry', '11': 'Mambo',
        '12': 'Blast Off', '13': 'Bradford Blvd', '14': 'Utopia', '15': 'Back Track', '16': 'Stemwinder', '17': 'Dinkum',
        '18': 'Twilight', '19': 'Jack the Bear', '20': 'White Pine', '21': "Robinson's Ridge", '23': 'Midwinder',
        '65': "Waldie's Trail", '66': 'Easy Way', '69': 'North Star Trail'},
    'tamarack': {
        '24': "Hoot's Way", '25': 'Rush', '26': 'Bunker Hill', '27': 'Good Luck', '28': 'Tamarack', '29': 'Tusk',
        '30': 'Upshot', '30a': 'Downshot', '31': 'Rung', '32': 'Runt', '32a': 'Runt Glades', '33': 'Eureka',
        '34': "Copping's Corner", '34a': "Copping's Glades", '35': 'Pyx', '35a': 'Pyx Glades', '36': 'Pyre',
        '67': 'Shooter', '68': "Nate's Way"},
    'vimy': {
        '37': 'Vimy Ridge', '39': 'Caper', '40': 'All Over', '40a': 'All Over Glades', '41': 'Purl', '42': 'Flapper',
        '42a': "B.J.'s Run", '43': 'Fuzzy', '44': 'Flush'},
    'black-forest': {
        '38': 'Ridgeway', '45': "Anton's", '46': 'Dean Right', '47': 'Dean Glades', '48': 'Dean Left', '49': 'Comet',
        '50': 'Dorval', '51': 'Twixt', '51a': 'Twixt Glades', '52': 'Angus', '52a': 'Angus Glades', '53': 'Magma',
        '54': 'Jackpot', '54a': 'Jackpot Glades', '55': 'Twist', '56': 'Maverick', '57': 'Vortex', '58': 'Ruff',
        '59': 'Geneva', '59a': 'Geneva Glades', '60': 'Windfall', '61': 'Tramway', '62': 'Full House',
        '63': 'Notre Dame', '64': 'Pine Flats'},
}
KEY = {n: name for runs in _KEY.values() for n, name in runs.items()}
# a number in two ratings, on the map and in the key, is two runs: Upper and Lower
KEY_IN = {('7', 'circle'): 'Upper Main', ('7', 'square'): 'Lower Main',
          ('45', 'square'): "Upper Anton's", ('45', 'diamond'): "Lower Anton's"}
_SPLIT = {n for n, _t in KEY_IN}


def name_of(number, symbol):
    return KEY_IN.get((number, symbol)) or KEY[number]


AREA_OF = {name: a for a, runs in _KEY.items() for n, name in runs.items() if n not in _SPLIT}
PRINTED = ('Easy Way Down', 'Home Run Ski Way')  # printed on the map itself, in green, with no number
AREA_OF.update({name: 'northstar' for name in PRINTED})
AREA_OF.update({name: next(a for a, runs in _KEY.items() if n in runs) for (n, _t), name in KEY_IN.items()})
NAMES = sorted(AREA_OF)
AS_PRINTED = False

GROUPED = True  # each symbol carries its run's number, so its name
SYMBOL_REACH = 4  # pt from a label (a number in its symbol) to its symbol
END_REACH = 4
MATCH_ENDS = False
WHOLE_LINES = True
ALONG = 3  # pt
ALONG_NEAREST = True
ALONG_FIRST = True
SYMBOL_ON_LINE = True
SYMBOL_OFF_LINE = 2
ON_CIRCLE = 4  # pt: a number alone on its line names it
MARK_ON_EACH = True

JOIN, TWO_LINE, JOIN_GAP = [], set(), 1
NO_STRETCH, LABEL_LINE = set(), set()
DROP, RENAME, RENAME_AT = [], {}, []
EXTRA = [('Easy Way Down', 819, 1585, 'circle'), ('Home Run Ski Way', 520, 1935, 'circle')]
SYMBOL_FIX, SYMBOL_OF = [], []
RATING, DISPLAY, DEFAULT_SYMBOL = {}, {}, {}
GLADES = {n for n in NAMES if n.endswith('Glades')}
NOT_GLADES, PARKS = set(), set()
NO_LINE = {name: f'Number {n} stands on its slope with no line: marker at the number' for n, name in KEY.items()}
NO_LINE.update({name: f'Number {n} stands on its slope with no line: marker at the number' for (n, _t), name in KEY_IN.items()})
NO_LINE['Home Run Ski Way'] = 'A name along the slope, with no line: marker at the name'


def is_name(label):
    return label['text'] in AREA_OF


def area(c):
    raise ValueError(f'a number at {c} with no area: give it one in AREA_OF')

# the resort's grooming report names these otherwise (report.json; tools/trailmap/reports/compare.py)
ELSEWHERE = {'Upper Main': 'Main', 'Lower Main': 'Main', "Upper Anton's": "Anton's", "Lower Anton's": "Anton's",
             "Copping's Corner": 'Midget', "Waldie's Trail": "Waldie's Way", 'Bradford Blvd': "Bradford's Blvd"}
