"""Nakiska's trail map (skinakiska.com's resort-map page: the 2026-27 map, a PNG; its artwork, a drawing all in vectors, is
the resort's PDF of December 2025). Runs are thin lines in green, blue and black with no name on them: each carries its number
in its symbol (a circle, a square, one or two diamonds), and a key names the numbers. Read by
tools/trailmap/pdf_resort.py; prepare.py extracts it."""
CLIP = (2, 0, 1073, 680.5)  # PDF points: the drawing, down to the key's band
SCALE = 3
SOURCE = ("Nakiska trail map PDF of December 2025 (the 2026-27 map's artwork), tools/trailmap/resorts/nakiska/prepare.py; percent "
          'of the map image')
# the four chairs, each with the runs that start from its top (or lead on from those), and the key's Monster Glades. Tops in
# feet: the Gold Chair's as printed (the map's top elevation), the others' from the ground (tools/trailmap/lift_tops.py)
AREAS = [('gold', 'Gold Chair', 7415), ('monster-glades', 'Monster Glades', 7415), ('olympic', 'Olympic Chair', 6293),
         ('silver', 'Silver Chair', 6378), ('bronze', 'Bronze Chair', 5171)]

# the map's key
_KEY = {
    'gold': {
        '6': 'Eagle Tail', '6a': 'Eagle Tail Connector', '6b': 'Lower Eagle Tail', '7': 'Bobtail', '8': 'Old Sun',
        '9': 'Rustler', '10': 'Crowfoot', '11': 'Whiskey Gap', '12': 'Gold Rush', '13': 'Little Hunter', '14': "Bull's Head",
        '15': 'Red Crow', '16': 'Whoop-Up', '17': 'Upper Mapmaker', '18': 'Walking Buffalo', '31': 'Gold Road', '32': 'Arrow',
        '35': 'Middle Mapmaker', '39': 'Turbo Traverse'},
    'olympic': {
        '29': 'Big Bear', '42': 'Olympic Easy Way', '44': 'Lower Mapmaker', '45': 'Amphitheater', '46': 'Morley Flats'},
    'silver': {
        '1': 'Legacy', '1a': 'Chiniki Cut-Off', '2': 'North Axe', '2a': 'Legacy Connector', '2b': 'Goodstoney By-Pass',
        '3': 'Lower North Axe', '4': 'Lower Homesteader', '5': 'Grand Trunk', '19': 'Upper Homesteader',
        '19a': 'Eye Opener Connector', '20': 'Lower Eye Opener', '21': 'Upper Mighty Peace', '21a': 'Passmore Pass',
        '22': 'Upper Elbow', '23': 'Maverick', '30': 'Homesteader Easy Way', '30b': 'Homesteader Pitch', '33': 'Rue Rado',
        '34': 'Upper Eye Opener', '36': 'Lower Legacy', '37': 'Lower Mighty Peace', '38': 'Lower Elbow', '41': 'Ralley Alley',
        '65': 'Easy Street'},
    'bronze': {'24': 'Sweetgrass', '25': 'Sundance', '26': 'Chinook', '28': 'Powderface'},
    'monster-glades': {
        '40': 'Highway 40', '47': 'Osprey Alley', '48': 'Cougar', '49': 'North Boundary', '50': 'Grizzly Paw',
        '51': 'Switchback', '52': 'Rye Whiskey', '53': 'Marmot', '54': 'Goat', '55': 'Magpie', '56': 'Cutthroat',
        '57': 'Ribbon Creek', '58': 'Upper Gully', '59': 'Gully', '60': 'M-9', '61': 'Rye Whisky', '62': 'Hallo',
        '63': 'Sparrowhawk', '64': 'Boundary'},
}
KEY = {n: name for runs in _KEY.values() for n, name in runs.items()}
# a number in two ratings, on the map and in the key (a black diamond behind its blue square), is two runs: Upper and Lower
_SPLIT = ('40', '47', '48', '49')
KEY_IN = {(n, t): f'{half} {KEY[n]}' for n in _SPLIT for t, half in (('diamond', 'Upper'), ('square', 'Lower'))}

# the number in each symbol, read on crops of the page: number -> its symbols' middles (PDF points)
NUMBERS = {
    '1': [(520, 339)], '1a': [(452, 403)], '2': [(576, 318)], '2a': [(492, 383)], '2b': [(466, 402)], '3': [(386, 464)],
    '4': [(439, 587)], '5': [(663, 317)], '6': [(707, 180)], '6a': [(736, 216)], '6b': [(713, 301)], '7': [(683, 254)],
    '8': [(692, 293)], '9': [(695, 340)], '10': [(732, 260)], '11': [(730, 303)], '12': [(722, 347)], '13': [(785, 190)],
    '14': [(790, 249)], '15': [(822, 255)], '16': [(858, 249)], '17': [(859, 166)], '18': [(937, 261)], '19': [(623, 374)],
    '19a': [(554, 474)], '20': [(458, 516)], '21': [(570, 372)], '21a': [(528, 389)], '22': [(454, 439)], '23': [(490, 468)],
    '24': [(247, 608)], '25': [(296, 586), (244, 633)], '26': [(295, 611)], '28': [(346, 607)], '29': [(793, 366)],
    '30': [(626, 456), (494, 547)], '30b': [(514, 574)], '31': [(933, 140), (875, 220), (1007, 229)], '32': [(750, 242)],
    '33': [(648, 307)], '34': [(587, 389)], '35': [(906, 272)], '36': [(377, 438)], '37': [(477, 448)], '38': [(401, 475)],
    '39': [(757, 126)], '40': [(863, 137), (886, 164)], '41': [(584, 333)], '42': [(783, 354)], '44': [(828, 381)],
    '45': [(744, 355)], '46': [(697, 428)], '47': [(883, 127), (910, 154)], '48': [(898, 121), (927, 151)],
    '49': [(912, 110), (967, 154)], '50': [(897, 156)], '51': [(971, 181)], '52': [(986, 237)], '53': [(969, 229)],
    '54': [(962, 241)], '55': [(963, 280)], '56': [(959, 299)], '57': [(955, 310)], '58': [(939, 115)], '59': [(981, 154)],
    '60': [(940, 100)], '61': [(994, 151)], '62': [(978, 110)], '63': [(1019, 151)], '64': [(967, 94), (1032, 151)],
    '65': [(658, 357)],
}


def name_of(number, symbol):
    return KEY_IN.get((number, symbol)) or KEY[number]


AREA_OF = {name: a for a, runs in _KEY.items() for n, name in runs.items() if n not in _SPLIT}
AREA_OF.update({name: 'monster-glades' for name in KEY_IN.values()})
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
EXTRA, SYMBOL_FIX, SYMBOL_OF = [], [], []
RATING, DISPLAY, DEFAULT_SYMBOL = {}, {}, {}
GLADES = {n for n in NAMES if AREA_OF[n] == 'monster-glades'}
NOT_GLADES, PARKS = set(), set()
NO_LINE = {}


def is_name(label):
    return label['text'] in AREA_OF


def area(c):
    raise ValueError(f'a number at {c} with no area: give it one in AREA_OF')
