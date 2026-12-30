"""Naming decisions settled on crops, keyed by points in map px (work/banff-sunshine/lookout/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((1114, 1626), 'Springhill'),
    ((1105, 1757), 'Slush Cup'),
    ((1470, 1460), 'Green Run'),
    ((1519, 792), 'N. Pocket'),
]
UNNAMED = [
    ((628, 1797), 'an unnumbered way from the village down to Banff Ave.'),
    ((381, 1293), 'the arrow "To Goat\'s Eye"'),
    ((1143, 1433), 'an unnumbered way from World Cup Downhill across to Pilgrims'),
]
CUTS = [
    ((1470, 1460), (1172, 1703)),
]
TRACED = [
]
