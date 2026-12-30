"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/aspen-mountain/summit/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on along another trail's line: cut it nearest
         the second and keep the part the first point is on
"""
CHECKED = [
    # (work/aspen-mountain/summit/crops/) a line carrying two runs, each stretch named by the name printed on it, cut
    # at the junction between them (or between the names where none is)
    ((405, 395), "Walsh's"), ((90, 611), "Lower Walsh's"),
    ((390, 489), 'Kristi'), ((125, 640), 'Lower Kristi'),
    # MIDNIGHT from the top to Dipsy Doodle's line, Dipsy Doodle's on to the Ajax Express's foot, SPAR GULCH below
    ((1364, 492), 'Midnight'), ((1471, 929), 'Dipsy Doodle'), ((1633, 1288), 'Spar Gulch'),
    # 1 & 2 LEAF (printed on both its lines) from the top to where its other line joins, SILVER DIP below
    ((1003, 672), 'Silver Dip'), ((691, 347), '1 & 2 Leaf'),
    ((512, 630), 'North Star'), ((316, 1170), "Gent's Ridge"),
    ((510, 1056), 'Copper'), ((626, 1286), 'Copper Bowl'),
    # the line beside PUMP HOUSE HILL; the second line under SUNRISE/SUNSET (two runs, two lines); the cased line down
    # beside the gondola (the main map's Ridge of Bell); the line along the boundary that Rideout leaves (Buddy System)
    ((1552, 658), 'Pump House Hill'), ((1384, 981), 'Sunrise/Sunset'), ((1050, 1333), 'Ridge of Bell'),
    ((60, 318), 'Buddy System'),
]
UNNAMED = [
    ((761, 123), "the traverse from the gondola's top to the Hero's lift's: no name printed"),
]
CUTS = [
    ((405, 395), (199, 539)), ((390, 489), (227, 591)), ((1364, 492), (1424, 653)), ((1471, 929), (1615, 1164)),
    ((1003, 672), (875, 517)), ((512, 630), (248, 878)), ((510, 1056), (561, 1173)),
]
TRACED = []
TRIMS = []
