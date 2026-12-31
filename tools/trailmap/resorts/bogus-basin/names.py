"""Bogus Basin's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in quarters of the page's points (lines.py, UNIT). prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per lift, as the resort's trail report lists them, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a
circle, blue a square, black a diamond, expert two diamonds.
UNNAMED: the drawn lines that are no run of the list.

Settled on the tiles, and by which runs meet where in OpenStreetMap (osm_check.py topo):
- Strokes under two names are cut in lines.py (CUTS): Bonanza ends and Lower Bonanza begins where the Grooming Trail leaves
  (OpenStreetMap), and Lower Majestic where the same trail crosses Majestic; Comeback begins where Lower Majestic comes in
  (OpenStreetMap); Paradise turns into Lower Paradise where the Paradise Cat Track comes in (OpenStreetMap); Upper Triumph into
  Triumph where Matchless comes in; Snoozer ends on Wake Up Jim, whose name the stroke goes on under.
- Shaker Ridge goes on below the two lower patches of freestyle terrain: the trail report names them Middle Shaker Ridge and Lower
  Shaker terrain parks, and OpenStreetMap has the run down to the Bogus Creek Trail.
- Sleepy Hollow is printed three times: on the run from the parking lot, on its last stretch below Lazy Mary's crossing, and on the
  way over from Smuggler, which OpenStreetMap and the trail report call Sleepy Connector. The map's name is kept.
- Silver Queen begins at Pioneer Lodge: the green line under its sign and the one along the parking lot lead on to it alone
  (OpenStreetMap starts it there), and Lulu leaves it.
- Wildcat is printed on the black line and on the band of arrows that comes down to it from the Cabin Traverse.
- Lightning's lower end goes both ways round a stand of trees.
- Cabin Traverse is printed on both sides of Shafer Butte: one band, round the ridge's end.
- The names beside a green tree sign (tree skiing) and Pine Creek Bowl have no line: a marker at the symbol. The Triangle is printed
  twice; the app marks the upper one.
"""

READING = {
    'deerpoint': {
        'Alpine': ('blue', [[(729.3, 126.3)]]),
        'Showcase': ('blue', [[(739.8, 184.8)]]),
        'Shaker Ridge': ('blue', [[(827.0, 65.2), (814.6, 116.4), (814.2, 218.3), (874.8, 311.3)]]),
        'Playground': ('blue', [[(840.3, 72.1), (840.2, 117.2)]]),
        'Claim Jumper': ('blue', [[(876.6, 75.1), (858.4, 129.1)]]),
        'Cascade': ('black', [[(770.1, 193.9)]]),
        "Mike's Mambo": ('blue', [[(781.3, 222.6)]]),
        'Mambo Meadows': ('blue', [[(791.8, 246.4)]]),
        'Sunset': ('blue', [[(795.3, 276.6)]]),
        'Northslope': ('blue', [[(878.0, 264.9)]]),
        "Lando's Mojo": ('black', [[(914.2, 212.2)]]),
        'Widowmaker': ('black', [[(938.1, 237.5)]]),
        'Upper Ridge': ('blue', [[(936.1, 124.8)]]),
        'Lower Ridge': ('blue', [[(948.0, 286.6)]]),
        'Bowl': ('black', [[(993.8, 286.1)]]),
        'Sourdough': ('blue', [[(1036.5, 266.5)]]),
        "Stewart's Bowl": ('blue', [[(1024.7, 305.3)]]),
    },
    'coach': {
        "Coach's Corner": ('green', [[(1154.7, 265.8)]]),
        'Ida Belle': ('blue', [[(1133.5, 267.5)]]),
    },
    'morningstar': {
        'Bogus Creek Trail': ('green', [[(857.6, 331.5)]]),
        'Pioneer Trail': ('green', [[(846.7, 374.7)]]),
        'Connector': ('green', [[(837.6, 376.6)]]),
        'Sunshine': ('green', [[(791.8, 347.4)]]),
        'Silver Queen': ('green', [[(915.3, 451.2), (991.2, 436.0), (935.1, 415.2)]]),
        'Lulu': ('green', [[(944.0, 429.5)]]),
        'Morning Star': ('blue', [[(888.2, 389.3)]]),
        'Hogsback': ('blue', [[(905.6, 394.7)]]),
    },
    'superior': {
        'Shindig': ('blue', [[(606.1, 241.5)]]),
        'Independence': ('blue', [[(675.4, 274.8)]]),
        'Blackbird': ('black', [[(705.1, 284.3)]]),
        'Corn Patch': ('black', [[[(631.7, 215)]]]),
        'Tiger': ('expert', [[(586.9, 306.6)]]),
        'Liberty': ('expert', [[(604.5, 332.0)]]),
        'Last Chance': ('expert', [[(630.5, 359.2)]]),
        'Power Line': ('expert', [[(718.3, 360.1)]]),
        "Omar's Inspiration": ('expert', [[(760.5, 386.4)]]),
        "Greenie's Run": ('expert', [[(812.0, 431.2)]]),
        'Tempest': ('expert', [[(814.3, 551.3)]]),
        'Majestic': ('black', [[(556.2, 486.4)]]),
        'Lower Majestic': ('black', [[(613.4, 671.1)]]),
        'Bonanza': ('blue', [[(613.5, 484.0)]]),
        'Lower Bonanza': ('blue', [[(615.2, 633.9)]]),
        'Comeback': ('blue', [[(753.3, 713.3)]]),
        'Night Hawk': ('black', [[(665.4, 551.4)]]),
        'Upper Triumph': ('black', [[(689.1, 490.5)]]),
        'Triumph': ('black', [[(697.5, 635.4)]]),
        'Matchless': ('black', [[(738.9, 508.4)]]),
        'Sunbeam': ('black', [[(765.6, 614.1)]]),
        'Superior': ('black', [[(826.0, 659.1)]]),
        'War Eagle': ('black', [[(861.0, 587.2)]]),
        'War Eagle Cat Track': ('black', [[(888.6, 523.5)]]),
        'Lodge Cat Track': ('blue', [[(793.8, 499.1)]]),
        'Night Hawk Cut-Off': ('blue', [[(624.9, 595.1)]]),
        'Grooming Trail': ('blue', [[(570.5, 677.3)]]),
        'Mid-Paradise Cut-Off': ('blue', [[(524.1, 504.7)]]),
        'Paradise Cat Track': ('blue', [[(435.1, 599.9)]]),
        'The Triangle': ('black', [[[(503, 483.3)]], [[(470, 541)]]]),
        'Smuggler': ('blue', [[(932.5, 607.8)]]),
        'Smuggler Cut-Off': ('blue', [[(904.3, 658.5)]]),
    },
    'bitterroot': {
        'Buttercup Trail': ('green', [[(1183.0, 551.0)]]),
        'Shamrock': ('green', [[(1186.2, 626.5)]]),
        'Sleepy Hollow': ('blue', [[(974.3, 545.2), (1076.1, 622.8)], [(948.6, 516.9)]]),
        'Snoozer': ('blue', [[(959.7, 600.2)]]),
        'Wake Up Jim': ('blue', [[(954.7, 616.2), (1044.1, 646.8)]]),
        'Lazy Mary': ('blue', [[(1026.8, 565.4)]]),
        'Nitro': ('black', [[(1081.5, 545.3)]]),
        'Bitterroot Basin': ('blue', [[(1098.2, 559.2)]]),
        'B-2': ('blue', [[(1121.7, 556.4)]]),
        'B-3': ('blue', [[(1143.1, 589.4)]]),
        'Bear Paw': ('black', [[(1070.9, 587.7)]]),
    },
    'pinecreek': {
        'Nugget Cat Track': ('blue', [[(440.2, 202.2)]]),
        'Cabin Traverse': ('blue', [[(606.9, 386.1), (471.0, 240.9)]]),
        "Emery's Bowls": ('black', [[[(427.5, 221.3)]]]),
        'Upper Nugget': ('blue', [[(266.2, 271.6)]]),
        'Easy Way Down': ('blue', [[(39.0, 510.1)]]),
        'Second Chance': ('black', [[(132.1, 464.4)]]),
        'Lower Nugget': ('black', [[(193.3, 439.5)]]),
        "Mary's Ridge": ('black', [[(255.9, 395.5)]]),
        'Buckhorn': ('black', [[[(100, 501)]]]),
        'Eureka': ('black', [[[(162.5, 438)]]]),
        'Deadwood': ('black', [[[(223.5, 402)]]]),
        'Utopia': ('expert', [[(357.0, 354.9)]]),
        'Wildcat': ('black', [[(332.1, 424.3)], [(437.7, 307.0)]]),
        'Lightning': ('expert', [[(339.3, 446.7)], [(257.4, 481.6)]]),
        'Pine Creek Bowl': ('expert', [[[(470.3, 425.5)]]]),
        'Upper Paradise': ('black', [[(517.8, 453.6)]]),
        'Lucky Friday': ('expert', [[(309.0, 541.0)]]),
        'Paradise': ('blue', [[(371.5, 572.0)]]),
        'Lower Paradise': ('blue', [[(209.1, 589.2)]]),
        'Good Enough': ('blue', [[(158.1, 647.2)]]),
        'Mother Lode': ('black', [[[(213.5, 576)]]]),
        'Stump Bowl': ('black', [[[(439.5, 576.5)]]]),
    },
}

UNNAMED = [
    ((943.0, 489.0), 'a link from the parking lot to Smuggler, with no name on the map'),
    ((1125.0, 229.0), 'Uphill Skin Track: a way up, no run; the resort leaves it out of its count of trails'),
]


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
