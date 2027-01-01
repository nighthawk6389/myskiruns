"""Mountain High's trail map: two pictures, the East and West Resorts on one painting and the North Resort on another.
names.py is the map read on crops, and prepare.py routes each run's line along the drawn one. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the
rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mountain_high_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('east-west', 'East & West'), ('north', 'North')]
IMAGE = {'east-west': '16310.png', 'north': '16311.png'}
LEFT = 2  # px of rim at each picture's left edge (black, white), cut off the app's image
SCALE = 1

# the three resorts on one ticket, with the height of each as its map of 2017-18 prints it (skimap.org 26156)
AREAS = [('east', 'East Resort', 8200), ('west', 'West Resort', 8000), ('north', 'North Resort', 7800)]
EAST = {'Goldrush', 'Sundance', 'Wildcard', 'Rangers', 'Colt .45', 'Magnum', "Sepps'", 'Stampede', 'Cut Off', 'Route 66', 'Canyon', 'Olympic Bowl',
        'First Tracks', 'Sunset', 'Catalina', 'Boardwalk'}  # the left half of the painting
AREA_OF = {nm: 'north' if panel == 'north' else 'east' if nm in EAST else 'west' for panel, rows in _names.READING.items() for nm, _r, _l in rows}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES, PARKS, NO_LINE = set(), set(), {}
