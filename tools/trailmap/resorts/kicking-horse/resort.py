"""Kicking Horse's 2026-27 trail map (kickinghorseresort.com's resort-map page: one PDF page, the folded map): James
Niehues's painting of the mountain under vectors at the right, eight photographs of its ridges with their chutes drawn
on at the left, a key of numbers between them. Runs are strokes in green, light blue and black with no name on them:
each carries its number in its symbol (a circle, a square, one or two diamonds), the easiest way down is cased wider
and dotted. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take
KEY, AREA_OF and the rest from here); prepare.py extracts them."""
import json
import os

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Full map'), ('ridges', 'Ridges & Chutes')]
# the map's bowls (the report's three, and the two it doesn't list) and the report's Lower Mountain, each with its top:
# printed on the map (Terminator Peak, Blue Heaven, Ozone), but Middle Ridge's highest chute and the Pioneer chair's top,
# from the ground there (OpenStreetMap's, on SRTM: tools/trailmap/lift_tops.py --dataset srtm30m)
AREAS = [('super-bowl', 'Super Bowl', 7900), ('bowl-over', 'Bowl Over', 7900), ('crystal-bowl', 'Crystal Bowl', 8033),
         ('feuz-bowl', 'Feuz Bowl', 8218), ('rudis-bowl', "Rudi's Bowl", 7602), ('lower-mountain', 'Lower Mountain', 5958)]
_AREA_ID = {name: aid for aid, name, _e in AREAS}

# the runs' numbers: the map's key, spelled as the grooming report has them (Crow Foot, Goldrush and Sliver Lining there)
KEY = {
    0: 'Grouse', 1: 'Jelly Bean', 2: 'Gentle Ben', 3: 'Crowfoot', 4: 'Beaver Tail', 5: 'Snow Goose', 6: 'Mummery',
    7: 'White Tail', 8: 'Got Your Goat', 10: "It's A Ten", 11: 'Nose Dive', 12: 'Big Ben', 14: 'Lynx',
    15: 'Buffalo Jump', 16: 'Stellar Jay', 17: 'Wiley Coyote', 19: 'Porcupine', 20: 'Pioneer', 22: 'Bail Out',
    23: 'Race Place', 24: 'Terminator', 25: 'Double Header', 26: 'Kickback', 27: 'Liberty', 28: 'Knee Deep',
    29: 'Blow Down', 30: 'Show Off', 31: 'Bubbly', 32: 'Euphoria', 33: 'Sluiceway', 34: 'Flying Dutchman',
    35: 'Think Twice', 36: 'Northern Lights', 37: 'Cloud Nine', 38: 'My Blue Heaven', 39: 'Silver Lining',
    40: "Big Ol' Bear", 41: 'Downshift', 42: 'Milly Goat Traverse', 43: 'Blaster', 44: 'Briggs Brag', 45: 'Tail Spin',
    46: 'Lone Ranger', 47: 'Huckleberry', 48: 'Gold Rush', 49: 'Local Motion', 50: 'Jubilee', 51: 'Tie One On',
    52: 'Boxcar', 53: 'Whistle Blower', 54: 'Derail', 55: 'Highball', 56: 'Dorchester', 57: 'Spurline',
    58: 'Main Line', 59: 'All Aboard', 60: 'Iron Horse', 61: 'Kettle Creek', 62: 'Craigellachie',
    63: 'Tunnel Vision', 64: 'Golden Spike', 65: 'Epiphany', 66: 'Xanadu', 67: 'Valhalla', 68: 'Amen', 69: 'Nirvana',
    70: 'Pearly Gates', 71: 'Hallelujah', 72: 'Redemption', 73: 'Shangri-La', 74: 'Eden', 75: 'High Horse',
    76: 'Wild Horse', 77: 'Outlaw', 78: 'Side Saddle', 79: 'Branded', 80: 'Cattle Prod', 81: "Horse's Mouth",
    82: 'Horse Fly', 83: 'Horse Play', 84: 'Prairie Oyster', 85: 'Mustang Sally', 86: 'Wildfire', 87: 'Stampede',
    88: 'One Trick Pony', 89: 'Trigger', 90: 'Saddle Sore', 91: 'Stallion', 92: 'Bareback', 93: 'Glory', 94: 'Truth',
    95: 'Dare', 96: 'Consequence', 97: 'Little Ben', 98: 'Prosperity', 99: 'Certainty', 100: 'Bear Chute',
    101: 'Last Chance', 102: 'Two Trick Pony', 103: 'Horseshoe', 104: 'Gallop', 105: 'Horse Chute', 106: 'Gift Horse',
    107: 'Feuz Ski-Out', 108: "Lessor's Leap", 109: 'Golden Delicious', 110: 'Double Digits', 111: 'Punter',
    112: 'Rip The World', 113: "'Stache", 114: 'Winterland', 115: 'Showcase Showdown', 116: 'Interception', 117: '7:1',
    118: 'Double Dutch', 119: 'Carpe Diem', 120: 'End Zone', 121: 'Crazy Legs', 122: 'Wild Card', 123: 'Evil Empire',
    124: '3rd Down', 125: 'Unnecessary Roughness', 126: 'Home Run', 127: 'West Side',
    128: 'Redemption Ridge Traverse', 129: "McFadden's Way",
}
# the numbers the key stops short of, named nowhere (OpenStreetMap has 139 to 144 by number too): their ridge as the
# map's zones and photographs title it, and the number
KEY.update({n: f'CPR South {n}' for n in range(130, 136)})
KEY.update({n: f'Ozone {n}' for n in range(136, 139)})
KEY.update({n: f'Middle Ridge {n}' for n in range(139, 145)})
KEY[145] = 'Run 145'
# a number printed on two lines in two ratings is two runs, as the report has them in parts
KEY_IN = {(9, 'diamond'): 'Wapiti Upper', (9, 'square'): 'Wapiti Lower',
          (13, 'diamond'): 'Wolverine Upper', (13, 'circle'): 'Wolverine Lower',
          (18, 'square'): 'Grizzly Paw Upper', (18, 'diamond'): 'Grizzly Paw Lower',
          (21, 'square'): 'Kicking Horse Upper', (21, 'diamond'): 'Kicking Horse Lower'}
NUMBER = {**{n: k for k, n in KEY.items()}, **{n: k for (k, _t), n in KEY_IN.items()}}
NAMES = sorted(NUMBER)
AS_PRINTED = False

REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
_BY_NUMBER = {int(num): _AREA_ID[a] for _n, a, _r, num in REPORT if int(num) < 130}  # (its 130 and 131, Granter's
# Glade and Samsquanch on the lower mountain, are not the map's)
for _lo, _hi, _a in ((109, 125, 'super-bowl'), (130, 135, 'bowl-over'), (136, 138, 'feuz-bowl'), (139, 144, 'rudis-bowl'),
                     (145, 145, 'lower-mountain')):
    _BY_NUMBER.update({n: _a for n in range(_lo, _hi + 1)})
AREA_OF = {n: _BY_NUMBER[k] for n, k in NUMBER.items()}

MARK_ON_EACH = True
# printed as one group, a diamond over "65-74" in the gladed area west of Redemption Ridge, with no line: markers there
GROUP = [KEY[n] for n in range(65, 75)]
GLADES, NOT_GLADES, PARKS = set(GROUP), set(), set()
RATING, DISPLAY = {}, {}
DEFAULT_SYMBOL = {n: 'diamond' for n in GROUP}
_KEYS = set(NAMES)


def is_name(label):
    return label['text'] in _KEYS


if __name__ == '__main__':
    print(len(NAMES), 'names; in the report only:', [r for r in REPORT if int(r[3]) >= 130 or (int(r[3]) not in KEY
          and not any(k == int(r[3]) for k, _t in KEY_IN))])
