"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/whitefish/<panel>/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch along the run where no piece runs
"""
CHECKED = [
    ((79, 1182), 'One Grand Parade'),  # its name's arrow points at its square
    ((223, 851), "Russ's Street"),  # the easiest route, on the front side of the ridge
]
UNNAMED = [
    ((2356, 945), "a way from Gray Wolf to Caribou (OpenStreetMap: 'Caribou Cut-Across'; not on the trail report)"),
    ((1594, 1620), 'a link from Goat Haunt to Big Creek'),
    ((1330, 1472), 'a link from Big Creek to Goat Haunt'),
]
CUTS = []
TRACED = []
