"""Naming decisions for the main panel, settled on crops, keyed by points in map px (work/heavenly/main/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on under another line: cut it nearest the
         second and drop the part beyond
GAPS     [(NAME, (x, y))]: a gap in that trail's line, by its middle, that the map leaves open

A line running on out of a label's end is that run's; an arrow ends a run's line where it leads into the next run
(Upper Von Schmidt's ends in an arrow at Lower Von Schmidt's circle, Upper California Trail's at the lower one's
square). A run this edition divides into an upper and a lower part changes at the crossing between their labels: the
Nevada Trail's (Mineshaft, Comstock), a lift's foot (Olympic Downhill), or at the lower label's square (Ridge Run).
"""
CHECKED = [
    # Skyline Trail's start, from the Sky Express top west to its label (an arrow into it)
    ((2489, 531), 'Skyline trail'),
    ((1569, 778), 'Skyline trail'),
    # the canyons: Canyonland Right from the fork at the Canyon Express top, Ridge Run going on along the ridge
    ((3055, 905), 'Canyonland Right'),
    ((3144, 1296), 'Ridge Run Lower'),
    # High Five's line forks above the Sky Deck, one branch to each lift's foot (OpenStreetMap's High Five ends at the
    # Canyon Express foot); Double Down's line from Ridge Way's end down to its label, Ridge Way's own running on from
    # its name to the Sky Chute slow zone (last season's map drew it with no name)
    ((2941, 1767), 'High Five'),
    ((3035, 1600), 'Double Down'),
    ((3121, 1648), 'Ridge Way'),
    # Sky Chute 2: the green arrow from the slow zone to its circle at the Sky Deck
    ((3061, 1958), 'Sky Chute 2'),
    # the two lines meeting at Mombo's square, from the slow zone and from above; Lower Mombo's from its label's end to
    # Mombo's, coming down from the right to Mombo's second label
    ((3358, 1673), 'Mombo'),
    ((3650, 1862), 'Mombo Lower'),
    ((3691, 1953), 'Mombo'),
    # Upper California Trail from the Dipper Express top to its square, on from its name to an arrow at the lower
    # one's square; the lower one's end splits into two arrows into the Sky Deck
    ((1840, 1240), 'California Trail Upper'),
    ((2250, 1700), 'California Trail Upper'),
    ((2634, 1860), 'California Trail Lower'),
    ((2660, 1875), 'California Trail Lower'),
    # Comet: from California Trail (an arrow into the lift's top; last season's map named it Sand Dunes, which this one
    # and the trail report no longer list) down to its label
    ((1705, 1320), 'Comet'),
    ((1747, 1465), 'Comet'),
    # Milky Way past the Mott Canyon lift, down to Nevada Trail
    ((940, 1575), 'Milky Way'),
    # Big Dipper's line from its lower square down to Upper Dipper Return's, Lower Dipper Return's line leaving it
    # (OpenStreetMap: Big Dipper runs on past where the Dipper Returns leave it); Nova's line from Big Dipper's
    ((979, 1703), 'Big Dipper'),
    ((1210, 1515), 'Nova'),
    # Nevada Trail: from its upper square down past the Galaxy lift's top to the Comet lift's foot, where its dashed
    # line starts; Perimeter leaving it above the Galaxy lift, and running on below its own square
    ((921, 1725), 'Nevada Trail'),
    ((968, 1939), 'Nevada Trail'),
    ((859, 1925), 'Perimeter'),
    ((298, 2404), 'Perimeter'),
    # Galaxy: from the Galaxy lift's top to its first label, between its labels, and on to the lift's foot; Outlaw's
    # line ends at Galaxy's second square
    ((950, 2040), 'Galaxy'),
    ((606, 2345), 'Galaxy'),
    ((380, 2575), 'Galaxy'),
    ((415, 2420), 'Outlaw'),
    # Mineshaft and Comstock below Nevada Trail: the lower parts, down to the Galaxy lift's foot
    ((586, 2385), 'Mineshaft Lower'),
    ((583, 2562), 'Comstock Lower'),
    ((760, 2399), 'Comstock Upper'),
    # Bonanza's line from Von Schmidt west past Silver Spur's label into Bonanza's, its stub on to Comet's line
    # (OpenStreetMap: Bonanza runs from Von Schmidt down to Comet)
    ((1751, 1929), 'Bonanza'),
    # Pepi's line from the Stagecoach Express top to its square (OpenStreetMap: from there to the Comet lift's foot);
    # Crossover's line below its lower square, forking to the North Bowl Express top and down towards the Olympic Express
    ((1185, 2197), "Pepi's"),
    ((1437, 2172), 'Crossover'),
    # Upper Von Schmidt: from the Olympic Express top into its name, and from its square round the hairpin (its slow
    # zone) to an arrow at the lower one's circle; Lower Von Schmidt on from its name to the Tamarack Express, green,
    # then blue to an arrow at California Trail's square (OpenStreetMap: Von Schmidt runs from the Olympic Express top
    # past Bonanza's start and Easy Street's to California Trail)
    ((1949, 1903), 'Von Schmidt Upper'),
    ((1712, 1807), 'Von Schmidt Upper'),
    ((2105, 1806), 'Von Schmidt Lower'),
    ((2210, 1786), 'Von Schmidt Lower'),
    # Silver Spur from Easy Street's circle (the top of the Big Easy lift) down to Upper Von Schmidt's name
    # (OpenStreetMap: from Easy Street's start to Bonanza)
    ((1877, 1845), 'Silver Spur'),
    # Olympic Downhill: from the Olympic Express top down towards its upper name, on from its upper square to the
    # Olympic Express's foot, where the lower part starts (CUTS), and below the lower square to the Stagecoach base
    ((1964, 1953), 'Olympic Down Hill Upper'),
    ((1482, 2352), 'Olympic Down Hill Upper'),
    ((1270, 2513), 'Olympic Down Hill Lower'),
    ((936, 2815), 'Olympic Down Hill Lower'),
]
UNNAMED = [
    ((1255, 987), "arrows from the Dipper Express top west to Milky Way and Skyline Trail, with no name (nor has "
                  "OpenStreetMap's way there)"),
    ((1360, 970), "the first of those arrows"),
    ((2997, 2069), "a green arrow from the Sky Deck lodge into Maggie's slow zone, with no name"),
]
CUTS = [
    # Nevada Trail's line and Perimeter's, where Perimeter leaves it
    ((921, 1725), (902, 1798)),
    # Ridge Run at its lower part's square
    ((3214, 952), (3214, 952)),
    # Lower Mombo's line and Mombo's, where they meet
    ((3650, 1862), (3732, 1885)),
    # Olympic Downhill at the Olympic Express's foot
    ((1482, 2352), (1350, 2462)),
]
TRACED = [
    # Powderbowl Run's cut, along its name printed down it, from its square
    ('Powderbowl Run', [(3472, 1564), (3479, 1602), (3484, 1654), (3489, 1705), (3494, 1750)]),
    # Upper North Bowl's name, printed on two lines down its cut from its square
    ('North Bowl Upper', [(1305, 2268), (1315, 2306), (1328, 2345), (1341, 2383), (1354, 2428)]),
    # names printed on two lines over their own line, between the two parts drawn
    ('California Trail Upper', [(2039, 1329), (2075, 1385), (2110, 1440), (2150, 1505), (2179, 1552)]),
    ('California Trail Lower', [(2329, 1795), (2400, 1806), (2490, 1822), (2578, 1829)]),
    ('Von Schmidt Upper', [(1940, 1901), (1885, 1908), (1835, 1908), (1790, 1893), (1753, 1872), (1736, 1859)]),
    ('Von Schmidt Lower', [(1874, 1774), (1905, 1784), (1960, 1797), (2020, 1808), (2065, 1817)]),
    ('Olympic Down Hill Upper', [(1967, 1973), (1905, 2030), (1830, 2105), (1755, 2172), (1716, 2187), (1697, 2200)]),
    ('Olympic Down Hill Lower', [(1213, 2541), (1130, 2566), (1050, 2592), (985, 2617), (971, 2620)]),
    ('Comstock Upper', [(777, 2387), (820, 2352), (862, 2318), (904, 2288)]),
]
TRIMS = []
GAPS = [
    # Silver Spur crosses Upper Von Schmidt under that run's name: its line ends at the name's top, its own name starts
    # past the square
    ('Silver Spur', (1796, 1877)),
    # Lower California Trail's two arrows into the Sky Deck end side by side
    ('California Trail Lower', (2776, 1902)),
]
