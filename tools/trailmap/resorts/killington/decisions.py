"""Naming decisions, keyed by points in map px (work/killington/map.png), so they survive a re-extraction:
pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail (a later entry overrides an earlier one). First
         the pieces lying along one trail of the person's review of last season's map (reviewed.json), then what was
         settled on crops of this map, this season's and last season's side by side.
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
import json
import os

REVIEWED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reviewed.json')))

CUTS = [
    # the summit: the two headwalls end where High Traverse and Great Northern cross their lines
    ((2620, 540), (2604, 486)),   # Cascade Headwall | Cascade
    ((2690, 510), (2686, 453)),   # Downdraft Headwall | Downdraft
    ((2560, 485), (2640, 486)),   # Great Northern | High Traverse, at Great Northern's square
    ((2499, 394), (2480, 381)),   # Bear Trax | Great Northern
    ((2900, 526), (2794, 534)),   # Home Run | Great Northern, where Great Northern's name ends on the line
    ((2691, 803), (2685, 729)),   # Downdraft's way over to Cascade | Flume
    ((2800, 830), (2888, 882)),   # Cascade | Cascade Runout
    # Bear Mountain and Skye Peak
    ((2265, 1250), (2265, 1273)),  # Vertigo Headwall | Vertigo
    ((1487, 1140), (1516, 1183)),  # Bear Claw | Shorty
    ((1477, 1308), (1504, 1216)),  # Upper Skyeburst | Shorty
    ((1515, 1420), (1505, 1385)),  # Shorty | Grizzly, where Skyeburst leaves
    ((1700, 880), (1583, 903)),    # Bear Cub's loop | Bear Trax
    # Snowshed
    ((2991, 1400), (3013, 1470)),  # Learn to Ski & Ride Area | Yodeler
    ((3255, 1572), (3166, 1472)),  # Yodeler | Idler
]

CHECKED = [((x, y), n) for x, y, n in REVIEWED] + [
    # new on this map: runs printed with a name and symbol of their own
    ((2569, 341), 'Cascade Headwall'), ((2598, 455), 'Cascade Headwall'),
    ((2595, 354), 'Downdraft Headwall'), ((2680, 446), 'Downdraft Headwall'),
    ((2889, 905), 'Cascade Runout'), ((2926, 1113), 'Cascade Runout'),
    # the second RIDGE RUN and SKYEBURST: last season's map printed them too, on lines the list left out
    ((3165, 660), 'Lower Ridge Run'), ((3114, 573), 'Lower Ridge Run'),
    ((1546, 1225), 'Middle Skyeburst'), ((1501, 1360), 'Middle Skyeburst'),
    # the summit
    ((2622, 530), 'Cascade'), ((2660, 680), 'Cascade'), ((2800, 822), 'Cascade'),
    ((2690, 520), 'Downdraft'), ((2705, 695), 'Downdraft'), ((2690, 800), 'Flume'),
    ((2670, 465), 'High Traverse'), ((2560, 484), 'Great Northern'), ((2560, 430), 'Great Northern'),
    ((2479, 334), 'Bear Trax'), ((2535, 443), 'FIS'),
    ((2700, 540), 'Home Run'), ((3050, 543), 'Great Northern'), ((2790, 534), 'Great Northern'),
    ((2689, 355), 'Catwalk'), ((2738, 490), 'Catwalk'),  # its blue lower part, from High Traverse to Double Dipper
    ((2358, 462), 'Helter Skelter'), ((2441, 404), 'Helter Skelter'), ((2481, 511), 'Escapade'),
    ((2640, 710), 'Escapade'), ((2824, 555), 'Double Dipper'), ((2985, 525), 'Powerline'), ((2878, 520), 'Reason'),
    ((2984, 949), 'Spillway'),
    # Snowdon and Ramshead
    ((3558, 860), 'Great Bear'), ((3604, 973), 'Great Bear'),  # its blue upper part (a square, no name), its foot
    ((3394, 960), 'Mouse Trap'), ((3420, 1023), 'Mouse Run'), ((3306, 1110), 'Mouse Run'),
    ((3456, 875), 'Bunny Buster'), ((3415, 1005), 'Bunny Buster'), ((3445, 950), 'Chute'),
    ((3323, 1118), 'Great Northern'), ((3490, 1104), 'Great Northern'), ((3650, 940), 'Great Northern'),
    ((3445, 765), 'Mouse Run'),  # both lanes through its park (last season's review)
    ((3340, 915), 'Conclusion'), ((3225, 942), 'Highline'),
    ((3310, 748), 'Full House'), ((4195, 857), 'Caper'), ((3970, 925), 'Caper'), ((4100, 1010), 'Easy Street'),
    # South Ridge and Skye Peak
    ((1737, 647), 'The Jug'), ((2012, 542), 'Escape'), ((1524, 822), 'Roundabout'), ((1708, 851), 'Roundabout'),
    ((2014, 640), 'Pipe Dream'), ((1990, 685), 'South Ridge Link'),
    ((1484, 870), 'Bear Cub'), ((1700, 880), 'Bear Trax'), ((1397, 917), 'Snowshed Crossover'),
    ((1566, 1041), 'Shorty'), ((1516, 1160), 'Shorty'), ((1500, 1205), 'Shorty'), ((1477, 1308), 'Shorty'),
    ((1487, 1140), 'Bear Claw'), ((1388, 930), 'Bear Claw'), ((1320, 930), 'Bear Claw'),
    ((1620, 1140), 'Upper Skyeburst'), ((1500, 1455), 'Grizzly'),
    ((1852, 1062), 'The Northway'), ((1780, 1164), 'The Northway'),
    ((1875, 1069), 'Dream Maker Headwall'), ((2032, 960), 'Dream Maker Headwall'),
    ((2478, 895), 'Old Superstar'), ((2463, 930), 'Old Superstar'),
    ((2519, 1135), 'Skyelark'), ((2535, 1045), 'High Road'), ((2120, 850), 'Upper Skyelark'),
    ((2045, 1130), 'Chunnel'), ((2144, 1530), 'Stitch Line'),
    ((2260, 1250), 'Vertigo Headwall'), ((2266, 1290), 'Vertigo'), ((2163, 1105), 'Panic Button'),
    ((1238, 1396), 'Skye Peak Liftline'), ((1100, 1401), 'Space Walk'), ((1250, 1425), 'Lower Wildfire'),
    ((1245, 2081), 'Lower Home Stretch'), ((1277, 2483), 'Valley Plunge'), ((1390, 2347), 'Valley Plunge'),
    # Snowshed and Sunrise
    ((2787, 1286), 'Highlander'), ((2810, 1295), 'Learn to Ski & Ride Area'), ((2993, 1418), 'Learn to Ski & Ride Area'),
    ((3090, 1510), 'Yodeler'), ((3230, 1560), 'Idler'), ((3027, 1371), 'Idler'),
    ((2545, 1440), 'Northbrook Trail'),  # its blue upper part on the resort's page: a square, no name
    ((447, 1179), 'Sunrise Trail'), ((280, 1310), 'Sunrise Trail'), ((443, 1284), 'Sun Dog'), ((209, 1264), 'Rendezvous'),
    ((455, 1241), 'Bear View'),
]
UNNAMED = [
    ((2306, 505), "a link from Pipe Dream's top to Bear Trax"),
    ((2390, 397), 'a link from Bear Trax to Helter Skelter'),
    ((2377, 1165), "a black loop off Bittersweet: a diamond, no name"),
    ((1424, 1104), 'a link from Bear Claw to Wildfire'),
    ((2370, 931), 'a link from Skyehawk to Superstar'),
    ((1104, 1065), "a link at the top of Devil's Fiddle"),
    ((2050, 1158), "a link from Great Eastern to Needle's Eye"),
    ((1950, 980), 'a link from Dream Maker Headwall to Upper Skyeburst'),
    ((1292, 2246), "a link across Great Eastern's bend"),
    ((2572, 1020), 'a link from Ovation to Superstar'), ((2557, 989), 'a link from Ovation to Superstar'),
    ((3728, 1357), 'a green way from Timberline to Easy Street: a circle and a park, no name'),
    ((3754, 1459), 'a green way from Timberline to Easy Street: a circle and a park, no name'),
    ((1583, 1010), "The Stash's blue line: the review marks The Stash as having no line"),
    ((1790, 900), "The Stash's blue line: the review marks The Stash as having no line"),
]
TRACED = [
    # through names set on two lines, in the gap of their line
    ('The Northway', [(1857, 1077), (1822, 1118), (1786, 1158)]),
    ('Old Superstar', [(2372, 839), (2403, 859), (2434, 876), (2462, 894)]),
    ('Snowshed Crossover', [(1474, 938), (1518, 972), (1558, 1012)]),
    ('Snowshed Crossover', [(1845, 1538), (1904, 1557), (1963, 1583)]),
    ('Bear Cub', [(565, 1371), (572, 1402), (582, 1430)]),
    ('Bear View', [(390, 1225), (420, 1230), (448, 1238)]),
    ("Racer's Edge", [(3180, 805), (3246, 864)]),
    ('Royal Flush', [(3060, 854), (3117, 810)]), ('Royal Flush', [(3325, 691), (3392, 661)]),
    ('Dream Maker Headwall', [(1883, 1065), (1950, 1019), (2017, 973)]),
    ('High Road', [(2431, 1209), (2402, 1269)]), ('High Road', [(2382, 1431), (2357, 1497)]),
    ('Northbrook Trail', [(2453, 1535), (2312, 1543)]),
    ('Vertigo Headwall', [(2216, 1127), (2234, 1172), (2252, 1217)]),
    ('Cascade Headwall', [(2573, 356), (2584, 394), (2594, 432)]),
    ('Downdraft Headwall', [(2614, 365), (2646, 404), (2677, 443)]),
    ('Helter Skelter', [(2429, 415), (2370, 456)]), ('High Traverse', [(2770, 396), (2697, 445)]),
    ('Lower Ridge Run', [(3126, 583), (3159, 650)]), ('Valley Plunge', [(1341, 2403), (1282, 2475)]),
    ('Great Northern', [(3662, 976), (3628, 995), (3600, 1013), (3570, 1043), (3547, 1077)]),  # Caper runs on there too
    ('Mouse Run', [(3534, 668), (3490, 713)]), ('Old Superstar', [(2462, 894), (2456, 911)]),
    # under a bridge or over one: the line goes on
    ('Snowshed Crossover', [(1646, 1083), (1691, 1123)]), ('Great Northern', [(3417, 876), (3467, 895)]),
    ('Great Northern', [(3580, 923), (3624, 925)]), ('Great Northern', [(3353, 1114), (3426, 1119)]),
]
