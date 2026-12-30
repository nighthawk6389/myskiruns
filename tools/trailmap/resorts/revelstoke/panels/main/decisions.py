"""Naming decisions settled on crops, keyed by points in map px (work/revelstoke/main/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
# "OSM": OpenStreetMap's runs as a network, which runs each one starts from, meets and ends at (osm_check.py topo)
CHECKED = [
    # the parks' children's line, inside its orange band
    ((1802, 1739), 'Gnome Zone'),
    # Chopper's second way down, back into it (OSM: Chopper too)
    ((828, 1232), 'Chopper'),
    # the return route round the hut at the Ripper chair's top (OSM: Downtowner starts at the chair), and its dashes on
    # from The Last Spike's name to the gondola (OSM: The Last Spike)
    ((1562, 996), 'Downtowner'),
    ((1501, 1967), 'The Last Spike - Upper'),
    # the blue arc from the hut is its straighter leg (OSM: two Downtowners there, this and the dashed one with the
    # bends, which Coursier Way crosses)
    ((1578, 1115), 'Downtowner'),
    # Sally Alley crosses Burn Down and turns back to Over Easy; the green line on to the east is the Ripper Connector's
    # (OSM: it ends on Burn Down and Sally Alley)
    ((864, 1750), 'Sally Alley'),
    ((1135, 1549), 'Ripper Connector'),
    # the blue line beside the Stellar chair: the report's third blue run there, the only one the map doesn't name
    ((1177, 1939), 'Pole Drop'),
    # Critical Path is drawn black from the Stoke chair's top to Greenhorn and below The Last Spike, down to the chair's
    # base (OSM: one run, top to bottom; Bread & Butter leaves it)
    ((2141, 986), 'Critical Path'),
    ((1767, 1950), 'Critical Path'),
    # Fast Fred's leaves Snow Rodeo, black as far as Devil's Club (OSM)
    ((2696, 1894), "Fast Fred's"),
    # the other way round two islands of trees, back into the run (no other run in OSM)
    ((2473, 1884), 'Snow Rodeo - Upper'),
    ((2275, 2460), 'Pitch Black - Mid'),
    # either side of the two CUTS
    ((2208, 1440), 'The Last Spike - Upper'),
    ((2041, 1462), 'Greenhorn'), ((1996, 1544), 'The Last Spike - Upper'),
    ((2170, 1573), 'Pitch Black - Upper'), ((2305, 2712), 'Pitch Black - Mid'),
    # Feller Buncher starts on The Last Spike's upper bend (OSM)
    ((2561, 2493), 'Feller Buncher'),
    # the two lines from the gondola and round the Stoke chair's base, where The Last Spike - Mid starts (OSM)
    ((1627, 2052), 'The Last Spike - Mid'),
    ((1876, 2123), 'The Last Spike - Mid'),
    # under the Revelation Lodge the green line is The Last Spike's to the village; both arms of the fork above Snow
    # Rodeo - Lower's name are its own
    ((2228, 3802), 'The Last Spike - Lower'),
    ((2278, 4000), 'The Last Spike - Lower'),
    ((2211, 3859), 'Snow Rodeo - Lower'),
    ((2252, 3875), 'Snow Rodeo - Lower'),
    # Follow Me starts beside Snow Rodeo - Lower (OSM), down the link into its line
    ((2148, 3950), 'Follow Me'),
]
UNNAMED = [
    ((1892, 1948), "a scrap of blue left under SWF's line"),
]
CUTS = [
    ((2041, 1462), (2125, 1513)),  # Greenhorn ends where it meets The Last Spike again (OSM)
    ((2170, 1573), (2226, 2200)),  # Pitch Black - Upper ends on The Last Spike - Mid, by the Stoke chair's base
]
GAPS = [
    ('Snow Rodeo - Lower', (2250, 3822)),  # The Last Spike's line, between the fork's two arms
]
TRACED = [
    # the terrain park: down its orange band (its outline in the PDF), a third of the way in from the left, clear of
    # SWF's line along the band's other side
    ('Terrain Park', [(1992, 1585), (1970, 1603), (1952, 1640), (1940, 1690), (1934, 1745), (1925, 1800),
                      (1912, 1850), (1897, 1895)]),
]
