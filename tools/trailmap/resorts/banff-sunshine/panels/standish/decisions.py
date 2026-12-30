"""Naming decisions settled on crops, keyed by points in map px (work/banff-sunshine/standish/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((1163, 745), 'Standish'),
    ((1227, 740), 'Standish'),
    ((758, 1331), 'Springhill'),
    ((1056, 1322), 'Springhill'),
    ((1176, 1046), 'The Dell Valley'),
    ((466, 693), 'Laryx'),
    ((637, 633), 'Headwall'),
    ((1060, 678), 'Standish Face'),
    ((1500, 728), 'Big Bunkers'),
    ((1324, 663), 'Big Bunkers'),
    ((1405, 788), "Donkey's Tail"),
    ((1700, 1057), 'Star Trek'),
    ((1599, 1402), 'Wawa Bowl'),
    ((1602, 585), 'Creek Run'),
    ((1404, 879), 'Prune Pickers Pass'),
    ((1226, 454), 'Bunkers'),
    ((1429, 568), 'Little Bunkers'),
    ((1939, 822), 'Paris Basin'),
    ((1807, 961), 'The Waterfall'),
    ((578, 1235), 'Green Run'),
    ((994, 1262), 'Slush Cup'),
]
UNNAMED = [
    ((1331, 1533), 'an unnumbered way from the village down to Banff Ave.'),
    ((193, 951), 'an unnumbered way from Rock Isle Road across to the Great Divide quad'),
]
CUTS = [
    ((1602, 585), (1712, 780)),
    ((1226, 454), (1302, 500)),
    ((1939, 822), (1938, 905)),
    ((578, 1235), (812, 1281)),
]
TRACED = [
]
