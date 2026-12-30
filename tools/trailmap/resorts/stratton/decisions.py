"""Naming decisions for Stratton, settled on crops, keyed by points in map px (work/stratton/map.png), so they survive
a re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py stratton add` records new ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map draws)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on along another trail's line: cut it nearest
         the second and keep the part the first point is on
"""
CHECKED = [
    ((270, 1177), 'Lower Kidderbrook'), ((331, 1132), 'Lower Kidderbrook'),  # on up from its label to the uphill route
    ((30, 1631), 'Lower Kidderbrook'), ((113, 1934), 'Lower Kidderbrook'),  # from its circle down the boundary to the base
    ((927, 864), 'Free Fall'),  # below its double diamond, down to Churchill Downs
    ((1189, 697), 'Bear Down'),  # below its double diamond, down past Shooter to Churchill Downs (OpenStreetMap's Bear
    # Down too): Free Fall Gully, named in the trees beside it, is a glade with no line
    ((1288, 928), 'Way Home'),  # from its square to its name
    ((3422, 1057), 'Lower West Meadow'),  # from its name down through the family zone to Drifter Link's
    ((1843, 1310), 'Grizzly Access'),  # from its name down across Runaway to Lad's Legacy's
    ((1907, 448), 'Big D'),  # its line beside its name, from The Chute down to Upper Tamarack's diamond
    ((3490, 1054), 'Lower Wanderer'), ((3561, 1282), 'Lower Wanderer'),  # either side of where it leaves the map
    # from its circle by 91 Extension's top down to where its line goes on west: OpenStreetMap's 91 and Solstice Way
    ((1100, 1878), '91'),
]
UNNAMED = [
    # the boxes' and names' leaders (black 1 pt strokes)
    ((1962, 157), "Summit Deck's leader"), ((2120, 187), "Hubert Haus's leader"), ((3071, 526), "the Family Zone's leader"),
    ((387, 863), "the boundary note's leader"), ((2324, 183), "Mike's Cut Through's leader (no line drawn for it)"),
    # lines the 2020-21 export draws that this season's map does not (its parks redrawn; Beeline and Betwixt now a
    # park's pill and a name, Spillway's and Yodeler's tops drawn again some 10 px off: TRACED)
    ((2427, 1176), 'no longer drawn'), ((2452, 1262), 'no longer drawn'), ((2592, 1438), 'no longer drawn'),
    ((2308, 1176), 'no longer drawn'), ((2452, 1754), 'no longer drawn'), ((2613, 1872), 'no longer drawn'), ((2146, 1225), 'drawn again elsewhere'), ((2244, 1334), 'drawn again elsewhere'),
    ((2256, 1730), 'a link with no name, from Lower Tamarack into the learning zone'),
    ((2340, 1132), "a lone dash by Tink's Link's name, all this season keeps of a line to the old Beeline"),
]
# Lower Wanderer's line runs off the image's right edge and back (the 2020-21 page is wider than this season's
# painting): cut where it comes back, and the part beyond the edge trimmed away (TRIMS); the overlay's two parts are
# joined along the edge
CUTS = [((3604, 1182), (3577, 1273)),
        ((1100, 1878), (939, 2008))]  # 91 above, Solstice Way below
# lines this season's map draws where the 2020-21 export has none, read on crops of this season's image
# (tools/trailmap/trace_ink.py along the line's colour)
TRACED = [
    ('Lower Slalom Glade', [(2949, 842), (2960, 850), (2974, 863), (2985, 877), (3033, 918), (3050, 935), (3085, 972),
                            (3096, 987), (3115, 1020), (3121, 1041)]),  # through its symbol and its name
    ('Suntanner', [(2179, 1170), (2222, 1186), (2258, 1205), (2294, 1227), (2314, 1240), (2358, 1288), (2387, 1320),
                   (2416, 1351), (2436, 1374)]),  # from the Mid Mountain Lodge to its square
    ('Suntanner', [(2537, 1476), (2564, 1510), (2608, 1557), (2667, 1620), (2712, 1668), (2726, 1688), (2765, 1735),
                   (2806, 1787), (2821, 1810)]),  # on from its name between the two lifts to the base
    ('Spillway', [(2121, 1206), (2177, 1265), (2190, 1280)]),  # from the lodge to its square
    ('Yodeler', [(2190, 1280), (2200, 1288), (2239, 1323), (2280, 1361), (2297, 1374)]),  # on to its square
    ('Shortcut Big Ben', [(1533, 1130), (1506, 1160), (1491, 1177)]),  # from Shortcut Gentle Ben's name to its own
    ('Shortcut Big Ben', [(1408, 1390), (1399, 1419), (1383, 1450), (1375, 1470), (1362, 1502), (1353, 1537),
                          (1352, 1612), (1343, 1617)]),  # from its square down to Tree Top Way's top
    ('Village Walk', [(2565, 1857), (2582, 1865), (2600, 1878), (2624, 1901)]),  # on past its name
    ('Tyrolienne', [(2555, 1721), (2609, 1762), (2658, 1800), (2671, 1813), (2685, 1825), (2740, 1875)]),  # from its circle, along its name to the base
]
TRIMS = [((3490, 1054), (3581, 1133))]  # Lower Wanderer: the part beyond the map's right edge
