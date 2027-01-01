"""Ski Cooper's trail map: two images, the front of the mountain (the Front Side and Piney Basin) and Tennessee Creek Basin
behind it. names.py is the map read on crops, and prepare.py routes each run's line along the drawn one. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the
rest from here)."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('ski_cooper_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front', 'Front Side & Piney Basin'), ('tennessee', 'Tennessee Creek Basin')]
IMAGE = {'front': 'historic-ski-cooper.jpg', 'tennessee': 'tennessee-creek-basin2.jpg'}
SCALE = 1

# the trail report's spelling (report.json), where the map's is another; it halves Maverick, which the map prints once
ELSEWHERE = {'Upper Last Chance': 'Last Chance', 'Upper Buckeye': 'Buckeye', 'Peek a Boo': 'Peek-A-Boo', "Slade's Run": 'Slades',
             'Getaway': 'Get-A-Way', "Powder 'stache": "Powder 'Stache", 'Maverick': 'Upper Maverick', 'Swan Song': "Swan's Song"}
# The report's three areas. Runs of each start at the summit, 11,757 ft as the map prints it
AREAS = [('front', 'Front Side', 11757), ('piney-basin', 'Piney Basin', 11757), ('tennessee-creek', 'Tennessee Creek Basin', 11757)]
_ID = {label: i for i, label, _ft in AREAS}
with open(os.path.join(_here, 'report.json')) as _f:
    _LISTED = {n: _ID[a] for n, a, _r in json.load(_f)['trails']}
AREA_OF = {nm: _LISTED[ELSEWHERE.get(nm, nm)] for rows in _names.READING.values() for nm, _r, _l in rows}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
GLADES, PARKS, NO_LINE = set(), set(), {}
