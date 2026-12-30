"""Naming decisions settled on crops, keyed by points in map px (work/fernie/<panel>/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((938, 667), 'Grampa Bear'),  # its last stretch, straight on down to Currie Powder (as in OpenStreetMap)
]
UNNAMED = [
    ((1159, 674), 'the traverse under Polar Peak, from Grampa Bear, with no number (nor a name in OpenStreetMap)'),
]
CUTS = [
    ((797, 496), (805, 775)),  # Polar Lift Line, then up Grampa Bear's last stretch, drawn on from it
    ((981, 252), (949, 607)),  # Grampa Bear, then the traverse
]
TRACED = []
