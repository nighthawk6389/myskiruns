"""Marmot Basin's 2025-26 trail map (skimarmot.com: one flattened 3825 x 3404 JPEG) with the lines of its 2017-18 PDF,
the same artwork, laid on it: prepare.py. A run's number is in its symbol on its line, its name in names.py. Read by
tools/trailmap/pdf_resort.py."""
import importlib.util
import json
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('marmot_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

BOX = (0, 700, 3825, 3404)  # the part of the image kept (px): without the title and the sky above the peaks
CLIP = (0, 0, 3825, 2704)  # its size: the map's units are the image's pixels
SCALE = 1
# the 2017-18 PDF's points on the image (register_pages.py): x = a*X + b*Y + c, y = d*X + e*Y + f
REG = (1.4551463, -0.0000417, 26.2895, 0.0000138, 1.4555231, 649.5637)
SOURCE = ("Marmot Basin trail map 2025-26 (skimarmot.com, JPEG): the 2017-18 PDF's vector lines registered on it, the "
          'redrawn ones routed along its own, tools/trailmap/resorts/marmot-basin/prepare.py; percent of the map image')
GROUPED = True  # every line piece carries its run's name (its number's, names.py)
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its line's and its symbol's, in prepare.py's labels
END_REACH = 0
ALONG = 0

# By the four parts of the run list (report.json), with each one's highest run top in feet: Marmot Peak and Cornice as
# printed, the Paradise Quad's and the Eagle Express's from the ground there (lift_tops.py --dataset srtm30m)
AREAS = [('knob', 'Knob', 8570), ('eagle-ridge', 'Eagle Ridge', 7484), ('upper-mountain', 'Upper Mountain', 7470),
         ('lower-mountain', 'Lower Mountain', 6680)]
_PART = {'Knob Area': 'knob', 'Eagle Ridge Area': 'eagle-ridge', 'Upper Mountain': 'upper-mountain',
         'Lower Mountain': 'lower-mountain'}
with open(os.path.join(_here, 'report.json')) as _f:
    _LISTED = {n: _PART[p] for n, p, _r in json.load(_f)['trails']}
AREA_OF = {n: _LISTED[n] for n in [*_names.RUNS.values(), *_names.PARKS]}
for _n in _names.TWO:  # drawn as two lines in two ratings, one entry in the list
    _nm = _names.RUNS[_n]
    AREA_OF.update({f'Upper {_nm}': AREA_OF[_nm], f'Lower {_nm}': AREA_OF.pop(_nm)})
AREA_OF[_names.WHITE] = 'upper-mountain'
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
# the run list's name, where the map draws one of its runs as two
ELSEWHERE = {f'{part} {_names.RUNS[_n]}': _names.RUNS[_n] for _n in _names.TWO for part in ('Upper', 'Lower')}


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without a part of the mountain: it is not in the run list')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on under their names already
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
GLADES = {n for n in NAMES if n.endswith('Glades')}
PARKS = set(_names.PARKS)
NO_LINE = {}
RATING = {'Basin Run': 'green'}  # green, blue across below the Knob, green: green in the run list
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
