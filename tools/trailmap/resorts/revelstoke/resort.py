"""Revelstoke's 2026-27 trail map (revelstokemountainresort.com's trail-maps page: one PDF page): two of James
Niehues's paintings under one vector layer, the whole mountain and, framed at the lower left, the North Bowl from its
other side. Runs are 9 pt strokes (the inset's 5) in their colours, the easiest way down cased in yellow, the return
route to the gondola dashed. Every name is text over its run's line (drawn on whole under it), in its colour, its
symbol on the line before the name's first letter; the glades and bowls are black names with no line. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and
the rest from here); prepare.py extracts them."""
import json
import os
import re

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Full map'), ('north-bowl', 'North Bowl')]
# the lifts and stretches the report lists its runs under, with their tops: printed on the map (Sub Peak, Mackenzie
# Outpost, the Revelation Lodge), the Stoke chair's as the resort's Mountain Stats page gives it (2,225 m), Ripper's and
# Stellar's from the ground at their top stations (tools/trailmap/lift_tops.py --dataset srtm30m: 1,959 and 1,773 m; it
# gives the Stoke chair's 2,225 too)
AREAS = [('north-bowl', 'North Bowl', 7677), ('stoke', 'Stoke Chair', 7300), ('ripper', 'Ripper Chair', 6430),
         ('stellar', 'Stellar Chair', 5820), ('revelation-lodge', 'Stoke Base to Revelation Lodge', 5544),
         ('village', 'Revelation Lodge to Village', 2592)]
REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
_LIFT = {'Stoke Chair': 'stoke', 'Stellar Chair': 'stellar', 'Ripper Chair': 'ripper',
         'Stoke Base to Revelation Lodge': 'revelation-lodge', 'Revelation Lodge to Village Base': 'village'}
# the runs the map prints in parts, each under the stretch the report lists it for
PARTS = {'The Last Spike': ('Upper', 'Mid', 'Lower'), 'Pitch Black': ('Upper', 'Mid'),
         'Snow Rodeo': ('Upper', 'Mid', 'Lower'), "Devil's Club": ('Upper', 'Mid', 'Lower')}
_PART = {'stoke': 'Upper', 'revelation-lodge': 'Mid', 'village': 'Lower'}
NOT_RUNS = {'Little Bit'}  # the learners' carpet, printed as a lift
AREA_OF = {}
for _n, _a, _r in REPORT:
    if _n not in NOT_RUNS:
        _a = _LIFT[_a]
        AREA_OF[f'{_n} - {_PART[_a]}' if _n in PARTS else _n] = _a
# what only the map names: the runs its lifts don't groom, the bowls and the glades, by the lift they are skied from
MAP_ONLY = {
    'north-bowl': ['Greely Bowl', 'Gracias Ridge', 'Powder Assault', 'Discipline', 'Mania', 'Drop In', 'Sweet Spot',
                   '3 Bears', 'Unlimited Assets', 'Meet the Neighbours', 'Brake Check', 'Parachute', 'Monkey Bars',
                   'Big Woody', 'Beauty Glades', 'Top 40 Glades', 'Back 40 Glades'],
    'stoke': ['Vertigo Ridge', 'Stay Hungry', 'Pyromania', 'Hysteria', 'Metal Health', 'Separate Reality Bowl',
              'South Bowl', 'Jalapeño', 'SWF', 'Ninja Traverse', "Clyde's Secret Glades", 'Iron Glaiden',
              'Tally-Ho Glades', 'Tasty Glades', 'Stihl Life Glades', 'Terrain Park', 'Gnome Zone'],
    'ripper': ['Gunnarsen Trail', 'Snorkel Glades', 'Powder Monkey Glades', 'Glades of Glory', 'Lower Back Glades',
               'Stop at the Road Glades'],
    'revelation-lodge': ['Kill the Banker', '007', 'Critical Path Glades', 'Conifers of Gnarnia Glades',
                         'Aspen Glades'],
    'village': ['Follow Me'],
}
for _a, _ns in MAP_ONLY.items():
    for _n in _ns:
        AREA_OF.setdefault(_n, _a)
NAMES = sorted(AREA_OF)
AS_PRINTED = False
GLADES = {n for n in NAMES if n.endswith(' Glades')} | {'Iron Glaiden', 'Glades of Glory', 'Separate Reality Bowl',
                                                        'South Bowl', 'Gracias Ridge'}
PARKS = {'Terrain Park', 'Gnome Zone'}
# printed with no symbol: black as their names are, and as OpenStreetMap rates them (Gracias Ridge expert); the Gnome
# Zone's line is green; the terrain park a park's default
RATING = {}
DEFAULT_SYMBOL = {**{g: 'diamond' for g in GLADES}, 'Gracias Ridge': 'double-diamond', 'Kill the Banker': 'diamond',
                  'SWF': 'diamond', 'Greely Bowl': 'diamond', 'Monkey Bars': 'diamond', 'Big Woody': 'diamond',
                  'Denver Dollars': 'diamond', 'Gnome Zone': 'circle', 'Terrain Park': 'square'}
DISPLAY = {}
RENAME = {'BIG WOODY (FROM GREELY BOWL)': 'Big Woody', '“STOP AT THE ROAD” GLADES': 'Stop at the Road Glades'}
JOIN = [('CLYDE’S', 'SECRET', 'GLADES'), ('SEPARATE', 'REALITY', 'BOWL'), ('CRITICAL PATH', 'GLADES'),
        ('STIHL LIFE', 'GLADES'), ('CONIFERS', 'OF GNARNIA', 'GLADES'), ('ASPEN', 'GLADES'), ('MEET THE', 'NEIGHBOURS'),
        ('TERRAIN', 'PARK'), ('GLADES OF', 'GLORY'), ('POWDER MONKEY', 'GLADES'), ('LOWER BACK', 'GLADES'),
        ('BEAUTY', 'GLADES'), ('SNORKEL', 'GLADES'), ('“STOP AT THE', 'ROAD” GLADES')]
DROP = [(t, None) for t in ('SUB PEAK CLIMB', 'LEMMING LINE',  # the ways up on foot
                          'RETURN ROUTE', 'RETURN TO', 'STOKE CHAIR',  # what the dashed lines are, not their names
                          'TO GONDOLA', 'IRON', 'GLAIDEN')]  # (IRON GLAIDEN is there whole too)


def _key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


_KEYS = {_key(n) for n in [*NAMES, *RENAME, *(p for parts in JOIN for p in parts)]}


def is_name(label):
    return _key(label['text']) in _KEYS
