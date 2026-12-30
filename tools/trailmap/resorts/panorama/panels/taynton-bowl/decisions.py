"""Naming decisions settled on crops, keyed by points in map px (work/panorama/taynton-bowl/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
GAPS     [(NAME, (x, y))]: two ends of the run near the point stay apart
"""
CHECKED = [
    # the second top arm, back into the run with no other there
    ((1315, 249), 'Ktunaxa'),
    # beside its name
    ((1612, 251), "Devil's Drop"),
    # the lines either side of Star Fire's name; Star Fire Cliffs is the arch above the place where the two cross
    ((2309, 495), 'Star Fire'), ((2378, 548), 'Star Fire'), ((2281, 376), 'Star Fire Cliffs'),
    # the fork below its last bend, to Taynton Trail
    ((2436, 992), "Stumbock's"),
]
UNNAMED = []
CUTS = []
TRACED = []
GAPS = []
