"""Naming decisions settled on crops, keyed by points in map px (work/lutsen/moose/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # z6.png and the other map: Eagle Mountain's runs from behind (OpenStreetMap has Mogen the outer one too)
    ((2800, 2627), 'Mogen'),
    ((2800, 2432), 'Upper Bridge Run'),
    ((2600, 2365), 'Upper Bridge Run'),
    # z1.png, z2.png: Moose Access from Lower Bridge Run; the way over the bridge into Brule and "Easiest Way Down", a loop off it and back
    ((2875, 2113), 'Moose Access'),
    ((3708, 2024), 'Brule'),
    ((3708, 2075), 'Brule'),
    ((3790, 2059), 'Brule'),
    ((3723, 2236), 'Brule'),
    # m5.png: White Birch's second arm
    ((3728, 1746), 'White Birch'),
    # m2.png: symbols on their lines; Moose Glade's other arm round the trees into Middle Meadows
    ((1286, 1325), 'Second Cut'),
    ((969, 1103), 'Caribou Return'),
    ((1369, 1280), 'Moose Glade'),
    # m1.png, m4.png: symbols on their lines, the names beside them; Cascade's straight arm beside the lift; the line above Moose Glade's symbol
    ((2285, 723), 'Glade Access'),
    ((2252, 662), 'Highline'),
    ((2058, 674), 'Cascade'),
    ((2284, 779), 'Moose Glade'),
    ((2089, 1237), 'Upper Grizzly'),
    ((2066, 1421), 'Valley Run'),
]
UNNAMED = [
]
CUTS = [
    # z6.png: Eagle Mountain from behind, its two runs from the summit unnamed here (the other map names them): the
    # outer one is Mogen to where the inner one, Upper Bridge Run, meets it, then Upper Bridge Run to the road bridge
    ((2800, 2627), (2444, 2489)),
]
TRACED = [
    # z2.png: along the words "Easiest Way Down" between the loop's dashes
    ('Brule', [(3837, 2036), (3772, 2026), (3708, 2024)]),
]
