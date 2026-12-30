"""Naming decisions settled on crops, keyed by points in map px (work/big-white/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
# "OSM": OpenStreetMap's runs as a network, which runs each one starts from, meets and ends at (osm_check.py topo)
CHECKED = [
    # Blue Ribbon starts on Kalina's Rainbow and passes Talon's Grip's top; Moonlight Run leaves it, goes round, meets
    # it again and runs on to the chair (OSM)
    ((1149, 391), 'Blue Ribbon'), ((252, 694), 'Moonlight Run'),
    ((874, 488), 'Blue Ribbon'), ((742, 123), 'Moonlight Run'),
    # Black Magic leaves Black Jack at their fork (OSM)
    ((1450, 536), 'Black Jack'), ((800, 795), 'Black Magic'),
    # Powder Easy Out ends on Rocket Easy Out, which starts at the Snow Ghost Express's top and runs on past the
    # T-Bar's base to Highway 33 (OSM: Easy Out)
    ((2393, 884), 'Rocket Easy Out'), ((2598, 993), 'Rocket Easy Out'), ((2745, 1098), 'Rocket Easy Out'),
    ((2220, 778), 'Powder Easy Out'),
    # Village Way's branch to the Powder Chair's base (OSM: its own end)
    ((1611, 1277), 'Village Way'),
    # Serwa's, Sleepy Hollow and Meadowlark share 45 px: Serwa's goes on through it (OSM)
    ((2205, 1150), 'Sleepy Hollow'), ((2151, 1423), "Serwa's"), ((1930, 1476), 'Meadowlark'),
    # Speculation goes on from Upper Distributor, from its own square on
    ((2470, 1124), 'Upper Distributor'), ((2962, 1485), 'Speculation'),
    # Perfection starts on Exhibition, crosses the Ridge Rocket Express and takes Distributor's line on (OSM)
    ((2543, 1383), 'Perfection'), ((2740, 1720), 'Perfection'), ((2716, 1180), 'Distributor'),
    # Highway 33 goes on past Easy Street to the Bullet Express, where Woodpecker, Freeway and Shortcut leave it (OSM)
    ((3190, 1511), 'Highway 33'), ((3380, 1720), 'Woodpecker'),
    # Whoop Dee Doo starts on Hummingbird (OSM)
    ((3150, 2139), 'Whoop Dee Doo'),
    # the arrow under Home Run's name points at the line from the Black Forest Express's top
    ((3143, 840), 'Home Run'),
    # Sun Run starts at the Bullet Express's top too (the night skiing's yellow follows it)
    ((2729, 670), 'Sun Run'),
]
UNNAMED = [
    ((3000, 2204), 'a link from Whoop Dee Doo to the foot of Perfection, with no name on the map or in OpenStreetMap'),
]
CUTS = [
    ((742, 123), (1082, 384)),   # the ring of Moonlight Run and Blue Ribbon, at its top (it is read from its foot)
    ((1450, 536), (1267, 655)),  # Black Jack, Black Magic
    ((2220, 778), (2422, 885)),  # Powder Easy Out, Rocket Easy Out
    ((2205, 1150), (2170, 1411)),  # Sleepy Hollow, Serwa's
    ((1930, 1476), (2133, 1435)),  # Serwa's, Meadowlark
    ((2962, 1485), (2549, 1241)),  # Upper Distributor, Speculation
    ((2740, 1720), (2641, 1466)),  # Distributor, Perfection
    ((3190, 1511), (3323, 1562)),  # Highway 33, Woodpecker
    ((3000, 2204), (3101, 2162)),  # Whoop Dee Doo, the link
]
TRACED = []
