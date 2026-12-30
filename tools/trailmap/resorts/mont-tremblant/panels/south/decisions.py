"""Naming decisions settled on crops, keyed by points in map px (work/mont-tremblant/south/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. OpenStreetMap's runs (tools/trailmap/osm_check.py)
settled the ones marked OSM.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((938, 347), 'La Crête'),  # above the cut, OSM
    ((679, 579), 'Nansen Haut'),
    ((1094, 346), 'Beauvallon Haut'),
    ((855, 782), 'Roger McCarthy'),
    ((1375, 341), 'Dunzee'),  # the mark between the two halves of its label
    ((1385, 366), 'Gaétan Boucher'),
    ((1654, 418), 'Ryan Haut'),  # its two ways in from the top, OSM
    ((1544, 745), 'Ryan Haut'),  # drawn on in its black to Charron's blue (OSM has Charron start at its other end)
    ((1818, 416), 'Tiguidou'),
    ((478, 1003), 'Toufou'),  # OSM
    ((318, 1332), 'Tam-Tam'),
    ((1006, 1560), 'Curé Deslauriers'),  # orange: through Adrénaline Snowpark
    ((1136, 1610), 'Promenade'),
    ((1006, 1856), 'Roy Scott'),
    ((1117, 1947), 'Nansen Bas'),  # its last stretch, to Place Saint-Bernard, OSM
    ((2162, 1643), 'La Carriole'),
    ((2017, 2182), 'Chalumeau'),  # the last stretches of both to the Porte du Soleil lift, OSM
    ((2126, 2215), 'Le Plateau'),
]
UNNAMED = [
    ((2156, 1583), "the arrow by La Carriole's name"),
    ((704, 268), "the arrow by Bon Vivant's name"),
    ((428, 962), "the arrow by Toufou's name"),
]
CUTS = [
    ((938, 347), (873, 378)),
]
TRACED = [
]
