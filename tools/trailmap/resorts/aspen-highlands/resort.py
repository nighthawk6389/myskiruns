"""Aspen Highlands' 2026-27 trail map (aspensnowmass.com, its trail-map page: one Illustrator page, "layered"): the
whole mountain, and two insets drawn from in front, Highland Bowl and Olympic Bowl. Trail lines are vectors over a
painting: blue and black strokes, the expert runs a yellow line with a thin black edge, and the least difficult way
down a line of blue dots; names are white text on a pill in the run's colour, set on the run's line. Drawn like Aspen
Mountain's. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which
take NAMES, AREA_OF and the rest from here); prepare.py extracts them."""
import json
import os

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Whole mountain'), ('highland-bowl', 'Highland Bowl'), ('olympic-bowl', 'Olympic Bowl')]
# the trail report's areas, each with its top in feet: the printed heights of Highland Peak (Highland Bowl) and Loge
# Peak (the four areas that start there); the others' from the ground at the top of their lift, or for the Lower
# Mountain of its highest run (OpenStreetMap's, tools/trailmap/lift_tops.py)
AREAS = [('highland-bowl', 'Highland Bowl', 12392), ('temerity', 'Temerity', 11675),
         ('steeplechase', 'Steeplechase', 11675), ('olympic-bowl', 'Olympic Bowl', 11675),
         ('upper-mountain', 'Upper Mountain', 11675), ('mid-mountain', 'Mid Mountain', 10008),
         ('thunderbowl', 'Thunderbowl', 9540), ('lower-mountain', 'Lower Mountain', 9022)]
_AREA_ID = {name: aid for aid, name, _ft in AREAS} | {'Olympic Side': 'olympic-bowl'}

# the resort's trail report (report.json: its grooming feed, every trail with its area and rating); its uphill routes
# are no runs
REPORT = [t for t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
          if t[1] != 'Uphill Routes']
# the map's own names where the report spells a run another way: {the map's: the report's} (reports/compare.py)
ELSEWHERE = {'Hines-Sight': 'Hines Sight', "Steep 'n Deep": 'Steep & Deep', 'Mosh Pit': 'Moshpit',
             'Aces & Eights': 'Ace\'s & 8"s', 'Why Knot': 'Why Not', 'No Name': 'No Name Bowl',
             "Bob's Glade": "Bob's Glades", 'Sepparator': 'Sepperator', 'Sherwood Forest': 'Sherwood Forrest',
             "Troyer's Trail": "Troyer's", "Scarlett's Run": "Scarlett's", 'Jerome': 'Jerome Park'}
_OWN = {r: m for m, r in ELSEWHERE.items()}
NAMES = sorted({_OWN.get(n, n) for n, _a, _r in REPORT})
AS_PRINTED = True  # names are shown as NAMES spells them
AREA_OF = {_OWN.get(n, n): _AREA_ID[a] for n, a, _r in REPORT}
# the names the map prints and the report doesn't list
AREA_OF.update({'Grand Traverse': 'steeplechase', 'P-Chutes Road': 'lower-mountain'})


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


def is_name(label):
    return True  # prepare.py keeps the names (white text on a blue or black pill) only


# the rating is the pill's colour (prepare.py: a black name on a yellow line, or by a pair of diamonds, is "expert");
# the map has no green runs
COLOR_SYMBOL = {'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
# two names drawn as one text object, each on its own pill (prepare.py splits them before it reads the pills)
SPLIT = {'P-CHUTES ROAD P-CHUTES': ['P-CHUTES ROAD', 'P-CHUTES'],
         'LOG JAM GULLY ST. MORITZ': ['LOG JAM GULLY', 'ST. MORITZ']}
# as the report writes out what the map abbreviates; the rest NAMES spells by their letters
RENAME = {'RIVERSIDE DR.': 'Riverside Drive', 'GRAND TRAVERSE': 'Grand Traverse', 'P-CHUTES ROAD': 'P-Chutes Road',
          'HEATHER- BEDLAM': 'Heatherbedlam'}  # (the hyphen is the line break's)
# double black, though the pill is black as every black run's: the run's own line is an expert one and the pill stands
# beside it (Lady Luck, South Castle, Golden Horn Woods, P-Chutes), or a pair of diamonds is under the pill (Canopy
# Cruiser, Moment Chutes); North Fork and Jug's Hill have neither line nor symbol: the report's rating
RATING = {n: 'double-diamond' for n in ('Lady Luck', 'South Castle', 'Golden Horn Woods', 'P-Chutes', 'Canopy Cruiser',
                                        'Moment Chutes', 'North Fork', "Jug's Hill")}
RATING['P-Chutes Road'] = 'diamond'  # a road, its pill black; the diamonds and the EX mark near it are other runs'
DISPLAY = {}
GLADES = set()
PARKS = set()
# the lifts' ends on the whole mountain's map (px), base first: tools/trailmap/osm_overlay.py lays OpenStreetMap's runs
# over it (ASPEN_HIGHLANDS_WORK=work/aspen-highlands/main, its osm.json there), the check on which run a line is
LIFT_ENDS = {'Loge Peak': ((859, 1546), (777, 724)), 'Cloud Nine': ((1127, 1631), (949, 1104)),
             'Exhibition': ((1317, 2982), (940, 1524)), 'Thunderbowl': ((1271, 2993), (914, 2095)),
             'Deep Temerity': ((167, 1358), (743, 724))}
