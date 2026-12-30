"""Naming decisions settled on crops, keyed by points in map px (work/mont-tremblant/north/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. OpenStreetMap's runs (tools/trailmap/osm_check.py)
settled the ones marked OSM.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((1180, 240), 'Taïga'),  # above the cut: C.B.C. leaves it, OSM
    ((980, 349), 'C.B.C.'),
    ((898, 1100), 'Saute-Moutons'),  # down to Vanier, where Les Rapides starts, OSM
    ((354, 2107), 'Les Rapides'),  # its lower, blue part (OSM's Les Rapides Bas, a name the map doesn't print)
    ((926, 1361), 'Expo'),
    ((543, 1956), 'Expo'),  # its lower part, with a blue square of its own (OSM's Expo Bas)
    ((1078, 1388), 'Dynamite'),  # its way in from La Griffe, OSM
    ((1951, 1169), 'Beauchemin Bas'),  # OSM
    ((2091, 1786), 'Letendre'),
    ((1560, 1380), 'Sissy Schuss'),  # its other way in; orange: through Mitik Snowpark
    ((900, 2090), 'Sissy Schuss'),
]
UNNAMED = [
    ((1608, 1274), "a green way the map doesn't name, from Lowell Thomas's foot to its lift (OpenStreetMap's Gagnon Bas)"),
    ((2741, 538), 'the arrow "To the South Side"'),
]
CUTS = [
    ((980, 349), (1098, 257)),
]
TRACED = [
]
