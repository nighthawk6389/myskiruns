"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/whitefish/<panel>/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch along the run where no piece runs
"""
CHECKED = [
    # around the park: the easiest route from Home Again past the XS pill to Hope Slope's top is Minnow Park (as on
    # OpenStreetMap, where Central Avenue starts from it), on round its circle Alpinglow Alley
    ((478, 1160), 'Ski Way'),
    ((330, 1115), 'Minnow Park'),
    ((240, 1200), 'Alpinglow Alley'),
    ((367, 1156), 'Central Avenue'),  # its green start, in the same purple casing
    ((784, 1390), 'Depot Terrain Park'),
    # the base's beginner area
    ((1652, 1709), 'Barndance'),  # on under the '2 Easy Carpet' sign and round to the base
    ((1701, 1691), 'Expressway'),  # goes on across Inspiration, in green, to the base (OpenStreetMap's too)
    ((2110, 1652), 'Lower Inspiration'),
    ((1827, 1764), 'Under Easy'),
    ((2066, 1719), 'Under Easy'),
    ((1400, 1463), 'Middle Fork'),
    # Chair 2
    ((1425, 817), 'Interstate'),
    ((1256, 1230), "Mully's"),  # on from Mully's Moguls, past the lower "Mully's"
    # Chair 4, Chair 5
    ((2612, 861), 'Upper Langley'),  # its second strand, from under its name to Langley's top
    ((2597, 1486), 'Three Stooges'),  # one line each
    ((2748, 1502), 'Three Stooges'),
    ((3294, 1013), 'Moe Mentum'),  # its branch to Chair 5
]
UNNAMED = [
    ((1981, 1629), "a cat track from Lower Inspiration to Expressway (OpenStreetMap: 'Unnamed Cat Track')"),
    ((3447, 1020), "the way from Russ's Street to Chair 5"),
]
CUTS = [
    ((458, 1142), (437, 1105)),  # Ski Way | Minnow Park, where they leave Home Again
    ((330, 1115), (261, 1148)),  # Minnow Park | Alpinglow Alley, at Hope Slope's top
    ((1827, 1764), (2002, 1705)),  # Under Easy | Lower Inspiration, where Under Easy's upper part joins
]
TRACED = []
