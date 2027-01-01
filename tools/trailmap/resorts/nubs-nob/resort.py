"""Nub's Nob's trail maps: the front side and the south side with Pintail Peak, a panel each, of December 2026. names.py is the
maps read on crops: the runs are painted slopes with no line, so each run's line is the middle of its slope, read there. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the
rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('nubs_nob_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front', 'Front Side'), ('south', 'South Side')]
SIZE = {'front': (1666, 1085), 'south': (1750, 873)}  # the app's px
SCALE = 1

# The parts of the mountain on the resort's conditions page (https://www.nubsnob.com/conditions-new/: report.json).
# Tops, in feet: the ground at OpenStreetMap's tops of their highest lifts (lift_tops.py); the maps print none
AREAS = [('north', "Nub's North (The Front)", 1326), ('south', "Nub's Nob South", 1320), ('pintail', 'Pintail Peak', 1208)]
_LISTED = {  # the page's runs, spelled as the maps print them (ELSEWHERE has its own names)
    'north': ['Fun Bowl', 'Easy Mile', 'The Ridge', 'Cat Track', 'Smokey', 'Scarface', 'Chute', 'Twilight Zone', 'Powerline Glade', 'Sno Pro',
              'Big Time', 'Terrain Park', 'JB Arena', 'Dories Bowl', 'Revelry', 'Birch Run', 'Smooth Sailing', 'Valley', 'Arena Glades'],
    'south': ['Ramblewood', 'Pleasant View', 'Bayview', 'Bayview Glade', 'Southern Comfort', 'S.C. Glade', 'Southwest Passage', 'The Big 4-0',
              "Gator's Alley", 'Bark Biter', 'EZ4U', 'Dogleg', 'Foo-Foo Land', 'Foo Land', 'Brownie', 'Tower Glades', 'Panda Land'],
    'pintail': ['Outback Jack', 'One Moore', 'Borderline', 'Hot Flash', 'Whitefish', 'Chips', 'Blue Line', 'Goose Bumps', 'Duck Soup', 'Home Run',
                'Pintail Glade', 'Outback Jack Glade'],
}
_UNLISTED = {'north': ['Terrain Garden']}  # on the front map alone
AREA_OF = {nm: a for runs in (_LISTED, _UNLISTED) for a, nms in runs.items() for nm in nms}
_READ = {nm for rows in _names.READING.values() for nm, _r, _l in rows}
assert AREA_OF.keys() == _READ, AREA_OF.keys() ^ _READ
ELSEWHERE = {'Cat Track': 'CatTrack', 'Powerline Glade': 'Powerline Glades 1&2', 'Terrain Park': 'Terrain Parks',
             'Arena Glades': 'Arena Glades 1&2', 'Pleasant View': 'Pleasantview', 'S.C. Glade': 'Southern Comfort Glade',
             'Foo-Foo Land': 'Foo Foo Land', 'Tower Glades': 'Tower Glades 1, 2, 3, 4'}  # the page's names (reports/compare.py)
# OpenStreetMap's name -> the map's, where it is another (check_lines.py)
OSM_NAMES = {'Powerline Glades': 'Powerline Glade', 'Race Arena': 'JB Arena', 'Jane O. Trail': 'One Moore',
             'Outback Jack Glades': 'Outback Jack Glade'}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a panel that only names a run gets its marker
GLADES = {'Powerline Glade', 'Arena Glades', 'S.C. Glade', 'Bayview Glade', 'Tower Glades', 'Pintail Glade', 'Outback Jack Glade'}
PARKS = {'Terrain Park'}
NO_LINE = dict.fromkeys(['Powerline Glade', 'Arena Glades', 'Tower Glades', 'Pintail Glade'],
                        'a stand of open trees with a name in it, no strip of its own')
