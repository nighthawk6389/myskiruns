"""Naming decisions settled on crops, keyed by points in map px (work/sun-peaks/main/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
# "OSM": OpenStreetMap's runs as a network, which runs each one starts from, meets and ends at (osm_check.py topo)
CHECKED = [
    # crop_1250_250.png: the two arcs either side of Mid Mountain's name; the short line beside Front Door's two-line
    # name, from Juniper Ridge's top to Crystal Run
    ((1595, 852), 'Mid Mountain'), ((1686, 872), 'Mid Mountain'),
    ((1935, 526), 'Front Door'),
    # Crystal Run and Blue Line meet by the Crystal chair; the line on down to its base is Blue Line's (OSM)
    ((1992, 918), 'Blue Line'),
    # the green line from Top of the World into 5 Mile's (OSM: 5 Mile's start)
    ((2004, 450), '5 Mile'),
    ((2210, 1027), 'Trans Canada'),
    # crop_1700_2050.png: Grand Return's lower branch, on past Home Run to the Morrisey Platter's top (OSM); the X-course's
    # red line; the green dashed line Rambler's solid one runs into, down to the village (OSM)
    ((2005, 2627), 'Grand Return'),
    ((2510, 2141), 'PV X-Course'),
    ((2751, 2401), 'Rambler'),
    # crop_1700_2050.png: below its meeting with Homesteader the line from 5 Mile is Homesteader's, to the village (OSM)
    ((2350, 2235), 'Homesteader'),
    # crop_1950_600.png: Blazer leaves Munro Ridge below Alley (OSM); the line above, from Sunburst's top, is Munro
    # Ridge's
    ((2194, 1095), 'Munro Ridge'),
    ((1961, 1602), 'Blazer'),
    # crop_350_2500.png: Telly Gram starts on Still Smokin' at the lower of the two junctions (OSM: 0.42 of the way
    # down it, past the upper one)
    ((1135, 2738), 'Telly Gram'),
]
UNNAMED = [
    ((2735, 958), "a link the map doesn't name, Spillway to Last Chance (OSM: To Other Way)"),
    ((2411, 666), "a link the map doesn't name, 5 Mile to Spillway"),
    ((3236, 1816), "a link the map doesn't name, Sundance to Three Bears"),
    ((2973, 1391), "a link the map doesn't name, The Other Way to 5 Mile"),
    ((2732, 1610), "a link the map doesn't name, 5 Mile to Homesteader"),
    ((2905, 1470), "a link the map doesn't name, Homesteader to 5 Mile"),
    ((2362, 2055), "a link the map doesn't name, 5 Mile to Homesteader"),
    ((1030, 2625), "a link the map doesn't name, Still Smokin' to Telly Gram"),
    ((2917, 3105), "a link the map doesn't name, Mt. Morrisey Connector to Orient Return"),
    ((3134, 3645), "a link the map doesn't name, East Village Ski Way to its parking lot"),
    ((2427, 524), "Gil's Hike, uphill"),
    ((2716, 391), "Skunk Hike, uphill"),
]
CUTS = [
    ((2362, 2055), (2371, 2162)),
    ((2194, 1095), (2038, 1345)),
    ((1030, 2625), (1137, 2721)),
]
TRACED = [
    # the parks: the middle of each orange band, from its outline in the PDF
    ('Base Camp', [(2307, 2489), (2328, 2476), (2351, 2461), (2374, 2447), (2397, 2434), (2422, 2424), (2446, 2416)]),
    ('Drop Zone', [(2910, 1946), (2821, 2007), (2729, 2078), (2636, 2147), (2543, 2216), (2449, 2284), (2362, 2348)]),
    ('Basic Training', [(3545, 1485), (3516, 1503), (3485, 1523), (3456, 1546), (3428, 1569), (3399, 1593),
                        (3373, 1615)]),
    ('Flight School', [(3316, 1619), (3279, 1647), (3238, 1678), (3199, 1711), (3159, 1741), (3116, 1768),
                       (3076, 1794)]),
]
