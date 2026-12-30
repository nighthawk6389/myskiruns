"""Naming decisions settled on crops, keyed by points in map px (work/bromont/<panel>/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
GAPS     [(NAME, (x, y))]: a gap in the run's line left open, by its middle
"""
CHECKED = [
    ((1517, 892), 'Los Angeles'),  # its top, from lift 8 (OpenStreetMap's Los Angeles too)
    ((1283, 1080), 'Malibu'),  # its foot, past its name
    ((1111, 639), 'San Diego'),  # its pointer ends here: a short way from San Diego to Seattle
    ((2449, 2402), 'Orlando'),  # its foot, in its green, past Miami's end (OpenStreetMap runs Orlando to the base)
]
UNNAMED = []
CUTS = []
TRACED = []
GAPS = [('Daytona', (3245, 1151))]  # two short lines off Orlando, whose line joined them
