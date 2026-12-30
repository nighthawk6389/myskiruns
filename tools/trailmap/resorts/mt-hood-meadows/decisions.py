"""Naming decisions settled on crops, keyed by points in map px (work/mt-hood-meadows/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py mt-hood-meadows add` records new
ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # q95.png: the blue line through Forest Park's orange band (its S/M/L sign on it), from Tamarack's name down to
    # Forest Park's
    ((1392, 2005), 'FOREST PARK'),
    # q120.png: a black stub above 1 Bowl's name and diamond, the bowl's only line
    ((1443, 1162), '1 BOWL'),
    # qgul.png: one stroke from Boulevard's line past Gulch's square and name, on down to Gingivitis' square (where
    # Gingivitis starts, its name below it): Gulch's
    ((1291, 985), 'GULCH'),
    # q124.png: the green line from Mitchell Creek's into South Canyon's, above its name
    ((805, 1405), 'SOUTH CANYON'),
    # q134.png: Discovery Ridge's line forks at its foot: the lower branch; Outer Limits' line forks above the
    # Shooting Star lift's top: the branch down to it
    ((1689, 1307), 'DISCOVERY RIDGE'),
    ((1880, 1125), 'OUTER LIMITS'),
    # q137.png: the black lines below Accordion Bowl's name and Hinterlands', which meet and run on down the canyon to
    # Heather Canyon Runout's name
    ((2518, 1487), 'ACCORDION BOWL'),
    ((2458, 1526), 'HINTERLANDS'),
    ((2593, 1915), 'HEATHER CANYON RUNOUT'),
]
UNNAMED = [
    # q0b.png: a black line from the trees below Elk Bowl into Heather Canyon Runout's bend, no name or symbol on it
    ((2013, 2350), 'a way out of the trees below Elk Bowl into Heather Canyon Runout, with no name'),
]
CUTS = [
    # q137.png: Hinterlands' line, then (below where Accordion Bowl's joins it) the canyon's way down to the runout
    ((2458, 1526), (2501, 1572)),
]
TRACED = []
