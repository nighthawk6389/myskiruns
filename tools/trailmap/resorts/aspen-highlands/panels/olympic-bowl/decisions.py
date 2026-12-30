"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/aspen-highlands/olympic-bowl/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on along another trail's line: cut it nearest
         the second and keep the part the first point is on
"""
CHECKED = [
    # the flat catwalk along the bowl's foot, with no name printed: the report's Oly Bowl Catwalk (black, Olympic
    # Side); OpenStreetMap draws it as "Olymic Bowl Exit", where No Name and the runs beside it end
    ((760, 1015), 'Oly Bowl Catwalk'),
]
UNNAMED = []
CUTS = []
TRACED = []
TRIMS = []
