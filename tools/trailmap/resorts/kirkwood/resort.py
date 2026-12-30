"""Kirkwood's 2025-26 winter trail map, the PDF the resort's trail-map page links in the 2026-27 season: James Niehues's
painting with the names, symbols and lifts as vectors over it, and no lines for the runs. prepare.py extracts it; read
by tools/trailmap/pdf_resort.py."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from slopes import OPEN, SLOPES  # noqa: E402

CLIP = (0, 0, 2016, 781)  # pt: the map, without the legend and the valley map under it
SCALE = 2.5  # map px per pt
EXCLUDE = [(0, 781, 2016, 1296), (0, 650, 560, 781)]  # pt: what is under the map, and the notice over its corner
# the 2022-23 PDF's painting at a quarter of its size (OLD_QUARTER px) on this one's (2100 x 939 px), registered with
# tools/trailmap/register_pages.py --ref (4338 inliers, median 0.15 px)
OLD_QUARTER = (2122, 830)
OLD_AFFINE = (0.9607048, 0.0000282, -0.0443, 0.0000062, 0.9596106, 135.8412)
SOURCE = ('Kirkwood 2025-26 winter trail map PDF: the middles of the slopes painted with no line, '
          'tools/trailmap/resorts/kirkwood/prepare.py; percent of the map image')
GROUPED = True  # every line piece carries its run's name (prepare.py)
SYMBOL_REACH = 17  # pt from a name's first or last character to its symbol
END_REACH = 12  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 5  # pt: a name printed beside its line

# the terrain page (report.json: feed_trails.py): [name, area, rating]
_ROWS = json.load(open(os.path.join(HERE, 'report.json')))['trails']
# its names, but the map's own where the two spell one differently
_PRINTED = {'Bogies Slide': "Bogie's Slide", 'Boylemaker': 'Boylermaker', 'Home Run to Timber Creek': 'Home Run',
            "Hide N' Seek": 'Hide and Seek', "Hole N' Wall": "Hole 'n' Wall", "Free 'N' Easy": "Free 'n' Easy",
            "Up N' Over": "Up 'n' Over", "Jane's Juant": "Jane's Jaunt", 'Sisters Chute': "The Sisters' Chute",
            'False Peak': 'False Peak Chute', 'Happiness is': 'Happiness Is'}
# on the page, not on the map as runs: two peaks (printed with their heights) and the cross-country trails
NOT_RUNS = {'Thimble Peak', 'Glove Rock'}
_RUNS = [(_PRINTED.get(n, n), a, r) for n, a, r in _ROWS if n not in NOT_RUNS and a != 'Cross Country Center']
_RUNS += [('Corner Chute', 'Frontside', 'DoubleBlack')]  # on the map alone
# on the map alone too: Bandit Park, on an orange pill (SMART STYLE) with no rating, in Free 'n' Easy (blue)
_RUNS += [('Bandit Park', 'Timber Creek', 'Blue')]
NAMES = sorted(n for n, _a, _r in _RUNS)
AS_PRINTED = False
AREAS = [('frontside', 'Frontside', 9446), ('backside', 'Backside', 9455), ('timber-creek', 'Timber Creek', 8282),
         ('bowls', 'Bowls', 9400)]
AREA_OF = {n: a.lower().replace(' ', '-') for n, a, _r in _RUNS}
RATING = {n: {'Green': 'circle', 'Blue': 'square', 'Black': 'diamond', 'DoubleBlack': 'double-diamond'}[r]
          for n, _a, r in _RUNS}
GLADES = set()
PARKS = {'Bandit Park'}


def area(c):
    raise ValueError(f'a name at {c} that the terrain page does not list: DROP it or RENAME it')


# names printed in parts: on two lines, bent, or the bowls' in large bold letters (Wagon Wheel's W is not read)
JOIN = [('UPPER', "DEVIL'S DRAW"), ('WAGON', 'TRAIL'), ('SNOWSNAKE', 'GULLY'), ('BANDIT', 'PARK'),
        ('agon', 'heel', 'Bowl'), ('Sentinel', 'Bowl'), ('Palisades', 'Bowl'), ('Reuter', 'Bowl'),
        ("Devil's", 'Corral'), ("Norm's", 'Nose')]
JOIN_GAP = 30  # pt: the bold letters, and the W not read
RENAME = {'THEWALL': 'The Wall', 'agon heel Bowl': 'Wagon Wheel Bowl'}
DROP = [('THE WALL', None), ('SNoWKIRK', None),  # the lifts' own labels
        ('agon', (223, 351))]  # Covered Wagon Peak


def _key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


# the page's other text: lifts, lodges, peaks and heights, notes, the cross-country trails
_KEYS = {_key(n) for n in [*NAMES, *RENAME, *(p for parts in JOIN for p in parts)]}


def is_name(label):
    return _key(label['text']) in _KEYS


EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = [((112, 533), 'Covered Wagon')]  # above the middle of its upright name
DISPLAY = {}
DEFAULT_SYMBOL = {}
_LEADER = 'Named on the map by a leader line to a spot on the slope, with no line drawn: marker at its name'
_BOWL = 'A bowl, or a name across an open slope, with no line drawn: marker at its name'
NO_LINE = {'Gold Rush': 'A kids\' adventure zone in the trees, with no line drawn: marker at its name',
           'Trench of Terror': _LEADER, 'Ditch of Doom': _LEADER,
           'Bandit Park': "A terrain park in Free 'n' Easy, with no line of its own: marker at its name",
           **{n: _BOWL for n in ('Wagon Wheel Bowl', 'Sentinel Bowl', 'Palisades Bowl', 'Reuter Bowl', "Devil's Corral",
                                 "Norm's Nose", 'Covered Wagon', "Upper Devil's Draw", 'The Wave')}}
_TRACED = {n for n, _p in SLOPES + OPEN}
NO_STRETCH = _TRACED | set(NO_LINE)
# runs on open slopes and the chutes under the ridge: the stretch along the name, printed down the run
LABEL_LINE = set(NAMES) - NO_STRETCH
COLOR_SYMBOL = {}
# the lifts' ends (base, top; map px), for osm_overlay.py
LIFT_ENDS = {'Sunrise (4)': ((603, 1207), (1029, 387)), 'Iron Horse': ((607, 1315), (1125, 1035)),
             'Vista': ((1173, 1045), (1085, 885)), 'Caples Crest': ((1645, 1167), (1209, 1079)),
             'Snowkirk': ((2160, 1427), (1582, 985)), 'The Reut': ((2202, 1382), (1839, 767)),
             'The Wall': ((2232, 1370), (1725, 398)), 'Solitude': ((2418, 1322), (2469, 687)),
             'Cornice Express': ((2470, 1322), (2707, 425)), 'TC Express': ((3225, 1397), (2887, 928)),
             'Bunny': ((3288, 1397), (3633, 1075))}
