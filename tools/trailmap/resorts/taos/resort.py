"""Taos Ski Valley's 2026-27 trail map, one web JPEG of two paintings: the whole mountain, and below it the ridges
above the lifts (Kachina Peak, Highline Ridge and West Basin Ridge) seen larger. names.py is the map read on crops, and
prepare.py routes each run's line along the drawn one. Read by tools/trailmap/pdf_resort.py, panel by panel
(panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('taos_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Whole Mountain'), ('ridges', 'Kachina Peak & Ridges')]
BOX = {'main': (391, 0, 1744, 1015), 'ridges': (0, 1022, 1744, 1463)}  # each painting's px in the image
SCALE = 1

_ROWS = json.load(open(os.path.join(_here, 'report.json')))['trails']  # the resort's trail list: [name, no area, rating]
# where it a run otherwise than the map
ELSEWHERE = {
    'K1': 'Kachina 1', 'K2': 'Kachina 2', 'K3': 'Kachina 3', 'Zdarsky': 'Fifth Chute Zdarsky', 'Niños Heroes': 'Ninos Heroes',
    'Lone Star Skills Park': 'Lone Star', 'Ruby Gully': 'Rubezahl Gully', 'White Feather': 'Whitefeather',
    'White Feather Gully': 'Whitefeather Gully', 'Winkelried': 'Winkelreid',
}
# The resort lists no areas: the peak and the ridges by the hike each run starts from, the rest by the lift it is skied
# from. Tops in feet: Kachina Peak's as the map prints it; a ridge's own highest point and a lift's top from
# OpenStreetMap's lines on the USGS elevation model (lift_tops.py, and its ground() along the ridges' lines).
AREAS = [('kachina-peak', 'Kachina Peak', 12481), ('highline-ridge', 'Highline Ridge', 12033),
         ('west-basin-ridge', 'West Basin Ridge', 11960), ('lift-2', 'Lift 2', 11817), ('lift-7', 'Lift 7', 11517),
         ('lift-4', 'Lift 4', 11410), ('lift-8', 'Lift 8', 11262), ('lift-1', 'Lift 1', 11123)]
_RUNS = {
    'kachina-peak': ['Main Street', 'K1', 'K2', 'K3', 'K4', 'K5'],
    'highline-ridge': ['Highline Ridge', 'Cabin Chute', 'Lift Shack Chute', 'Twin Trees Chute', 'Tresckow', 'Corner Chute',
                       'Two Bucks', 'Billy Sol', 'Niños Heroes', 'Juarez', 'Hidalgo'],
    'west-basin-ridge': ['West Basin Ridge', 'West Blitz Trees', 'Spitfire', 'Oster', 'Fabian', 'Stauffenberg', 'Zdarsky',
                         'St. Bernard', 'Thunderbird', 'High Somewhere', 'Meatball', 'Wonder Bowl', 'Muse Bowl', 'Wild West Glade'],
    'lift-4': ['Easy Trip', 'Japanese Flag', 'Shalako', 'Showoff', 'Hunziker Bowl', 'Dollar Slot', 'High Noon', 'Staub',
               'El Funko', 'Upper Patton', 'Middle Patton', 'Lower Patton', 'Baby Bear', 'Mama Bear', 'Papa Bear', 'Ruby Gully',
               'Cache Stash', 'Street Car', 'Ponsse Scheme', 'Winkelried'],
    'lift-7': ['Honeysuckle', 'Upper Totemoff', 'Lower Totemoff', "Maxie's", "Moe's", "Bob's Run", 'Ash Pond', 'Walkyries Glade',
               'Walkyries Chute', 'Sir Arnold Lunn', 'Lorelei', 'Lorelei Trees', 'Lone Star Skills Park'],
    'lift-2': ['Bambi', 'Upper Powderhorn', 'Upper Castor', 'Castor', 'Pollux', 'Winston', 'Reforma', 'Blitz', 'West Basin',
               "Jess's Run", "Pierre's Run", 'Werner Chute', 'Zagava', 'High Five'],
    'lift-8': ['Lower Stauffenberg', 'Mucho Gusto', 'Firlefanz', 'Poco Gusto', 'Bonanza', 'Tell Trees', 'Tell Glade',
               'White Feather Gully', 'Bambi Glade', 'Powderhorn', 'Powderhorn Bowl', 'Powderhorn Gully'],
    'lift-1': ["Al's Run", 'Porcupine', "Rhoda's", 'Inferno', 'Lower Inferno', "Spencer's Bowl", 'Snakedance', 'Showdown',
               'Edelweiss', 'Edelweiss Glade', 'Wayne Abbey', "Etch's", "Jean's Glade", 'Psycho Path', 'White Feather',
               'North American', 'Longhorn', "Ernie's Run", "Dadou's", 'Rubezahl', "Pioneer Beginner's Area"],
}
AREA_OF = {nm: a for a, runs in _RUNS.items() for nm in runs}
_READ = [row for rows in _names.READING.values() for row in rows]
assert set(AREA_OF) == {nm for nm, _r, _l in _READ} and sum(map(len, _RUNS.values())) == len(AREA_OF)
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES = {nm for nm in NAMES if 'Glade' in nm or 'Trees' in nm} - {'Twin Trees Chute'} | {"Etch's"}
PARKS = {'Lone Star Skills Park', 'Bambi Glade'}
NO_LINE = {"Etch's": 'Its name by a black diamond on the slope, with no line drawn: marker at the symbol'}
