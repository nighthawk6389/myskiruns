"""Naming decisions settled on crops, keyed by points in map px (work/kicking-horse/<panel>/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((442, 476), 'Milly Goat Traverse'),  # its last stretch, on past the zones to Super Bowl
    ((680, 456), 'Milly Goat Traverse'),  # the same line under the T1 zones' tint
    ((2290, 1528), 'Race Place'),  # its top, blue, from the Pioneer chair (the report rates a Lower Race Place)
    ((2618, 2437), 'West Side'),  # its branch into Purcell Woods
    ((1585, 1939), 'Buffalo Jump'),  # its green middle stretch (the key has it in green and in blue)
]
UNNAMED = []
# the easiest way down is one line for four runs, each numbered on it once or more: It's A Ten to where its own line
# leaves for the Catamount chair's top, Downshift to the bend there, Little Ben to the mid-station, It's A Ten again
# (10 below Horse Play Corral) to where Wiley Coyote comes in, then Mummery
CUTS = [
    ((1940, 1696), (2271, 1382)),
    ((1940, 1696), (1335, 1772)),
    ((1520, 1880), (1462, 2004)),
    ((1405, 2197), (1572, 2262)),
]
TRACED = []
