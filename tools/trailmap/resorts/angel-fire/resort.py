"""Angel Fire's 2026-27 trail map, as skimap.org publishes it (view/49280: a 2560 x 1695 px JPEG, James Niehues'
painting; the resort's own site refuses automated visitors), on the lines and names of its November 2024 PDF
(view/30100), the same artwork: each run a 1.5 or 2 pt stroke in its rating's colour, its name in white letters on a
coloured bar along it, all live. Two years' changes read on the image: the lifts Rake's Rider and Angel Express, the
runs beside them, and what the new maps rename. Read by tools/trailmap/pdf_resort.py; prepare.py extracts it.
Everything it writes is in map px (SCALE 1)."""

SIZE = (2560, 1695)
SCALE = 1.0
CLIP = (0, 0, 2560, 1695)
# where the PDF's page (points) lies on the image (register_pages.py: SIFT, 2783 inliers, median residual 0.26 px):
# x = a x + b y + c, y = d x + e y + f
REG = (1.9217003, 0.0004609, 17.4822, 0.0000617, 1.9195345, 17.7951)
SOURCE = ("Angel Fire trail map PDF of November 2024 (skimap.org): green, blue and black 1.5 and 2 pt strokes, registered "
          "on the 2026-27 map image, the redrawn and new ones along its own lines, "
          "tools/trailmap/resorts/angel-fire/prepare.py; percent of the map image")
SYMBOL_REACH = 1
END_REACH = 1
MATCH_ENDS = False  # the names are on their lines, not in gaps of them
ALONG = 5  # px
ALONG_NEAREST = True  # two names side by side (Texas Flats and Headin' Home): each on its own line
ALONG_SHORT = True  # C-4

# the PDF's lines this season's map draws elsewhere or no more: the colour and its two ends (map px)
GONE = [
    ('green', (2306, 1330), (2214, 1413)),  # Tater Tot
    ('green', (2257, 1425), (2386, 1341)),  # Dream Catcher, drawn a little longer
    ('black', (1016, 1002), (1144, 670)),  # Nice Day, moved for Rake's Rider's lift line
    ('black', (938, 985), (1107, 802)),  # Johnny's Run, which starts from it
    ('black', (1144, 668), (1018, 1001)),  # Hell's Bells, its top moved too
    ('blue', (927, 645), (876, 642)),  # Joe's Road: only half of its bar
    ('blue', (1630, 847), (1648, 627)),  # Prospector's upper part, drawn twice
    ('blue', (927, 961), (1000, 778)),  # Lower Minder Binder, two strokes overlapping in a kink
    ('blue', (925, 948), (832, 624)),  # Fat City with Lower Fat City, which ended before Hully Gully
]
# this season's own lines, along the image (map px; a third number: reached straight, the line hidden on the way there
# by a lift, a name or a sign)
NEW = [
    # Fly Home from the Southwest Flyer's top, Headin' Home from the Chile Express's, Ridge Run, Angel Food (filled
    # outlines on the PDF; the last two its Headin' Home and High Road)
    ('green', [(961, 521), (1000, 521), (1085, 524), (1180, 541), (1255, 552), (1310, 549), (1396, 570), (1500, 607),
               (1622, 626), (1829, 690), (1861, 705), (1929, 722), (1942, 728, 1), (1970, 736, 1),
               (2000, 746, 1), (2034, 758, 1), (2046, 762), (2107, 808), (2050, 850), (1965, 937),
               (1964, 954, 1), (1969, 965, 1), (1977, 974, 1), (1986, 982, 1), (1997, 994, 1), (2003, 1001, 1),
               (2050, 1044), (2090, 1081), (2212, 1168), (2250, 1191), (2281, 1206),
               (2343, 1240), (2399, 1284), (2300, 1325), (2230, 1380), (2212, 1400), (2207, 1412), (2208, 1430, 1),
               (2215, 1455), (2247, 1511)]),
    ('green', [(2397, 1329), (2377, 1340), (2267, 1404), (2256, 1426)]),  # Dream Catcher
    ('green', [(1964, 947), (1889, 981, 1)]),  # Crossover: a bar all its length
    ('green', [(1893, 979), (1908, 985, 1), (1928, 990, 1), (1950, 992, 1), (1972, 991, 1), (1993, 989, 1)]),
    # Lower Leon's Lane: a bar all its length, its name on two lines
    ('blue', [(843, 641), (882, 643, 1), (927, 645, 1)]),  # Joe's Road, its bar from Fat City
    ('blue', [(1000, 778, 1), (979, 823, 1), (959, 867, 1), (954, 876, 1), (946, 907, 1), (941, 926, 1),
              (934, 947, 1)]),  # Lower Minder Binder
    # Fat City as on the PDF, and on along Lower Fat City's bar, a little lower this season, to Hully Gully
    ('blue', [(832.5, 624.5, 1), (859.5, 748.2, 1), (873.2, 822.5, 1), (882, 863, 1), (889, 902, 1), (898, 921, 1),
              (909, 939, 1), (922, 955, 1), (934, 966, 1)]),
    ('blue', [(1086, 650), (1097, 659), (1113, 665, 1), (1130, 668, 1), (1146, 669, 1)]),  # The Steeps: a bar
    ('blue', [(2249, 1190), (2246, 1240), (2159, 1387), (2154, 1408, 1)]),  # Exhibition
    ('blue', [(2108, 1160, 1), (2100, 1181, 1), (2097, 1198, 1), (2078, 1238, 1), (2070, 1256, 1)]),  # Kofler's Run
    # Heaven Sent, down the Angel Express from its top: under Crossover's and Middle Bodacious' bars, Bodacious Pitch's
    # name and, at its foot, the lift line
    ('blue', [(1870, 956), (1882, 976), (1888, 986, 1), (1897, 999), (1920, 1036, 1), (1932, 1052), (1985, 1127),
              (1991, 1138), (2013, 1172, 1), (2058, 1238), (2088, 1280), (2106, 1310), (2117, 1330), (2125, 1363, 1),
              (2129, 1372, 1), (2134, 1382, 1), (2137, 1388, 1)]),
    ('black', [(1142, 672, 1), (1138, 694, 1), (1131, 715, 1), (1126, 728, 1), (1106, 790), (1099, 806), (1060, 900),
               (1019, 1001)]),  # Nice Day
    ('black', [(938, 985, 1), (949, 973, 1), (961, 961, 1), (976, 947, 1), (992, 933, 1), (1003, 921, 1), (1011, 910, 1),
               (1019, 895, 1), (1025, 883, 1), (1029, 875, 1), (1036, 864, 1), (1046, 851, 1), (1055, 840, 1),
               (1067, 829, 1), (1082, 818, 1), (1100, 806, 1)]),  # Johnny's Run
    ('black', [(1136, 761), (1135, 772), (1128, 868, 1), (1126, 878)]),  # Turbulence
    # Hell's Bells, under the lift's top, its height and Grouse Blitz's name, and the lift line at its foot
    ('black', [(1147, 671, 1), (1157, 681, 1), (1166, 688, 1), (1174, 696, 1), (1178, 700, 1), (1187, 711, 1),
               (1191, 718, 1), (1195, 729, 1), (1200, 748), (1194, 799), (1170, 851),
               (1099, 931), (1058, 970), (1019, 1001, 1)]),
    ('black', [(1185, 692, 1), (1178, 702, 1), (1170, 714, 1), (1159, 736, 1)]),  # Grouse Blitz: its name across it
    ('black', [(1150, 714, 1), (1155, 739, 1), (1160, 771, 1), (1166, 804, 1)]),  # Hell's Gate: its name across it
    ('black', [(2093, 1162, 1), (2049, 1219, 1)]),  # Deer Glade: a line under its name
]

# the lifts (the app's areas), each with its top as printed on the map (Lift #1's: OpenStreetMap's Dream Catcher on the
# USGS elevation model, tools/trailmap/lift_tops.py)
AREAS = [('southwest-flyer', 'Southwest Flyer', 10680), ('chile-express', 'Chile Express', 10677),
         ('lift-3', 'Lift #3', 10677), ('rakes-rider', "Rake's Rider", 10500),
         ('angel-express', 'Angel Express', 9446), ('lift-1', 'Lift #1', 8748)]
# each name's lift, read on the map: the lift whose top it is skied from
_AREAS = {
    'southwest-flyer': ['C-4', 'Nitro', 'Detonator', 'Baa-Da-Bing', 'Fly Home', 'Flyway', 'Highway', 'Upper El Sol',
                        'El Sol', "Joe's Road", "Shane's Glade", 'Eagle Glade', 'Bear Glade', 'Fat City',
                        'Lower Fat City', 'Fire Escape', 'Heck No', 'Mother Lode', 'Hallelujah', 'Arriba',
                        'Arriba Pitch', 'Baa-Da-Boom', 'La Bajada', 'Lower La Bajada', 'Short Fuse', 'Go Round',
                        'Short Cut', 'Hully Gully', 'Gully Cut-Off', 'Rip Cord'],
    'lift-3': ['Alley', 'Liberation Park'],
    'rakes-rider': ['The Steeps', 'Minder Binder', 'Lower Minder Binder', 'Charisma', 'Hari Kari', 'Lower Hari Kari',
                    'Nice Day', 'Lower Nice Day', "Johnny's Run", 'Turbulence', "Hell's Gate", 'Grouse Blitz',
                    "Hell's Bells", "Angel's Plunge"],
    'chile-express': ['Silver Chute', "Maxwell's Grant", 'Upper Domingo', 'Sluice Box', "Moe's Road", 'Glory Hole',
                      "Headin' Home", 'Free Flight', 'Lower Free Flight', 'I-25', 'Lower I-25', 'Prospector',
                      'Lower Prospector', 'Micks', "Jasper's", "Lower Jasper's", 'Pinky', 'Ring', 'Middle', 'Index',
                      'Thumb', 'Elk Glade', 'Domingo', 'Middle Domingo', 'Lower Domingo', 'Aspen Lane', "Leon's Lane",
                      'Malpais', 'Gusto Grande', 'Bodacious', 'Texas Flats', 'Crossover', "Lower Leon's Lane",
                      'Tank 9'],
    'angel-express': ['Middle Bodacious', 'Lower Bodacious', 'Bodacious Pitch', 'Corkscrew', 'Heaven Sent',
                      'Bominable', "Old Bo'", 'Deer Glade', "Kofler's Run", 'Lucky #7', 'Park Avenue', 'Exhibition',
                      'Ridge Run', 'Angel Food', 'Sweet Street'],
    'lift-1': ['Dream Catcher'],
}
AREA_OF = {n: a for a, ns in _AREAS.items() for n in ns}
NAMES = list(AREA_OF)  # the names as the app shows them (the map prints capitals, the PDF's letters no spaces)


def area(c):
    raise ValueError(f'a name at {c} with no lift: give it one in _AREAS')


def is_name(label):
    return label['font'] == 'bar'


JOIN = [('EAGLE', 'GLADE'), ('BODACIOUS', 'PITCH'), ('LOWER', "LEON'SLANE"), ('LOWER', 'HARIKARI')]
JOIN_GAP = 16  # px
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond'}  # the bar's colour is the rating
NO_STRETCH = set()
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = [((2300, 1214), "HEADIN'HOME", 'Ridge Run')]  # the bar's new name
GONE_NAMES = [('HIGHROAD', (2345, 1314)), ('TATERTOT', (2260, 1369)), ('ELSOL', (935, 700)),
              ("MAXWELL'SGRANT", (1307, 651)), ('SILVERCHUTE', (1268, 677))]
# names new or changed since the PDF, and those it sets otherwise: name, x, y, the bar's colour as a symbol (double
# diamonds are drawn in the bar, before the name)
EXTRA = [
    ('Silver Chute', 1268, 677, 'double-diamond'), ("Maxwell's Grant", 1307, 660, 'double-diamond'),
    ('Turbulence', 1131, 830, 'double-diamond'), ("Hell's Gate", 1159, 752, 'double-diamond'),
    ('Grouse Blitz', 1172, 714, 'diamond'),  # its name on its line, with no bar: the line is black
    ('Upper El Sol', 968, 566, 'diamond'), ('El Sol', 921, 772, 'square'),
    ('The Steeps', 1118, 665, 'square'), ('Heaven Sent', 1957, 1089, 'square'), ('Corkscrew', 1916, 1203, 'square'),
    ("Kofler's Run", 2089, 1210, 'square'), ('Angel Food', 2265, 1352, 'circle'),
    ("Shane's Glade", 884, 684, 'diamond'), ('Bear Glade', 816, 1048, 'diamond'), ('Deer Glade', 2066, 1187, 'diamond'),
    # the freestyle terrain: orange names, no rating
    ('Liberation Park', 1180, 625, 'square'), ('Tank 9', 1770, 674, 'square'), ('Sweet Street', 2157, 1115, 'square'),
]
PARKS = {'Liberation Park', 'Tank 9', 'Sweet Street'}
GLADES = set()
DISPLAY = {}
NO_LINE = {}
