"""Naming decisions settled on crops, keyed by points in map px (work/sugar-bowl/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
GAPS     [(NAME, (x, y))]: a gap between two of its ends that is left open, by its middle
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = []
UNNAMED = []
CUTS = []
GAPS = [
    ("Crowley's Fingers", (1057, 544)),  # three lines: the foot of one isn't the next one's
]
TRACED = [
    # the gap in its line, under its diamond: the name is printed above it
    ("Crow's Traverse", [(2852, 635), (2808, 658)]),
]
