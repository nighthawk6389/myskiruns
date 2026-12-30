"""Naming decisions settled on crops, keyed by points in map px (work/fernie/<panel>/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((1910, 1721), 'Deer'),  # its two ways down: west to Meadow, and this one to the bottom
    ((1892, 1454), 'Deer Trail'),  # its start at the Deer chair's top
    ((1124, 1382), 'Surprize'),  # its last stretch, over Summer Road to Timber Trail
    ((875, 1363), 'Lower Siberia Ridge'),  # its other start, from Timber Trail
    ((369, 1384), 'Falling Star'),  # its loop at the foot of Siberia Bowl
    ((618, 847), 'Falling Star'),  # its own line past the Lost Boys Cafe
    ((2539, 1347), 'Lower Kodiak'),  # its green start, from the top of the Elk quad
    ((2351, 1904), 'Holo Hike'),  # its end, green, from Holiday's foot to the Elk quad
    ((2439, 1834), 'Holo Hike'),
    ((2787, 1456), 'Lower Boomerang Ridge'),  # blue, below Cedar Trail (the report: Lower Boom)
    # the Cedar Bowl inset
    ((2944, 520), 'Cedar High Traverse'),
    ((3066, 781), 'K.C. Chutes'),
    ((3113, 754), 'K.C. Chutes'),
    ((3223, 696), 'Snake Glades'),
    ((479, 360), 'Grampa Bear'),  # the Polar Peak inset: its last stretch (as in OpenStreetMap)
]
UNNAMED = [
    ((977, 1176), 'Black Cloud\'s branch from the lifts: on the 2025-26 PDF, gone from the 2026-27 map'),
    ((1512, 707), 'the traverse from Currie Powder to Alpha Centauri, with no number (nor a name in OpenStreetMap)'),
    ((590, 364), 'the traverse under Polar Peak, from Grampa Bear, with no number (nor a name in OpenStreetMap)'),
]
CUTS = [
    ((543, 1008), (583, 1036)),  # Upper Siberia Ridge, then Mitchy Chutes where 3 leaves along the ridge
    ((2468, 936), (2488, 1362)),  # Bear, then Lower Bear from Holo Hike (as in OpenStreetMap)
    ((2019, 892), (2269, 871)),  # Weasel from the lift to its number, then Lizard Traverse (as in OpenStreetMap)
    ((408, 275), (412, 414)),  # Polar Lift Line, then up Grampa Bear's last stretch, drawn on from it
    ((500, 153), (484, 331)),  # Grampa Bear, then the traverse
]
TRACED = []
