"""Naming decisions settled on crops, keyed by points in map px (work/panorama/main/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
GAPS     [(NAME, (x, y))]: two ends of the run near the point stay apart
"""
# "OSM": OpenStreetMap's runs as a network, which runs each one starts from, meets and ends at (osm_check.py topo);
# "the inset": the Taynton Bowl panel, where every ridge run is named from its other side
CHECKED = [
    # the ridge: Outback Ridge from the summit to the far end of the Goldie Plateau, where the inset starts Ridgeback
    # (either side of the first of the CUTS); the inset alone prints its name
    ((2149, 219), 'Outback Ridge'), ((1560, 217), 'Outback Ridge'), ((1107, 328), 'Ridgeback'),
    # one stroke past two names: from the summit the inset has B-1st, Donny B's, Devil's Drop, so the arm above Devil's
    # Drop, which prints nothing here, is Donny B's top, and Devil's Drop ends on it (the second of the CUTS)
    ((2178, 266), "Donny B's"), ((2138, 280), "Devil's Drop"), ((1976, 425), "Donny B's"),
    # a run's second way round or second top arm, back into it with no other run there
    ((1235, 332), 'Get Out!'), ((2011, 541), 'Sidewinder Glades'), ((2563, 351), 'Tree Time'),
    ((2189, 2046), 'Cliff Glades'),  # OSM: two Cliff Glades, one round the other
    ((1508, 1964), 'Loose Moose'),
    ((1383, 1270), 'McIntosh Way'),  # behind the Founder's Ridge sign
    # a fork no other run claims
    ((1108, 1626), 'McIntosh Way'),  # down to Madson's Mile
    ((2726, 611), 'Tree Time'),  # below GetMeDown, to Upper Canadian Way
    ((3034, 1658), "Lower Schober's Dream"),  # its last pitch, drawn black (OSM: Schober's Dream, advanced)
    ((2653, 798), 'Picture Perfect'),  # on below Upper Canadian Way (OSM: down to Roller Coaster and Chute)
    # the two lines beside Bell's Landing's name (OSM: two Bell's Landings), and those beside or under two others
    ((1174, 1929), "Bell's Landing"), ((1083, 1867), "Bell's Landing"),
    ((3299, 1163), 'Alive Glades'),
    ((3265, 1464), "Sun's Out"),
]
UNNAMED = [
    # a symbol and no name (OSM: no name either)
    ((1862, 678), 'a black diamond, Sidewinder Glades down to View of 1000 Peaks'),
    ((1787, 773), 'a double diamond, across the bend of View of 1000 Peaks'),
    # links between runs
    ((2363, 422), "Zone 2 across to the tops of Mocha, Latte, Cafe and Champagne Surf"),
    ((2300, 363), 'Trigger across to Gun Barrel'),
    ((2527, 492), 'Top of the World to GetMeDown, above Picture Perfect'),
    ((2058, 1493), 'Downhill to Tacky'),
    ((2593, 1425), 'Millennium to Roller Coaster'),
    ((2849, 1688), "Millennium Blue's foot to Lower Village Way"),
    ((3087, 1720), "Draino to Lower Schober's Dream's last pitch"),
    ((1832, 2148), "Old Timer's foot to Showoff's"),
    # the last pitch above the Sunbird chair's base, black below Out Rider, Heaven Can Wait and Little Dipper: the
    # report has a black "Lower" for each of the last two, the map a name for neither
    ((2687, 2173), 'the last pitch to the Sunbird chair'),
]
CUTS = [
    ((1560, 217), (1408, 215)),
    ((1976, 425), (2082, 327)),
]
TRACED = [
    # down the middle of its orange band, from below Hut One to the Discovery Quad's base, under its sign
    ('Horseshoe Terrain Park', [(2018, 1641), (2004, 1686), (1971, 1719), (1932, 1747), (1893, 1786), (1871, 1830),
                                (1838, 1880), (1793, 1919), (1727, 1963), (1666, 2008), (1626, 2052), (1618, 2097),
                                (1629, 2147), (1643, 2186)]),
]
GAPS = [
    # two top arms of one run, each from its own start
    ('Get Out!', (1222, 288)), ('Sidewinder Glades', (2025, 521)), ('Tree Time', (2555, 310)),
    ('Tree Time', (2650, 438)),  # its line runs on between them, under the name
]
