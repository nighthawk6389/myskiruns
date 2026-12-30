"""Mt. Hood Meadows' 2026-27 trail map: skihood.com publishes it as a JPEG (Trail_Map_20x17_2026_27_map_APPROVED,
6000 x 5100 px), the 2025-26 PDF's artwork (VistaMap's) with some twenty lines and a dozen names redrawn a little. The
lines, names and symbols are the 2025-26 PDF's (its second page, everything vectors: the runs 0.69 pt strokes in green,
blue and black, every name printed along its run's line, in a gap of it, in outlined near-black glyphs, one name,
Dallas Bowl, set as text; its symbol on the line by it; the bowls and canyons above the trees a name and a diamond with
no line), registered on the image, the changed ones moved (REDRAWN, MOVED, GONE). Read by
tools/trailmap/pdf_resort.py; prepare.py extracts it."""
import re

SCALE = 3.0  # map px per point of the 2025-26 page
# where the 2025-26 page lies on the 2026-27 image (editions_diff.py: SIFT, 1430 inliers, median residual 0.09 px):
# px = offset + scale * pt, across and down
REG = ((4.159404, 115.4382), (4.159542, 22.4527))
SIZE = (3195, 3677)  # map px: the image from its legend's right edge
CLIP = (290 + 179 / 3, -16 / 3, 290 + 179 / 3 + SIZE[0] / 3, -16 / 3 + SIZE[1] / 3)  # points of the 2025-26 page
SOURCE = ('Mt. Hood Meadows 2025-26 trail map PDF (skihood.com): green, blue and black 0.69 pt strokes, registered on '
          'the 2026-27 map image, tools/trailmap/resorts/mt-hood-meadows/prepare.py; percent of the map image')
SYMBOL_REACH = 12  # pt from a name's first or last letter (or its middle) to its symbol
SYMBOL_CENTRE = True  # the bowls', canyons' and cliffs' names print their symbol under (or over) their middle
END_REACH = 8  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 5  # pt: a name printed beside its line

# the lines the 2026-27 map redrew (checks/redrawn.py measured each old line against the image; read on crops): the
# piece's colour, its old ends, and waypoints along the new line (map px)
REDRAWN = [
    ('green', (462, 1305), (583, 1211), [(489, 1281), (520, 1246), (566, 1216)]),  # My Ty, above its name
    ('green', (432, 1366), (345, 1439), [(453, 1334), (420, 1400), (349, 1435)]),  # ... and below
    ('black', (592, 1210), (562, 1254), [(582, 1211), (553, 1246)]),  # Jigsaw, above its name
    ('black', (546, 1333), (461, 1433), [(538, 1311), (524, 1365), (450, 1434)]),  # ... and below
    ('green', (853, 1349), (387, 1468), [(836, 1354), (700, 1398), (550, 1441), (387, 1468)]),  # Mitchell Creek
    ('green', (805, 1354), (888, 1425), [(868, 1354), (790, 1385), (820, 1412), (888, 1425)]),  # South Canyon's loop
    ('blue', (699, 1400), (698, 1428), [(700, 1403), (700, 1430)]),  # Daisy Bowl, above its name
    ('blue', (731, 1527), (750, 1552), [(725, 1513), (756, 1556)]),  # ... and below
    ('blue', (1140, 898), (682, 1393), [(1140, 898), (1020, 985), (931, 1109), (760, 1270), (678, 1398)]),  # Texas Trails
    ('blue', (1023, 1133), (778, 1352), [(1023, 1133), (833, 1293), (773, 1352)]),  # Boulevard's foot
    ('blue', (1082, 1076), (1383, 822), [(1082, 1076), (1158, 1010), (1170, 985), (1285, 915), (1385, 822)]),  # its top
    ('blue', (1276, 913), (1034, 1264), [(1285, 920), (1291, 985), (1230, 1060), (1184, 1087),
                                            (1139, 1124), (1100, 1172), (1034, 1262)]),  # Gulch, on under its name
    ('blue', (1497, 1515), (1284, 1626), [(1497, 1515), (1345, 1597), (1325, 1618)]),  # Middlefork's foot
    ('black', (2502, 1382), (2505, 1593), [(2502, 1392), (2528, 1465), (2513, 1520), (2513, 1580)]),  # Accordion Bowl
    # Heather Canyon Runout, from its name down to the HRM lot (beside the red uphill route's dots), and the unnamed way
    # out of the trees into it
    ('black', (2443, 2281), (1728, 2991), [(2443, 2279), (2355, 2303), (2195, 2353), (2103, 2399), (2101, 2437),
                                           (2170, 2470), (2192, 2505), (2143, 2620), (2146, 2720), (2187, 2840),
                                           (2090, 2947), (1985, 3014), (1880, 3021), (1770, 3006)]),
    ('black', (2202, 2254), (2098, 2409), [(2253, 2165), (2180, 2242), (2060, 2305), (2013, 2350), (2050, 2407),
                                           (2100, 2436)]),
    # Hinterlands, and the canyon's way down to Heather Canyon Runout's name
    ('black', (2413, 1450), (2578, 2201), [(2432, 1469), (2455, 1525), (2512, 1580), (2508, 1650), (2499, 1712),
                                           (2508, 1768), (2499, 1820), (2575, 1895), (2601, 1930), (2589, 1975),
                                           (2640, 2035), (2578, 2198)]),
]
# the names it moved (measured by matching each name's print of 2025-26 on the image: checks/redrawn.py): the new line
# of its letters, first to last (or how far the whole name moved), and its symbol's old and new place (map px)
# (or the symbol itself, and its place)
MOVED = [
    ('MY TY', [(460, 1326), (477, 1302)], (456, 1316), (484, 1289)),
    ('JIGSAW', [(541, 1303), (548, 1270)], (558, 1270), (551, 1253)),
    ('I HEAR CARS', (15, -13), 'square', (444, 1278)),  # its square, turned in 2025-26, was not read then
    ('GULCH', [(1146, 1118), (1169, 1097)], (1316, 989), (1184, 1087)),
    ('DAISY BOWL', [(703, 1448), (708, 1471), (711, 1483), (721, 1507)], (700, 1442), (700, 1430)),
    ('MARMOT RIDGE', (0, 10), (1391, 1015), (1391, 1025)),
    ('CLARK CANYON', [(2285, 813), (2380, 813)], (2326, 857), (2324, 836)),
    ('HEATHER CANYON', [(1947, 837), (2056, 837)], (1999, 862), (2013, 862)),
    ('PR-VATE RESERVE', [(1870, 1864), (1985, 1864)], (1917, 1905), (1935, 1891)),
    ('DALLAS BOWL', (8, -20), (1656, 737), (1670, 753)),
    ('NASTAR', (-8, -18), None, None),  # misprinted NASTER PARK on the 2026-27 map
    ('PARK', (-9, -17), None, None),
]
# the name it no longer prints, and its symbol's old place
GONE = [('MEMORIAL BOWL', (1961, 1114))]

# the lifts (the app's areas), each with its top: as printed on the map (Cascade Express, Vista Express, Shooting
# Star Express, Mt. Hood Express), else OpenStreetMap's lift line on the USGS's 10 m elevation model
# (tools/trailmap/lift_tops.py; the map prints 5,949', 5,958' and 5,928' at the three tops beside Stadium Express's)
AREAS = [('cascade', 'Cascade Express', 7305), ('vista', 'Vista Express', 6568),
         ('shooting-star', 'Shooting Star Express', 6562), ('mt-hood-express', 'Mt. Hood Express', 6548),
         ('daisy', 'Daisy', 6026), ('heather', 'Heather', 5955), ('stadium', 'Stadium Express', 5931),
         ('hood-river', 'Hood River Express', 5931), ('easy-rider', 'Easy Rider', 5863)]
# each name's lift, read on the map: the lift whose top it is skied from (the gated bowls right of Heather Canyon's
# orange boundary, and Clark Canyon's and the Private Reserve's, with Heather, whose lift brings them back)
_AREAS = {
    'cascade': ['SUPER BOWL', 'DALLAS BOWL', 'TEXAS TRAILS', 'CATACOMBS', 'GULCH', 'ARENA', 'MARMOT RIDGE',
                'SUNBURST', 'ELEVATOR', 'LOWER ELEVATOR', 'OUTER LIMITS', 'BOULEVARD'],
    'vista': ['THE ZOO', 'MITCHELL CREEK', 'VISTA RIDGE', 'I HEAR CARS', 'SUNRISE PARKING RUNOUT', 'MY TY', 'JIGSAW',
              'LUCKY LADY', "NATE'S WAY", "NATE'S OTHER WAY", 'SOUTH CANYON', 'DENTAL FLOSS', 'GINGIVITIS'],
    'easy-rider': ['FIREWEED', 'NASTAR PARK', 'NASTAR HILL', 'SUPERPIPE', 'WALL FLOWER', 'BANKED SLALOM'],
    'daisy': ['DAISY BOWL', 'SPEEDWELL', 'WATERFALL', 'BEAVER TAIL'],
    'mt-hood-express': ['WHOOPEE', '1 BOWL', '1½ BOWL', '2 BOWL', '3 BOWL', '4 BOWL', '5 BOWL', 'RESERVOIR HILL',
                        'CASCADE SKIWAY', 'CHUNKY SWIRLY', 'SHOW OFF', 'RIDGE RUN', 'LOWER FACE', 'BLUE FACE',
                        'WEE BEE GEE BEE', "JACOB'S LADDER", 'POWDER KEG', 'MIDDLEFORK', 'BREEZEWAY',
                        'NORTH CANYON', 'ROACH BOWL', "ERIC'S CORNER"],
    'stadium': ['STADIUM', "RAM'S HEAD", 'TRILLIUM'],
    'hood-river': ['FRIGHT TREES', 'FOREST PARK', 'LADY SLIPPER', 'LADY SLIPPER BOWL', 'LADY FINGER', 'TAMARACK',
                   'KNOT HOLE', 'KINNIKINICK', 'WILLOW', 'WY EAST', 'SKILLIT', 'SKIWAY', 'BREAKAWAY',
                   'LOWER OUTRIGGER', 'OUTRIGGER', 'PIPELINE', 'PICNIC ROCK'],
    'shooting-star': ['INNER LIMITS', 'DISCOVERY RIDGE', 'DISCOVERY', "NETTIE'S RUN", 'MERCURY', '3D', 'O-RING',
                      'ROCK GARDEN', 'TILLICUM', 'VOYAGER', 'GEMINI', 'SHOOTING STAR RIDGE', 'APOLLO', 'COLUMBIA',
                      'TITAN'],
    'heather': ['HEATHER CANYON', 'CLARK CANYON', 'A-ZONE', 'SILVER BOWL', 'GOLD BOWL', 'DIAMOND BOWL',
                'TWILIGHT BOWL', 'PLUTO', 'MOON BOWL', '½ MOON BOWL', 'HIGHLANDS', 'LOWLANDS',
                'HEATHER WOODS', 'SUNRISE BOWL', 'HAMMER BOWL', 'CONAN BOWL', 'HINTERLANDS', 'ACCORDION BOWL',
                'ABSOLUTE MAGNITUDE', "JACK'S WOODS", 'HEATHER CANYON RUNOUT', 'PRIVATE RESERVE', 'ELK CLIFFS',
                'ELK BOWL', 'YODA BOWL', "GOD'S WALL", 'MINI GODS', 'RESCUE HILL', 'S&R CLIFFS', "JD'S",
                'THE CURTAINS', 'FBW', 'ENDOR'],
}
AREA_OF = {n: a for a, ns in _AREAS.items() for n in ns}


def area(c):
    raise ValueError(f'a name at {c} with no lift: give it one in _AREAS')


def is_name(label):
    """The runs' names: all of the near-black glyphs and text in the map (lifts, elevations, buildings and notices
    are in other colours or fonts)."""
    return label.get('font') == 'glyph' or label['text'] == 'DALLAS BOWL'


# names printed in parts, in reading order
JOIN = [("NATE'S", 'OTHER', 'WAY'), ('S&R', 'CLIFFS'), ('THE', 'CURTAINS'), ('BANKED', 'SLALOM'),
        ('NASTAR', 'PARK')]
JOIN_GAP = 10  # pt
TWO_LINE = {' '.join(p) for p in JOIN}
NO_STRETCH = set()
LABEL_LINE = set()
DROP = []
# the glyphs' shapes are read turned any way, so I and the hyphen are one shape, and so are the hyphen and the
# apostrophe: the names they misread
RENAME = {'PR-VATE RESERVE': 'PRIVATE RESERVE', "A'ZONE": 'A-ZONE', "O'RING": 'O-RING',
          "NETTIES'S RUN": "NETTIE'S RUN",
          # two words set close (the reading saw no gap)
          'SHOWOFF': 'SHOW OFF', 'KNOTHOLE': 'KNOT HOLE',
          # printed as two words since 2026-27
          'SUPERBOWL': 'SUPER BOWL'}
KEEP_ID = {'Super Bowl': 'superbowl'}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = {}
DEFAULT_SYMBOL = {}
# the parks (orange on the map: The Zoo, Nastar Park and Forest Park's S/M/L features, the Superpipe, the Banked
# Slalom course)
PARKS = {'THE ZOO', 'NASTAR PARK', 'FOREST PARK', 'SUPERPIPE', 'BANKED SLALOM'}
GLADES = set()
# as the resort spells them (title case would lower these)
DISPLAY = {'NASTAR HILL': 'NASTAR Hill', 'NASTAR PARK': 'NASTAR Park', 'S&R CLIFFS': 'S&R Cliffs', "JD'S": "JD's",
           'FBW': 'FBW', '3D': '3D'}
NO_LINE = {}
