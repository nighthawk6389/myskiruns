"""Bear Valley's 2025-26 trail map, a flattened PDF: one JPEG of two paintings, the mountain and the side that drops to Bear
Valley Village. names.py is the map read on crops, and prepare.py routes each run's line along the drawn one. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and
the rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('bear_valley_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('mountain', 'Mountain'), ('village', 'Village Side')]
CUT = {'mountain': (90, 91, 2213, 1349), 'village': (2302, 90, 3510, 1073)}  # each painting on the PDF's picture, px
SCALE = 1

# The status page's name where it is another (report.json; reports/compare.py)
ELSEWHERE = {'Porridge Bowl': 'Porrige Bowl', 'Red Baron': 'Red Barron', 'Goat Trails': "Goat's Trail", 'Sea Hunt': 'Sea of Hunt'}
# OpenStreetMap's name -> the map's, where it is another (check_lines.py)
OSM_NAMES = {'Porrige Bowl': 'Porridge Bowl', 'Red Barron': 'Red Baron', 'Sea of Hunt': 'Sea Hunt', "Murry's Meadow": "Maury's Meadow",
             'Lift Line': 'Lift Line Mokelumne'}
# By the map's own bowls and sides, and the lift on the front. Tops, in feet, as the map prints them (Koala Top, Bear Top);
# Cub's and Grizzly Bowl's are Super Cub's and Grizzly's, the USGS elevation model at OpenStreetMap's tops (lift_tops.py).
AREAS = [('mokelumne', 'Mokelumne', 8495), ('koala', 'Koala', 8278), ('cub', 'Cub & Super Cub', 8016), ('backside', 'Backside', 8495),
         ('grizzly-bowl', 'Grizzly Bowl', 7886), ('dardanelles', 'Dardanelles Vista Bowl', 8495), ('sunrise-bowl', 'Sunrise Bowl', 8278),
         ('village', 'Village Side', 8495)]
_RUNS = {
    'koala': ["Bono's Alley", 'Water Tank', 'Hog Back', 'Lonely Pine', 'Lift Line Koala', 'Sugar', 'Feather Duster', "Kyle's"],
    'cub': ['NASTAR', 'Rodeo', 'Ego Alley', 'Enchanted Forest', 'Cub Meadow', 'Triangle', "Mikey's Meadow", 'Kodiak Park', 'Forest Park',
            'Cub Park'],
    'mokelumne': ["Tuck's Traverse", "Hank's", 'Cornice', 'Porridge Bowl', 'Spring Gap Road', 'Australia St', 'Groovy Gully', 'Cliff Run',
                  'Lift Line Mokelumne', 'Yellow Submarine', 'Monte Wolfe', 'National', 'Mokelumne', 'Mokelumne West', 'Lodge Run'],
    'backside': ['West World', 'Big John', 'Shady Grove', 'Grouse Connection', 'Satisfaction', 'Pace Setter', 'Goldilocks', 'Bear Boogie',
                 'Burgess Bridge', 'Pipeline', 'Corral Ridge', 'Oopla', 'Blue Jay Way', "Tigger's", 'Kohoutek Gully', 'Spyglass'],
    'dardanelles': ["Bruc's Run", 'Applebonkers West', 'Applebonkers East', 'West Finger', 'Single Tree Slot', 'Sea Hunt', 'Outer Space',
                    'Mayan Ruins'],
    'sunrise-bowl': ['Sea of Holes', 'School House Ridge', "Schimke's", 'Sunrise', 'East Ridge', "Patty's Way", "Greg's Way"],
    'village': ['Home Run', 'Lunch Run', 'Wild Wild West', 'Inner Space'],
}
_READ = [row for rows in _names.READING.values() for row in rows]
AREA_OF = {nm: 'grizzly-bowl' for nm, _r, _l in _READ}
assert not {nm for runs in _RUNS.values() for nm in runs} - AREA_OF.keys()
AREA_OF.update({nm: a for a, runs in _RUNS.items() for nm in runs})
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a panel that only names a run gets its marker
GLADES = set()
PARKS = {'Kodiak Park', 'Forest Park', 'Cub Park'}
NO_LINE = {'Inner Space': 'A name in the trees between Lunch Run and Home Run, with no line drawn: marker at the name',
           **{nm: "A terrain park: its orange pill and name in an oval, with no line drawn: marker at the pill" for nm in PARKS}}
