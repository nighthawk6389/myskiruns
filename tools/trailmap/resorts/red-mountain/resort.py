"""RED Mountain Resort's 2024-25 trail map, a flattened PDF of three paintings: the whole resort from the front, and
its insets A and B, Granite Mountain's south side (Paradise) and its north side. names.py is the map read on crops, and
prepare.py routes each run's line along the drawn one. Read by tools/trailmap/pdf_resort.py, panel by panel
(panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('red_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front', 'Front Side'), ('south', 'Granite South & Paradise'), ('north', 'Granite North')]
XREF = {'front': 8, 'south': 10, 'north': 11}  # each painting in the PDF (9 is the overview, 12 and up the title)
SCALE = 1

# OpenStreetMap's name where it is another (check_lines.py)
ELSEWHERE = {'Indian Flats': 'Huckleberry Flats', 'High Spirit': 'High Spirits', 'Schultz Trees': 'Schulz Trees'}
# By mountain, its top as the map prints it. Granite's runs below Paradise Chair and those below Topping Creek's have
# their lift's own top (feet), from OpenStreetMap's line on the 30 m SRTM (lift_tops.py).
AREAS = [('granite', 'Granite Mountain', 6807), ('kirkup', 'Mount Kirkup', 6772), ('grey', 'Grey Mountain', 6719),
         ('paradise', 'Paradise', 6512), ('red', 'Red Mountain', 5219), ('topping-creek', 'Topping Creek', 5108)]
_RUNS = {
    'red': ["Sally's Alley", "Dale's Trail", 'Hole in the Wall', 'War Eagle', "Poochie's Trees", 'War Eagle Trees', 'Red Towers',
            'The Cliff', 'Steilhang', 'Lower War Eagle', 'Face of Red', 'Back Trail', 'T-Bar Slope'],
    'paradise': ['Boardwalk', 'Silver Sheep', 'Mini Bowls', 'Southern Comfort', 'Ruby Monday', 'Ruby Tuesday', 'Maggies Farm',
                 'Gambler', 'Gambler Towers', 'Inagadadavida', 'Upper Belle', 'Southern Belle', 'Vaseline Alley', 'Buckeye',
                 'Sourdough Alley', 'Ledges Traverse'],
    'grey': ['Long May You Run', 'Schulz Trees', 'Toba Trees', "Cory's Run", 'EZ Ryder', 'Juiced', 'Little Bones', "Chipotle's",
             'Corduroy', 'Taz', 'Topping Street', 'The Chute Show', 'Unknown Legend', 'Get Up Stand Up'],
    'kirkup': ['Dr. Feel Good', 'Free as a Bird', 'Search and Destroy'],
    'topping-creek': ['Golden Dawn', 'Topping Towers', 'Faceplant', 'Madhouse', "Ardis' Way", 'Crackerjack', 'Surprise',
                      'Topping Traverse'],
}
_READ = [row for rows in _names.READING.values() for row in rows]
AREA_OF = {nm: 'granite' for nm, _r, _l in _READ}
assert not {nm for runs in _RUNS.values() for nm in runs} - AREA_OF.keys()
AREA_OF.update({nm: a for a, runs in _RUNS.items() for nm in runs})
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # Coolers' name is on two paintings
MARK_DRAWN = True  # the front prints Jumbo and Beer Belly, whose lines are on the insets, and the south side Shoulder
GLADES = {nm for nm in NAMES if nm.endswith('Trees')}
PARKS = set()
NO_LINE = {nm: 'Its symbol and name on the slope, with no line drawn: marker at the symbol' for nm, _r, ls in _READ
           if all(map(_names.is_marker, ls))}
