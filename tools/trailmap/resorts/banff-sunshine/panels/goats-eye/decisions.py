"""Naming decisions settled on crops, keyed by points in map px (work/banff-sunshine/goats-eye/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((1554, 1797), 'Powerline'),
    ((3043, 1877), 'Tilton Trail'),
    ((2865, 1890), 'Wawa Bowl'),
    ((2227, 1411), "Kid's Play"),
    ((2238, 1538), "Kid's Play"),
    ((3175, 1025), 'TP Main Chutes'),
    ((1703, 1246), 'Afterburner'),
    ((1261, 1438), 'Scapegoat'),
    ((1312, 1654), 'Banff Ave.'),
    ((1545, 748), 'Sky Dive'),
    ((1722, 1048), 'Afterburner'),
    ((2318, 1315), 'Christmas Tree'),
]
UNNAMED = [
    ((1151, 1761), "an unnumbered way from the Goat's Eye lodge down to the Wolverine quad"),
    ((2600, 1310), 'the arrow "To Goat\'s Eye"'),
]
CUTS = [
    ((1612, 857), (1655, 940)),
    ((2600, 1310), (2456, 1291)),
]
TRACED = [
]
