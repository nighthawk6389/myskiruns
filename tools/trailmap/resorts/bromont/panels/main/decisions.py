"""Naming decisions settled on crops, keyed by points in map px (work/bromont/<panel>/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    ((2376, 1867), 'Coupe du Monde'),  # its foot, below the name Hero PRK printed over the gap
    ((2496, 1951), 'Bedford'),  # the same
    ((2025, 908), 'Marieville'),  # its left end, past its name
    ((2251, 1418), "St-Paul l'Ermite"),  # the branch at its foot
    ((2334, 1154), 'Magog'),  # the branch at its foot, into Bedford (as OpenStreetMap ends it)
    ((2685, 1848), 'Knowlton'),  # its foot
    ((2656, 2078), 'Knowlton'),  # on in green to Brome and the base, as OpenStreetMap runs it
    ((2729, 1857), 'Bromont'),  # its last stretch, on in green without a break (blue in the 2022 to 2023 editions)
    ((4148, 1723), 'Edmonton'),  # its foot
    ((1800, 403), 'Plattsburgh'),  # its foot into Détroit, below Toronto (the summit inset draws it whole)
    ((1370, 2322), 'Sorel'),  # its left end, past its name
    ((752, 571), 'Trenton'),  # its pointer ends here
    ((1939, 314), 'Cleveland'),  # its two short ends either side of the light on it
    ((1955, 323), 'Cleveland'),
    ((2539, 2456), 'Victoriaville'),  # its foot
    ((2711, 612), 'SBX PRK'),  # the orange line beside Calgary, where its pointer ends
    ((571, 1165), 'Pittsburgh'),  # its foot, past the name Hamilton printed over the gap
]
UNNAMED = [
    ((2612, 852), 'a short link into the Max Parrot parks, with no name or number'),
    ((2683, 1011), "a link between Max Parrot and P'tit PRK, with no name or number"),
    ((2589, 2062), 'a link under the lifts, with no name or number'),
    ((2572, 2212), 'the last slope to lift 3, where Grand Loup, Bedford and the link meet, with no name or number'),
]
CUTS = []
TRACED = []
