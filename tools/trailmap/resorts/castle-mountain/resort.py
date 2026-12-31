"""Castle Mountain's 2025-26 trail map: two images of two aerial photographs each, a panel per photograph. names.py is the
map read on crops, and prepare.py routes each run's line along the drawn one. Read by tools/trailmap/pdf_resort.py,
panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('castle_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front', 'Front Side'), ('chutes', 'The Chutes'), ('huckleberry', 'Huckleberry'), ('haig', 'Mount Haig')]
# each photograph's image and its box in it (px): the title above and the legend below are left out
PHOTO = {
    'front': ('gravenstafel_2025-26.jpg', (2820, 492, 7200, 2814)),
    'chutes': ('gravenstafel_2025-26.jpg', (0, 492, 2794, 2814)),
    'huckleberry': ('haig_2025-26.jpg', (3288, 492, 7200, 2814)),
    'haig': ('haig_2025-26.jpg', (0, 492, 3262, 2814)),
}
SCALE = 1

# the snow report's spelling (report.json), where the map's is another
ELSEWHERE = {'100 Last Turns': 'Last 100 Turns', 'Chinook Upper': 'Chinook', 'Chinook Lower': 'Lower Chinook',
             'Harkers Highway': "Harker's Highway", 'Rabbit Flats': 'Rabbit Flat', 'Skidaddle Traverse': 'Ski Daddle Traverse'}
# By the zones of the snow report, the chairlifts and The Chutes; their tops in feet, from the resort's 2026 master
# plan (its lift table, Stagecoach Express's section, and for The Chutes the highest run's top, Blazing Saddle's 2,201 m)
AREAS = [('tamarack', 'Tamarack Red Chair', 7405), ('chutes', 'The Chutes', 7221),
         ('stagecoach', 'Stagecoach Express', 6939), ('sundance', 'Sundance Blue Chair', 6122),
         ('huckleberry', 'Huckleberry Chair', 5722), ('green-chair', 'Green Chair', 4764)]
_ZONE = {'Tamarack Red Chair': 'tamarack', 'Chutes Far Chutes': 'chutes', 'Stagecoach Express': 'stagecoach',
         'Sundance Blue Chair': 'sundance', 'Huckleberry Chair': 'huckleberry', 'Green Chair': 'green-chair'}
with open(os.path.join(_here, 'report.json')) as _f:
    _LISTED = {n: _ZONE[z] for n, z, _r in json.load(_f)['trails']}
_READ = [row for rows in _names.READING.values() for row in rows]
AREA_OF = {nm: _LISTED.get(ELSEWHERE.get(nm, nm)) for nm, _r, _l in _READ}
# on the map, not on the report
AREA_OF.update({'Mid-Traverse': 'tamarack', 'Bowl Access': 'tamarack', 'Mustang Glades': 'stagecoach',
                'Stage': 'huckleberry', 'Coach': 'huckleberry'})
assert all(AREA_OF.values()), [nm for nm, a in AREA_OF.items() if not a]
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a run with no line on any photograph has a marker on each that prints it
MARK_DRAWN = True  # the photographs print the runs of the others' slopes too, some without their lines
GLADES = {nm for nm in NAMES if nm.endswith('Glades')}
PARKS = {'Tumbleweed Terrain Park', 'Meadows S/M Park'}
NO_LINE = {nm: 'Its symbol and name on the slope, with no line drawn: marker at the symbol' for nm in NAMES
           if all(_names.is_marker(ln) for n, _r, ls in _READ if n == nm for ln in ls)}
