"""Naming decisions for the Top of Gondola panel, settled on crops, keyed by points in map px
(work/heavenly/top-of-gondola/map.png), so they survive a re-extraction: pdf_resort.py finds the piece through each
point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on under another line: cut it nearest the
         second and drop the part beyond
"""
CHECKED = [
    # Von Schmidt's line across the top of the inset: the upper one's end, blue, into the lower one's circle; the lower
    # one's from its label to the Tamarack Express, green, and on, blue, to the panel's edge, as on the main map, where
    # it ends in an arrow at Lower California Trail's square
    ((200, 187), 'Von Schmidt Upper'),
    ((1190, 150), 'Von Schmidt Lower'),
    ((2034, 67), 'Von Schmidt Lower'),
]
UNNAMED = [
    ((2590, 148), 'the way from Tamarack Lodge to the California side, labelled TO CALIFORNIA (no run name)'),
    ((2286, 480), 'the arrow from Tamarack Lodge up to the TO CALIFORNIA way'),
    ((113, 353), 'an arrow pointing to the Nevada side, labelled TO NEVADA (no run name)'),
]
CUTS = []
TRACED = []
TRIMS = []
