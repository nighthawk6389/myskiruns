"""The Summit at Snoqualmie's 2026-27 trail maps: four flat JPEGs of six paintings, one for each of its ski areas and the insets of two.
names.py is the maps read on crops, and prepare.py makes each run's line: along the drawn one, or down the middle of its slope where the
map only names it. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES,
AREA_OF and the rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('snoqualmie_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('west', 'Summit West'), ('central', 'Summit Central'), ('east', 'Summit East'), ('hidden-valley', 'Hidden Valley'),
          ('alpental', 'Alpental Frontside'), ('edelweiss', 'Edelweiss Bowl')]
# each painting: the map it is on (regen.sh) and where, px, inside its frame
CUT = {'west': ('west', (37, 134, 2663, 1183)), 'central': ('central', (37, 134, 2663, 1183)), 'east': ('east', (37, 134, 2022, 1318)),
       'hidden-valley': ('east', (1801, 106, 2664, 657)), 'alpental': ('alpental', (1019, 39, 2662, 1188)),
       'edelweiss': ('alpental', (39, 39, 984, 1002))}
SCALE = 1

# The resort's list of runs has these names (report.json; reports/compare.py)
ELSEWHERE = {'Adrenalin': 'Adrenaline', 'Free Fall': 'Freefall', 'Hogwild': 'Hog Wild', "Racer's Row": 'Racers Row', 'Silver Fir': 'Silver Fir -Lower',
             'Upper Internationale': 'Upper International', 'Lower Internationale': 'Lower International', 'Outback': 'Upper Outback',
             'Wildside': 'Upper Wildside', 'Pigs in Space': 'Pigs In Space', 'Upper Crossover to Central': 'West to Central Upper',
             'Lower Crossover to Central': 'West to Central Lower'}
# OpenStreetMap's name -> the map's, where it is another (check_lines.py)
OSM_NAMES = {'Chickamin': 'Chikamin', 'Freefall': 'Free Fall', "Sarrah's Run": "Sarrah's", 'Saint Bernard': 'St. Bernard', 'Schlucht': 'Schluct',
             'West to Central Upper Crossover': 'Upper Crossover to Central', 'West to Central Lower Crossover': 'Lower Crossover to Central',
             'Central to West Upper Crossover': 'Central to West Upper', 'East Crossover': 'Central to East', 'Lower Crossover': 'East to Central'}
# The resort's four ski areas. Tops, in feet, as the maps print them: by the Pacific Crest's and the Central Express's tops, Mt. Hyak, and
# Alpental's Top Station
AREAS = [('west', 'Summit West', 3765), ('central', 'Summit Central', 3865), ('east', 'Summit East', 3745), ('alpental', 'Alpental', 5420)]
_PANEL_AREA = {'hidden-valley': 'east', 'edelweiss': 'alpental'}
AREA_OF = {}
for _p in ('central', 'west', 'east', 'hidden-valley', 'alpental', 'edelweiss'):
    for _row in _names.READING[_p]:
        AREA_OF.setdefault(_row[0], _PANEL_AREA.get(_p, _p))
# named on Central's panel too, West's by the resort's list; Central to West Upper is one of Central's there, Mountaineers too
AREA_OF.update({nm: 'west' for nm in ('Wildside', 'Thunderbird', 'Upper Crossover to Central', 'Lower Crossover to Central')})
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a panel that only names a run gets its marker
GLADES = set()
PARKS = {'Central Park', 'Greenhorn Acres'}
NO_LINE = {}
