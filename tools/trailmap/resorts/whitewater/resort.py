"""Whitewater's 2026-27 trail map: one image of three photographs (Raven, Summit, Glory) and a second one of the Short Side, a panel per
photograph. lines.py finds the drawn lines, names.py is the reading, prepare.py joins them. Read by tools/trailmap/pdf_resort.py, panel
by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('whitewater_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('raven', 'Raven'), ('summit', 'Summit'), ('glory', 'Glory'), ('short-side', 'Short Side')]
# each picture's size in units of lines.UNIT px, and the px per unit it is shown at
SHOWN = {'raven': (1200, 675, 2), 'summit': (1200, 675, 2), 'glory': (1200, 675, 2), 'short-side': (1085, 833, 2)}
SCALE = 2

# The three sides of the mountain, as the map and the resort's status page have them; tops in feet, the resort's own
# (whitewatermountainresort.com/faq/: the tops of the Raven, Summit and Glory chairs)
AREAS = [('raven', 'Raven', 6768), ('summit', 'Summit', 6568), ('glory', 'Glory', 6571)]
_SIDE = {'raven': 'raven', 'summit': 'summit', 'glory': 'glory', 'short-side': 'glory'}
AREA_OF = {}
for _p, _rows in _names.READING.items():
    for _nm, _r, _l in _rows:
        AREA_OF.setdefault(_nm, _SIDE[_p])
AREA_OF['Backside Ski Out'] = 'glory'  # on the Summit picture too; the status page has it under Glory
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
DISPLAY = {'Yankee Girl (blue)': 'Yankee Girl'}  # listed twice, green and blue
GLADES = {nm for nm in NAMES if nm.endswith((' Glades', ' Trees'))}
PARKS = set()
_READ = [row for rows in _names.READING.values() for row in rows]
NO_LINE = {nm: 'Its name on the slope, with no line drawn: marker at its symbol, or above its name' for nm in NAMES
           if all(_names.is_marker(ln) for n, _r, ls in _READ if n == nm for ln in ls)}
