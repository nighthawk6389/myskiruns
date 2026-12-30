"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/whitefish/<panel>/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch along the run where no piece runs
"""
CHECKED = [  # the lines of the names drawn as outlines
    ((788, 845), 'Hell Fire'),
    ((1687, 610), 'Glory Hole'),
    ((1635, 1396), 'Glory Hole'),  # its run-out to Hell Fire, in blue
    ((1721, 357), "Connie's Coulee"),
    ((2573, 668), 'Toni Matt'),
    ((2275, 728), 'Big Ravine'),
    ((2028, 755), '1000 Turns'),
]
UNNAMED = []
CUTS = []
TRACED = []
