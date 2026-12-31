"""Naming decisions settled on crops, keyed by points in map px (work/loveland/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one the map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs

Where a line runs on from one name to another, the resort's 2017 master plan says where the one ends and the other
begins (skimap.org map 43546: table 4-2, every run's top and bottom elevation; figure 7, the runs on an aerial photo),
and OpenStreetMap's runs (osm_check.py topo).
"""
CHECKED = [
    # c3.png: the bowls and chutes below the ridge, a name between the black lines down their edges; the plan has
    # Porcupine Saddle, Wild Child and Super Bowl side by side in that order, OpenStreetMap a run down each
    ((1693, 409), 'Porcupine Saddle'),
    ((1787, 380), 'Wild Child'),
    ((1878, 402), 'Wild Child'),
    ((2046, 368), 'Super Bowl'),
    ((2199, 376), 'Super Bowl'),
    ((2385, 342), 'Primer Bowl'),
    ((2578, 367), 'Patrol Bowl'),
    ((2274, 300), 'Jelly Roll'),
    ((2467, 492), 'No. 4 Headwall'),
    ((2547, 498), 'No. 4 Headwall'),
    ((2345, 517), 'Our Bowl'),
    ((2409, 529), 'Our Bowl'),
    ((2037, 516), "Bennett's Bowl"),
    # the easiest way down round Fire Bowl, from Ptarmigan Roost to where the two Turtle Creeks begin
    ((2230, 592), 'Fire Bowl'),
    # c4.png: north of Lift 9
    ((2886, 325), 'North Star'),
    ((2816, 420), 'North Star'),
    ((2951, 373), 'Super Nova'),
    ((2991, 400), 'Super Nova'),
    ((3113, 485), 'Tickler'),
    ((3230, 482), 'Tickler'),
    # d2.png: the way down from gate 5N, the one from Golden Bear round to Lift 8's top, and the two through the rocks:
    # OpenStreetMap has them all as Rock Chutes, from the ridge to Awesome
    ((3339, 425), 'Rock Chutes'),
    ((3376, 446), 'Rock Chutes'),
    ((3287, 275), 'Rock Chutes'),
    ((3434, 406), 'Rock Chutes'),
    # c2.png, c6.png: the chutes, blue lines round a blue name, on both sides of Creek Trail; Fail Safe Trees' black ones
    ((2304, 649), 'South Chutes'),
    ((2321, 608), 'South Chutes'),
    ((2342, 559), 'South Chutes'),
    ((2496, 569), 'North Chutes'),
    ((2515, 607), 'North Chutes'),
    ((2510, 644), 'North Chutes'),
    ((2509, 769), 'Fail Safe Trees'),
    ((2470, 837), 'Fail Safe Trees'),
    ((2439, 763), 'Fail Safe Trees'),
    ((2518, 708), 'Fail Safe Trees'),
    ((2529, 524), 'Apollo'),
    ((2766, 406), 'Rookie Road'),
    # c1.png: the line above a symbol
    ((1403, 744), "Tiger's Tail"),
    ((1532, 832), "Tiger's Tail"),
    ((1282, 759), 'Over the Rainbow'),
    ((1562, 978), 'Zoom'),
    ((1601, 1117), 'Rainbow'),
    ((1700, 1009), 'Busy Gully'),
    ((1770, 1028), 'Holy Cat'),
    ((2688, 808), 'Sunburst Chutes'),
    # c5.png: Tempest's second arm (OpenStreetMap: Tempest; the plan: "un-named, below T-bar Road"); Turtle Creek on to
    # Lift 4's base (the plan: down to 11,121 ft, where Tango Road starts); Creek Trail down to Fail Safe's foot (11,333 ft)
    ((2184, 914), 'Tempest'),
    ((2375, 953), 'Turtle Creek'),
    ((2123, 798), 'Turtle Creek'),
    ((2371, 736), 'Creek Trail'),
    # The Face's arrow on from the walking tunnel (OpenStreetMap has it on both sides too)
    ((2427, 1296), 'The Face'),
    ((2601, 1279), 'The Face'),
    # c4.png: Telestar down to Lift 4's midway, where Perfect Bowl starts
    ((2794, 546), 'Telestar'),
    # c7.png: the way across from Zip Trail to Zip Basin Street (OpenStreetMap: Zip Trail). Zip Trail itself runs on to
    # Lift 8's base, as drawn, and Tickler Gulch ends on it (the plan: 11,263 and 11,601 ft)
    ((3028, 866), 'Zip Trail'),
    # c8.png: "Zig-Zag Family Ski Zone"
    ((390, 1122), 'Zig-Zag'),
    ((414, 1394), 'Zig-Zag'),
    ((192, 1098), 'Zig-Zag'),
    # the cut lines' parts
    ((1580, 690), 'Cat Walk'),
    ((1633, 758), 'Mambo'),
    ((1520, 712), "Upper Richard's Run"),
    ((1625, 790), "Richard's Run"),
    ((2154, 949), 'Mambo'),
    ((2299, 1091), 'Home Run'),
    ((2412, 970), 'Lower Creek Trail'),
    ((2425, 1090), 'Tango Road'),
    ((1820, 678), 'South Blackjack'),
    ((1843, 687), 'Blackjack'),
    ((2680, 681), 'Perfect Bowl'),
    ((2637, 746), 'Scrub'),
]
UNNAMED = [
    ((624, 1565), 'the slope beside the Rainbow Magic Carpet, no name printed'),
]
CUTS = [
    # c1.png: at the foot of Cat Walk, its hairpin, Mambo sets off, and Richard's Run past it (the plan: Cat Walk 11,856
    # to 11,644 ft, Upper Richard's 11,816 to 11,702, Mambo from 11,652, Richard's Run from 11,633)
    ((1648, 758), (1570, 761)),
    ((1649, 797), (1573, 773)),
    # c5.png: Mambo ends and Home Run starts at Lift 2's line, a third of the way down it (OpenStreetMap; the plan:
    # 11,181 and 11,200 ft); Lower Creek Trail ends at Lift 4's base, where Tango Road starts (11,120 ft)
    ((2166, 956), (2234, 1006)),
    ((2430, 1035), (2426, 1022)),
    # c1.png: South Blackjack ends where North Blackjack joins it (11,603 ft), Blackjack goes on
    ((1833, 683), (1826, 681)),
    # c6.png: Perfect Bowl ends and Scrub starts where Fail Safe sets off (11,456 and 11,460 ft)
    ((2635, 749), (2674, 688)),
]

# gaps left open (GAPS [(NAME, (x, y))]: the middle of the gap, within 40 px)
GAPS = [
    # the two edges of a bowl or chute, and chutes beside each other: separate lines, not one round its top or foot
    ('Wild Child', (1874, 284)), ('Super Bowl', (2138, 440)), ('Our Bowl', (2381, 566)), ('No. 4 Headwall', (2482, 534)),
    ('Tickler', (3164, 441)), ('Rock Chutes', (3346, 334)), ('Rock Chutes', (3389, 395)), ('Rock Chutes', (3382, 521)),
    ('South Chutes', (2262, 548)), ('South Chutes', (2373, 684)), ('Our Bowl', (2399, 485)),
    ('North Chutes', (2616, 573)), ('North Chutes', (2424, 635)),
    ('Fail Safe Trees', (2413, 883)), ('Fail Safe Trees', (2586, 647)),
    ('Turtle Creek', (2297, 892)),  # its dashes end below Lift 6's and go on from the Poma's foot, higher up
]
