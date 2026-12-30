"""Banff Sunshine's three trail maps (skibanff.com's trail-maps page: a one-page PDF each for Goat's Eye, Lookout and
Mount Standish, the paintings overlapping at their edges): a painting under vectors. Runs are 0.7 to 1.4 pt strokes in
green, blue and black, the easiest ways down 3 pt ones dashed in white; each run's number stands on its line in its
symbol (a circle, a square, one or two diamonds), its name beside it in a box of its colour, both live text. A run
near the edge of one map is on the next map too, under the same number. Read by tools/trailmap/pdf_resort.py, panel by
panel (panels/<panel>/resort.py and decisions.py, which take KEY, AREA_OF and the rest from here); prepare.py extracts
them."""
import json
import os
import re

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('goats-eye', "Goat's Eye"), ('lookout', 'Lookout'), ('standish', 'Standish')]
# the report's mountains, each with the top printed on the map
AREAS = [('goats-eye', "Goat's Eye Mountain", 9200), ('lookout', 'Lookout Mountain', 8954),
         ('standish', 'Mount Standish', 7875)]
_AREA_ID = {name: aid for aid, name, _e in AREAS}

# the runs' numbers, as printed beside their names
KEY = {
    1: 'Banff Ave.', 2: 'Lower Canyon', 3: 'B-Line', 4: 'Juniper', 5: 'Goat Chicken Gully', 6: 'Wolverine',
    7: 'Trappers', 8: 'Bluebell', 9: 'Forget-Me-Not', 10: "Kid's Play", 11: 'Jackrabbit', 12: 'Short & Sweet',
    13: 'Miss Gratz', 14: 'Larch Glade', 15: 'Cottontail', 16: 'The Shoulder', 17: 'Bushwhackers', 18: 'Schoolmarm',
    19: 'Pilgrims', 20: 'Packers', 21: 'Barners', 22: 'TP Main Chutes', 23: 'Little Angel', 24: 'Ecstasy',
    25: 'Big Angel', 26: 'OS Pitch', 27: 'World Cup Downhill', 28: 'Rock Ledges', 29: 'South Divide', 30: 'Red 90',
    31: 'Boundary Bowl', 32: 'North Divide', 33: 'Bye Bye Bowl', 34: 'Green Run', 35: 'Angel Flight',
    36: 'Assiniboine Trail', 37: 'Grizzly', 38: 'Highway One', 39: 'Angel Gully', 40: 'Rock Isle Road',
    41: 'Snowsnake', 42: 'Strawberry Face', 43: "Boutry's Bowl", 44: 'The Dell Valley', 45: 'Showboat',
    46: "Jerry's Run", 47: 'Headwall', 48: 'Laryx', 49: 'Standish Face', 50: "Donkey's Tail", 51: 'Virgins',
    52: 'Big Bunkers', 53: 'Creek Run', 54: 'Little Bunkers', 55: 'Paris Basin', 56: 'The Waterfall', 58: 'Birdcage',
    59: 'Wawa Bowl', 60: 'Tin Can Alley', 61: 'Meadow Park', 62: 'Star Trek', 63: 'South 205', 64: 'Slush Cup',
    65: 'Viking Ridge', 66: 'Cherub', 67: 'Dirty Little Corner', 68: 'Garbage Chutes', 69: 'Cayuse Creek',
    70: "Horto's Revenge", 71: 'Sunshine Coast', 72: 'Wildfire', 73: 'Rolling Thunder', 74: 'Stampeders Way',
    75: "Sergie's Shortcut", 76: 'The Big Woody', 77: 'Scapegoat', 78: 'Afterburner', 79: 'Gladerunner',
    80: 'Freefall', 81: "Hell's Kitchen", 82: 'Cleavage', 83: 'Ewe First', 84: 'Mother-In-Law',
    85: "Goat's Head Soup", 86: 'Wildside', 87: 'Farside', 88: 'Goatchicken Glade', 89: 'Goatsucker Glade',
    90: 'Eagle Creek', 91: 'Delirium Dive', 92: 'Fireweed', 93: 'The Yellowhead', 94: 'Old T-Bar',
    95: 'Prune Pickers Pass', 96: 'Shaken Not Stirred', 97: 'Sidewall', 98: 'Christmas Tree', 99: 'Roller Coaster',
    100: 'SuperModel', 101: 'Upper Canyon', 102: 'Middle Canyon', 103: 'Borderline', 104: 'Think Again',
    105: 'Renegade', 106: 'Stampede', 108: 'Piste Noir', 109: 'Corral Cut-off', 110: 'N. Pocket', 111: 'S. Pocket',
    112: 'Tower 30', 113: 'Strawberry Surprise', 114: 'Tin Can Trees', 116: 'Paris One', 117: 'Paris Two',
    118: 'Tilton Trail', 119: 'Standish', 120: 'Bunkers', 121: 'Yellowhead North', 122: 'Springhill',
    123: 'Powerline', 125: 'Eagle Glades', 126: 'Wolverine Liftline', 127: 'Teepee Town Liftline', 128: 'Raptor',
    130: 'Eagle', 133: 'Sky Dive', 135: 'Fall Line', 136: 'Sasquatch', 137: 'Chicken',
}
KEY_IN = {(24, 'square'): 'Bronze Ecstasy'}  # 24 is printed twice, black above and blue below: the report's Gold and
# Silver Ecstasy (black, no telling which is which on the map: 'Ecstasy', as printed) and its one blue, Bronze
PARKS = {'Springhill Terrain Park', 'Divide Terrain Park', 'Grizzly XL Terrain Park'}
NAMES = sorted({*KEY.values(), *KEY_IN.values(), *PARKS, 'The Wild West'})
AS_PRINTED = False


def _key(t):
    t = t.lower().replace('ﬁ', 'fi').replace('&', 'and')
    return re.sub(r'[^a-z0-9]', '', t)


# the report's spellings of the names the maps print
_REPORT = {'trapperstrail': 'Trappers', 'bushwackers': 'Bushwhackers', 'grizzlyterrainpark': 'Grizzly XL Terrain Park',
           'goldecstasy': 'Ecstasy', 'silverecstasy': 'Ecstasy', 'wildwest': 'The Wild West'}
_BY_KEY = {_key(n): n for n in NAMES}
AREA_OF, REPORT_ONLY = {}, []
for _n, _a, _r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']:
    _m = _REPORT.get(_key(_n)) or _BY_KEY.get(_key(_n))
    if _m:
        AREA_OF.setdefault(_m, _AREA_ID[_a])
    else:
        REPORT_ONLY.append(_n)

MARK_ON_EACH = True  # Delirium Dive's name is on two maps
GLADES = {'Eagle Glades', 'Goatchicken Glade', 'Goatsucker Glade', 'Tin Can Trees'}
NOT_GLADES = {'Larch Glade', 'Gladerunner'}  # cut runs
RATING = {}
DEFAULT_SYMBOL = {'Springhill Terrain Park': 'square', 'Divide Terrain Park': 'diamond',
                  'Grizzly XL Terrain Park': 'double-diamond', 'The Wild West': 'double-diamond',
                  'Delirium Dive': 'double-diamond'}  # (the report's ratings: no symbol
# printed, but for Delirium Dive's two diamonds, whose number is no text)
DISPLAY = {}
RENAME = {'laryx': 'Laryx', 'Coral Cut Off': 'Corral Cut-off', 'Old T Bar': 'Old T-Bar', 'Old T-bar': 'Old T-Bar',
          'Wildﬁre': 'Wildfire', 'THE WILD WEST': 'The Wild West',
          'DELIRIUM DIVE': 'Delirium Dive'}
JOIN = [('Eagle', 'Glades'), ('Corral', 'Cut-off'), ('Rock', 'Ledges'), ('Dirty Little', 'Corner'),
        ('SPRINGHILL', 'TERRAIN PARK'), ('GRIZZLY XL', 'TERRAIN PARK'), ('DIVIDE', 'TERRAIN PARK')]
DROP = []
_KEYS = {_key(n) for n in [*NAMES, *RENAME, *(p for parts in JOIN for p in parts)]}


def is_name(label):
    return _key(label['text']) in _KEYS


if __name__ == '__main__':
    print('no area:', sorted(set(NAMES) - set(AREA_OF)), '\nin the report only:', REPORT_ONLY)
