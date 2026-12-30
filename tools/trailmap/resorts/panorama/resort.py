"""Panorama's trail map (panoramaresort.com's map page shows this edition on issuu; the PDF is skimap.org's copy): one
PDF page with two of James Niehues's paintings under one vector layer, the whole mountain and, framed above it, the
Taynton Bowl from its other side. Runs are 1.16 pt strokes (the bowl's 1.24) in their colours, drawn on whole under
their names; every name is text in its run's colour, its symbol before the name's first letter or after its last. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and
the rest from here); prepare.py extracts them."""
import json
import os
import re

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Full map'), ('taynton-bowl', 'Taynton Bowl')]
_ROWS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
# the parts of the mountain the resort's daily snow report lists its runs under, with their tops in feet: Taynton Bowl's
# the Goldie Plateau and the summit's as the map prints them (2,450 and 2,365 m), the others' the top of the lift each is
# skied from (OpenStreetMap's lifts on the SRTM elevation model: lift_tops.py --dataset srtm30m); the Sun Bowl and
# Founder's Ridge are reached from the Champagne Express
AREAS = [('taynton-bowl', 'Taynton Bowl', 8038), ('summit', 'Summit', 7759),
         ('extreme-dream-zone', 'Extreme Dream Zone', 7759), ('champagne', 'Champagne', 7073),
         ('sun-bowl', 'Sun Bowl', 7073), ('founders-ridge', "Founder's Ridge", 7073), ('sunbird', 'Sunbird', 5243),
         ('mile-one', 'Mile One', 5112), ('discovery-zone', 'Discovery Zone', 4426), ('toby', 'Toby', 4183)]
_ID = {name: aid for aid, name, _e in AREAS}
# the map's name of a run: the report's, where the app keeps the map's
ELSEWHERE = {'GetMeDown': 'Getmedown', 'Roller Coaster': 'Rollercoaster', "Trapper's Lynx": 'Trapper’s Lynx',
             'Upper Canadian Way': 'Canadian Way - Upper', 'Lower Canadian Way': 'Canadian Way - Lower',
             'Upper Village Way': 'Village Way - Upper', 'Lower Village Way': 'Village Way - Lower',
             "Upper Schober's Dream": "Schober's Dream - Upper", "Lower Schober's Dream": "Schober's Dream - Lower",
             'Heaven Can Wait': 'Heaven Can Wait - Upper', 'Little Dipper': 'Little Dipper - Upper',
             'Horseshoe Terrain Park': 'Horseshoe'}
# on the report, not on the map
REPORT_ONLY = {'Sidebocks', 'Heaven Can Wait - Lower', 'Little Dipper - Lower', 'Jib Park', 'Stringer Park',
               'Powder Trail Park'}
_AREA = {n: _ID.get(a) for n, a, _r in _ROWS}
AREA_OF = {n: a for n, a in _AREA.items() if n not in REPORT_ONLY and n not in ELSEWHERE.values()}
AREA_OF.update({n: _AREA[r] for n, r in ELSEWHERE.items()})
AREA_OF['Cliff Glades'] = 'mile-one'  # the map's alone: under Hay Fever
NAMES = sorted(AREA_OF)
AS_PRINTED = False
GLADES = {'Alive Glades', 'Cliff Glades', "Schober's Glade", 'Sidewinder Glades'}
PARKS = {'Horseshoe Terrain Park'}
RATING = {}
DEFAULT_SYMBOL = {'Horseshoe Terrain Park': 'circle'}  # a sign with no symbol: green on the report
DISPLAY = {}
RENAME = {}
JOIN = [('CHAMPAGNE', 'SURF'), ('SECRET', 'FOREST'), ('MOOSE', 'TRAIL'), ('CHICKEN’S', 'CHOICE')]


def _key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


# printed twice, in two colours: two runs on the report too (each panel's RENAME_AT)
TWICE = ['SHOWOFF', 'POWDER TRAIL', 'MILLENNIUM', 'SCHOBER’S DREAM']
_KEYS = {_key(n) for n in [*NAMES, *TWICE, *(p for parts in JOIN for p in parts)]}


def is_name(label):
    return _key(label['text']) in _KEYS
