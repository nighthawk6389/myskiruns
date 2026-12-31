"""Naming decisions settled on crops, keyed by points in map px (work/lutsen/eagle/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # e4.png: Short Shot's symbol on its line; Timberjack's second arm; "Easiest Way Down", a loop off Brule and back
    ((2104, 1742), 'Shortshot'),
    ((2147, 2060), 'Timberjack'),
    ((1079, 1682), 'Brule'),
    ((1076, 1750), 'Brule'),
    ((1312, 1624), 'Brule'),
    ((1257, 1637), 'Brule'),
    # e2.png: second arms that leave and rejoin the run; the way from Ullr's base over the bridge into Brule
    ((655, 1183), "Karen's Corner"),
    ((786, 796), "Tony's Tango"),
    ((1465, 1346), 'Brule'),
    # e1.png, z5.png: the symbol stands on the line, the name beside it; Caroline's second start joins it above its symbol
    ((2063, 809), 'Split Rock'),
    ((1963, 943), 'Lift Line'),
    ((1846, 829), "Caroline's Challenge"),
]
UNNAMED = [
]
CUTS = [
]
TRACED = [
    # e4.png: along the words "Easiest Way Down" between the loop's dashes
    ('Brule', [(1203, 1647), (1130, 1664), (1069, 1682)]),
]
