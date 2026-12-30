"""Naming decisions settled on crops, keyed by points in map px (work/revelstoke/north-bowl/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
# "OSM": OpenStreetMap's runs as a network, which runs each one starts from, meets and ends at (osm_check.py topo)
CHECKED = [
    # the bowl's line runs on as Big Woody from Monkey Bars' end (OSM; the main map: "Big Woody (from Greely Bowl)")
    ((1470, 491), 'Greely Bowl'), ((854, 2131), 'Big Woody'),
    # the four expert runs' common way out into it (OSM: Discipline ends in Powder Assault, which goes on to it)
    ((1217, 1291), 'Powder Assault'),
    # Chopper to the chair, past a gap in its line
    ((2598, 2671), 'Chopper'),
    # the blue line above the return route: Downtowner's straighter leg (OSM; the same on the main map)
    ((2518, 1176), 'Downtowner'),
    # down from Greenhorn to its name, and the arm Coursier Way runs into (OSM)
    ((2878, 788), 'Ripper Connector'),
    ((2598, 1399), 'Ripper Connector'),
    # the stretch Sally Alley and Burn Down share, green on the map
    ((2679, 1493), 'Sally Alley'), ((2383, 1351), 'Burn Down'),
    ((3524, 1619), 'Over Easy'),
]
UNNAMED = [
    ((2682, 1487), "Burn Down's line under Sally Alley's: the map shows Sally Alley's green"),
]
CUTS = [
    ((1470, 491), (1301, 1457)),
    ((2682, 1487), (2619, 1461)), ((2682, 1487), (2749, 1527)),
]
GAPS = [
    ('Burn Down', (2684, 1494)),
]
TRACED = [
    ('Ripper Connector', [(2967, 1060), (2957, 1085), (2947, 1109), (2936, 1132), (2925, 1152), (2913, 1178),
                          (2899, 1216)]),  # under its name's letters, between its two pieces
]
