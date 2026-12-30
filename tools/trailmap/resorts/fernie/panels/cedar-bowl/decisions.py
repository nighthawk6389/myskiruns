"""Naming decisions settled on crops, keyed by points in map px (work/fernie/<panel>/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((466, 412), 'Cedar High Traverse'),  # its start at the Great Bear Express's top
    ((694, 912), 'K.C. Chutes'),  # 87 stands between its two lines
    ((792, 854), 'K.C. Chutes'),
    ((999, 789), 'Snake Glades'),  # 82A stands at its top
]
UNNAMED = []
CUTS = []
TRACED = []
