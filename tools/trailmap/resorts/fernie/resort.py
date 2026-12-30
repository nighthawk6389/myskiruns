"""Fernie's 2026-27 trail map (skifernie.com's resort-map page: one image, 200 dpi): Peter Powers's painting of the
five bowls under runs in green, blue and black with no name on them, each with its number in its symbol (a circle, a
square, one or two diamonds) and a key of numbers by bowl. Two insets: Cedar Bowl from its front, and Polar Peak
("Extreme terrain"). The 2025-26 PDF (skimap.org 41906) is the same artwork with vectors: it gives the lines. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take KEY, AREA_OF and
the rest from here); prepare.py extracts them."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Full map'), ('cedar-bowl', 'Cedar Bowl'), ('polar-peak', 'Polar Peak')]

# last season's page (PDF points) on this season's image (px): px = pt * K + OFFSET, within a pixel all over it, the
# insets too (phase correlation on eighteen windows; register_pages.py: 0.4 px median)
K, OFFSET = 200 / 72, (-5.3, -1.3)


def clip(x0, y0, x1, y1):
    """A box of the image (px) in the PDF page's points."""
    return tuple(round((v - OFFSET[i % 2]) / K, 4) for i, v in enumerate((x0, y0, x1, y1)))


# the key's bowls, each with its top in feet
AREAS = [('siberia-bowl', 'Siberia Bowl', 5662), ('timber-bowl', 'Timber Bowl', 6316), ('currie-bowl', 'Currie Bowl', 6316),
         ('polar-peak', 'Polar Peak', 7000), ('lizard-bowl', 'Lizard Bowl', 5545), ('cedar-bowl', 'Cedar Bowl', 5545),
         ('lower-mountain', 'Lower Mountain', 4517)]

# the map's key, bowl by bowl; a number on two lines in two ratings (both in its key symbol) is the report's two parts
_KEY = {
    'siberia-bowl': {'2': 'Morning Glory', '3': 'Siberia Ridge', '88': 'Shooting Star', '108': 'Mars', '109': 'Fallout'},
    'timber-bowl': {
        '1': 'Falling Star', '4': 'Big Bang', '5': 'Puff', '6': 'Liftline', '7': 'Heartland', '8': 'Mitchy Chutes',
        '9': 'Milky Way', '10': 'Timber Trail', '11': 'Deep Sea', '12': 'Pillow Talk', '13': "Shakey's Acres",
        '14': 'Highline', '14A': 'Secret Stash', '15': 'Silver Lining', '16': 'Black Cloud', '44': 'Summer Road',
        '97': 'Quite Right', '98': 'Surprize', '100': '100%', '111': 'Hot Chocolate', '107': 'Knot Chutes'},
    'currie-bowl': {
        '17': 'Diamond Back', '18': 'Down Right', '19': 'Currie Powder', '20': 'Trespass Trail', '21': 'Currie Glades',
        '22': 'Gilmar Trail', '23': 'Bootleg Glades', '24': 'Anaconda Glades', '25': 'Gotta Go', '26': 'Alpha Centauri',
        '27': 'Concussion', '28': "Tom's Run", '29': 'Cornice Chute', '30': 'Barracuda', '31': 'Currie Creek',
        '32': 'Stag Leap', '33': 'Sky Dive', '34': 'Decline', '53': 'Cougar Glades', '92': "123's",
        '112': 'Bear Connector'},
    'polar-peak': {
        '113': 'Little Dipper', '114': 'Big Dipper Upper', '115': 'Goldi Locks', '116': 'Spirit Bear', '117': 'Baby Bear',
        '118': 'Mama Bear', '119': 'Papa Bear', '120': 'Grampa Bear', '121': 'Bearly There', '122': 'Polar Lift Line',
        '123': "Trent's", '124': 'Polar Coaster', '125': 'Polar Circus', '126': 'Crusty', '127': 'Bozo',
        '128': 'Side Show Bob', '129': 'Hot Spot', '130': 'Nice Dish', '131': 'Wimp Chutes', '132': 'Wilsons Roll',
        '133': 'Fly Line', '134': 'Up Right'},
    'lizard-bowl': {
        '48': 'Freeway', '49': 'Easter Bowl', '49A': 'Easter East', '49B': 'Window Chute #1', '49C': 'Window Chute #2',
        '50': 'Dancer', '51': 'Cascade', '52': 'Bow', '54': 'Weasel', '55': 'Arrow', '56': 'Sun Up', '57': 'Sunny Side',
        '58': 'Ballet', '59': 'China Wall', '60': 'Bear', '61': 'Bear Ridge', '62': 'Bear Chutes', '63': 'Kodiak',
        '64': 'Lower Bear', '65': 'Cedar Trail', '66': 'Boomerang', '67': 'Boomerang Ridge', '68': 'Deep Space',
        '69': "Linda's Run", '70': 'North Ridge', '71': 'Kangaroo', '72': 'Wallaby', '73': 'View Trail',
        '77': "Buck's Shot", '90': 'Tower 6 Trail', '93': 'Corner Pocket', '94': 'High Saddle', '95': 'Saddle',
        '96': 'Lone Fir', '101': 'Bear Right', '102': 'China Might', '103': 'Bear Cub', '105': 'Lizard Traverse'},
    'cedar-bowl': {
        '74A': "Emily's", '74B': 'Spruce Lee', '75': 'King Fir', '76': 'Cedar Ridge', '78': 'Cruiser', '78A': 'Tuck Out',
        '79': 'Cedar Centre', '79A': 'Cedar Glades', '80': 'Trillium', '80A': 'North Road', '81': 'Blueberry',
        '82': 'Snake Main', '82A': 'Snake Glades', '83': 'Gorbie Bowl', '84': 'Steep & Deep', '85': 'Red Tree',
        '86': "Wally's Follies", '87': 'K.C. Chutes', '89': 'Red Tree Road', '106': 'Alpine Way',
        '106A': 'Cedar High Traverse', '135': 'Queen Fir'},
    'lower-mountain': {
        '35': 'Silver Fox', '36': 'Deer', '37': 'Meadow', '38': 'Deer Trail', '39': 'Bambi', '40': 'Incline',
        '41': 'Incline Trail', '42': 'Downhill', '43': 'Lizard', '45': 'Power Trip', '46': 'Elk', '47': 'Holo Hike',
        '58L': 'Lower Ballet', '91': 'Holiday', '99': 'Giggly Gully', '104': 'Orange Trail', '110': 'Dipsy'},
}
KEY = {n: name for runs in _KEY.values() for n, name in runs.items()}
KEY_IN = {}
for _n, _upper, _lower in (('3', 'diamond', 'square'), ('17', 'diamond', 'square'), ('63', 'diamond', 'circle'), ('67', 'diamond', 'square'),
                           ('69', 'diamond', 'square'), ('70', 'diamond', 'square'), ('79', 'square', 'diamond')):
    KEY_IN[_n, _upper], KEY_IN[_n, _lower] = f'Upper {KEY[_n]}', f'Lower {KEY[_n]}'
_SPLIT = {n for n, _t in KEY_IN}


def name_of(number, symbol):
    return KEY_IN.get((number, symbol)) or KEY[number]


AREA_OF = {name: a for a, runs in _KEY.items() for n, name in runs.items() if n not in _SPLIT}
AREA_OF.update({name_of(n, t): next(a for a, runs in _KEY.items() if n in runs) for n, t in KEY_IN})
NAMES = sorted(AREA_OF)
AS_PRINTED = False

MARK_ON_EACH = True
GLADES = {'Currie Glades', 'Bootleg Glades', 'Anaconda Glades', 'Cougar Glades', 'Snake Glades', 'Cedar Glades'}
NOT_GLADES, PARKS = set(), set()
RATING, DISPLAY, DEFAULT_SYMBOL = {}, {}, {}
_BOX = ("On the Polar Peak inset only in its box of Currie Headwall's gated terrain, whose arrow points at the headwall: "
        'marker at its name in the box')
NO_LINE = {name: f'Number {n} stands on its slope with no line: marker at the number' for n, name in KEY.items()}
NO_LINE.update({KEY[n]: _BOX for n in ('129', '130', '131', '132', '133', '134')})
SYMBOLS = json.load(open(os.path.join(HERE, 'symbols.json')))['symbols']


def is_name(label):
    return label['text'] in AREA_OF


if __name__ == '__main__':
    print(len(NAMES), 'runs; numbers with no symbol on the map:', sorted(set(KEY) - {s[0] for s in SYMBOLS}))
    R = json.load(open(os.path.join(HERE, 'report.json')))['trails']
    rated = {'circle': 'green', 'square': 'blue', 'diamond': 'black', 'double-diamond': 'doubleblack'}
    for name, bowl, rating, n in R:
        n = '74A' if n == '74' else n
        print(f'{n or "-":5}{name:26}{bowl:16}{rating:12}', KEY.get(n), sorted({rated[s[1]] for s in SYMBOLS if s[0] == n}))
