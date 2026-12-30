"""Naming decisions for Gore, settled on crops, keyed by points in map px (work/gore/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py gore add` records new ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map draws)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on along another trail's line: cut it nearest
         the second and keep the part the first point is on
"""
CHECKED = [
    # Straight Brook and High Peaks
    ((417, 257), 'Hawkeye'),  # the lodge's branch to its diamond
    ((722, 449), 'Headwaters'), ((719, 358), 'Open Pit'), ((891, 415), 'Lower Darby'), ((925, 279), 'Upper Steilhang'),
    ((1103, 388), 'Lower Steilhang'),
    ((862, 440), 'Lower Cloud Traverse'), ((1028, 572), 'Lower Cloud Traverse'),  # either side of its square
    ((1219, 569), 'Wood Lot South'),  # on from its name to the quad; the short stroke joining it is Wood Lot North's
    ((1237, 639), 'Lower Wood In Traverse'),  # arrows from the quad's base to its square and on
    # North Side and Northwoods
    ((1241, 678), 'Pete Gay'), ((1024, 889), 'Sunway'), ((1145, 1886), 'Lower Sunway'),
    ((1173, 1010), 'Lower Sleighride'), ((1223, 1206), 'Lower Sleighride'),  # either side of its name
    ((1225, 1429), 'Pot Luck'),  # the dashes below the freestyle cross course, through its pill and square
    ((1284, 1512), 'Wild Air'),  # its slope on past the course, right of the trees (OpenStreetMap has it with no name)
    ((1001, 1504), '3B'), ((1137, 1588), 'Quicksilver'),
    ((1847, 2006), 'Jibland'), ((1777, 2006), 'Starting Gate'),
    # Burnt Ridge and the Ski Bowl
    ((1886, 876), 'Pipeline Traverse'), ((2597, 1014), 'Pipeline Traverse'), ((2815, 1444), 'Pipeline Traverse'),
    ((2811, 1491), "Eagle's Nest Crossover"),  # over its bridge from Peaceful Valley
    ((3231, 1874), 'Peaceful Valley'),
]
UNNAMED = [
    # strokes of the 2022-23 export that this season's map no longer draws
    ((3710, 2007), "the Ski Bowl's old freestyle course: no longer drawn"),
    ((1399, 1564), "2B's: no longer drawn (the slope's middle instead)"),
]
CUTS = [
    ((903, 1443), (853, 1396)),  # Sunway above, Lower Sunway from Otter Slide's top (as OpenStreetMap divides them)
    ((1228, 1391), (1228, 1384)),  # Wild Air down to the freestyle cross course's end, Pot Luck below
    ((1067, 1550), (1048, 1534)),  # 3B down to Quicksilver, Quicksilver below (as OpenStreetMap has them)
]
# Bear Cub Run's line, new since the 2022-23 export, read on a crop of this season's image: above the lift's name,
# between it and its circle, and past its name
TRACED = [
    ('Bear Cub Run', [(963, 1823), (980, 1847), (997, 1872), (1013, 1892), (1033, 1906), (1057, 1913), (1075, 1914)]),
    ('Bear Cub Run', [(1100, 1914), (1117, 1916), (1133, 1919)]),
    ('Bear Cub Run', [(1220, 1946), (1241, 1951)]),
]
TRIMS = []
