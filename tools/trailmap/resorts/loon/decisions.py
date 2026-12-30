"""Naming decisions settled on crops, keyed by points in map px (work/loon/map.png), so they survive a re-extraction:
pdf_resort.py finds the piece through each point. `pdf_resort.py loon add` records new ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = []
UNNAMED = [
    # the November 2026 print moved the glade's name and symbol 45 px east of where the interactive map (older) draws
    # its line, in the woods where the print draws none: the overlay follows the printed name instead (TRACED)
    ((760, 926), "Off The Grid's line on the older interactive map: the print has the run elsewhere"),
]
CUTS = []
TRACED = [
    # along its printed name, from its last letter past its square to its tree symbol
    ('Off The Grid', [(892, 862), (860, 893), (826, 928), (811, 941)]),
]
