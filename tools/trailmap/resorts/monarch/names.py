"""Monarch Mountain's runs as its three maps print them, read on zoomed tiles of each with the found lines numbered over it
(tools/trailmap/line_tiles.py), in units of lines.UNIT px of each picture. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per map, (NAME, rating, [line, ...]). A rating is the printed symbol's, which is the line's colour: green a circle, blue a
square, black a diamond, expert two diamonds, park the orange pill.

Settled on the tiles, by the 2021 edition (skimap.org, map 21214) and by OpenStreetMap's runs (tools/trailmap/osm_check.py topo):
- A line stops at its run's symbol and name and goes on after them; it passes under a chair's line, and a tree or two.
- Skywalker, Sleepy Hollow and Glade are one row of green arrows from the Panorama chair to the base. Skywalker turns into Sleepy Hollow at
  the hairpin by the Pioneer chair's top, and Sleepy Hollow into Glade at the corner where Christmas Tree and Freeway meet it, as in
  OpenStreetMap. No other name stands on the arrows below Glade's: they are Glade's down to the base, as in 2021.
- The hook from Roundabout's line up to the arrows, with two small arrows of its own, is Sleepy Hollow's way from the Garfield chair.
- The black line from the Garfield chair's top over Lobo's and Zorro's is Christmas Tree's beginning; its end forks round a stand of trees.
- Lower Tango forks below its name, Berry's, Ramble On, Ambush and Riches above theirs.
- White Pine's line goes on past the sign of a walker with skis to its arrowhead, where North Star Glades begins (OpenStreetMap ends it
  there too).
- Quickdraw and Mirkwood Basin's eight have a symbol and a name down the slope and no line: the stretch from the one along the other.
- Ricochet, Tilt and Steel City are orange bands: the line down the middle of each.
- Geno's Meadow, Sunset Glades and North Star Glades are a name in the trees: a marker at the diamond.
- The Mirkwood map repeats the runs by the Breezeway chair. Doc's Run has its line there and no name.
- The black arrows with such a sign, or a skater's, and no run's name (to Curecanti, up Mirkwood, back to the lifts) are not runs.
"""

READING = {
    'front': [
        ('Skywalker', 'green', [[(554.5, 76.7), (494.1, 85.4), ((331.0, 101.0), (236.2, 132.6))]]),
        ('Curecanti', 'black', [[(198.8, 115.6), (145.2, 145.8)]]),
        ('KC Cutoff', 'green', [[(250.5, 133.6), (372.6, 141.5)]]),
        ('Quickdraw', 'blue', [[[(320.2, 106.4), (318.4, 112.0), (315.5, 121.0), (312.2, 131.0)]]]),
        ('Short-N-Sweet', 'blue', [[(419.0, 94.7), (417.1, 147.1)]]),
        ('Turbo', 'blue', [[(490.5, 99.6), (465.2, 151.1)]]),
        ('Mirage', 'black', [[(537.0, 104.7), (536.3, 175.2), (555.8, 256.1), (591.5, 287.9)]]),
        ('Sheer-Rocko', 'black', [[(568.8, 90.6), (575.8, 188.5), (593.4, 233.1)]]),
        ('High Anxiety', 'black', [[(624.7, 108.3), (600.8, 209.4)]]),
        ("J.R.'s", 'black', [[(661.5, 135.2), (631.9, 202.6)]]),
        ('Zipper', 'black', [[(682.1, 154.5), (654.5, 227.2)]]),
        ('Dire Straits', 'black', [[(701.1, 183.1), (657.2, 231.2)]]),
        ('Great Divide', 'blue', [[(612.8, 84.6), (735.0, 121.5)]]),
        ('Ticaboo', 'blue', [[(727.0, 130.8), (691.9, 254.9)]]),
        ('Picante', 'black', [[(742.8, 175.1), (758.6, 221.2)]]),
        ('Snowburn', 'blue', [[(788.3, 147.7), (725.6, 285.7)]]),
        ('Roundabout', 'green', [[(270.7, 160.9), (217.8, 164.1), (133.9, 153.3), (79.0, 217.5)]]),
        ('Powderline', 'blue', [[(130.8, 168.6), (109.6, 216.3)]]),
        ('Short Circuit', 'black', [[(184.9, 182.8), (133.9, 222.9)]]),
        ('Romp', 'blue', [[(203.0, 172.8), (156.9, 232.9)]]),
        ('Tango', 'black', [[(269.8, 168.0), (213.7, 254.5)]]),
        ('Kanonen', 'black', [[(304.0, 181.3), (267.3, 226.6), (237.9, 259.9)]]),
        ('Examiner', 'black', [[(322.1, 175.2), (312.6, 283.4), (294.6, 373.3), (299.5, 399.3)]]),
        ('Lobo', 'black', [[(350.8, 176.5), (334.1, 212.7)]]),
        ('Zorro', 'black', [[(358.3, 178.0), (356.9, 230.6)]]),
        ('Christmas Tree', 'black', [[(337.3, 157.5), (370.9, 168.7), (442.4, 244.1)], [(440.8, 280.7)]]),
        ('Cleanzer', 'black', [[(279.5, 255.0), (264.8, 275.5), (221.1, 331.2)]]),
        ('Ajax', 'black', [[(292.8, 276.1), (247.8, 357.4)]]),
        ('Toddler', 'blue', [[(163.1, 243.6), (177.3, 302.0)]]),
        ('Sidewinder', 'green', [[(107.8, 285.4), (163.8, 315.7)]]),
        ('Drifter', 'green', [[(97.6, 305.8), (152.0, 330.9)]]),
        ('Ricochet', 'park', [[[(80.5, 327.0), (94.0, 328.5), (106.4, 331.4), (127.0, 339.5), (148.0, 350.5), (165.5, 358.0)]]]),
        ('North Forty', 'blue', [[(88.1, 355.8), (179.6, 391.4)]]),
        ('Tele Alley', 'blue', [[(86.7, 385.8), (199.0, 428.0)]]),
        ('Lower Tango', 'green', [[(184.3, 345.7), (246.0, 430.1)], [(259.1, 407.9), (301.4, 435.5), (330.3, 464.0)]]),
        ('Gunbarrel', 'black', [[(43.4, 401.4), (153.9, 481.4)]]),
        ('Sleepy Hollow', 'green', [[((250.0, 144.7), (236.2, 132.6)), (370.7, 153.2), ((459.2, 190.7),
            (475.2, 275.0))], [(280.8, 158.7), [(286.4, 156.9), (290.0, 156.3), (298.5, 151.3)]]]),
        ('Serendipity', 'green', [[(493.6, 214.2), (520.1, 260.0)]]),
        ('Pinball', 'black', [[(502.1, 202.1), (539.7, 251.4)]]),
        ('Tenderfoot', 'green', [[(489.4, 258.5), (557.2, 290.7), (604.3, 311.6)]]),
        ('Glade', 'green', [[((487.8, 282.0), (475.2, 275.0)), (544.8, 303.7)]]),
        ('Rookie', 'green', [[(510.6, 315.1), (556.5, 318.1)]]),
        ('Little Jo', 'green', [[(490.9, 340.8), (503.5, 404.4)]]),
        ('Beeline', 'blue', [[(512.2, 329.1), (556.1, 362.9)]]),
        ('Tilt', 'park', [[[(561.5, 388.0), (553.4, 394.2), (543.6, 401.5), (530.6, 412.5)]]]),
        ("Berry's", 'blue', [[(378.3, 275.4)], [(411.8, 322.8), (335.3, 379.9), (301.3, 407.3)]]),
        ('Freeway', 'blue', [[(457.8, 306.6), (400.2, 419.6)]]),
        ('Snowflake', 'green', [[(420.5, 432.2), (380.4, 472.6)]]),
        ('Butterfly', 'green', [[(438.0, 438.4), (416.0, 475.5)]]),
        ('Outback', 'black', [[(904.3, 166.6), (818.9, 210.5)]]),
        ('Shagnasty', 'blue', [[(939.3, 170.6), (820.7, 245.2)]]),
        ("B's Bash", 'black', [[(900.1, 226.2), (754.1, 302.1)]]),
        ("Upper Hall's Alley", 'black', [[(965.2, 188.8), (928.0, 220.4), (854.9, 287.4)]]),
        ("Doc's Run", 'blue', [[(867.6, 297.3), (814.3, 307.4), (692.9, 335.6)]]),
        ("Lower Hall's Alley", 'blue', [[(761.1, 339.6), (612.4, 412.8), (531.4, 453.1)]]),
        ('Little Mo', 'blue', [[(983.8, 186.6), (837.6, 330.9), (548.6, 489.8)]]),
        ('Ramble On', 'blue', [[(1055.5, 204.0), (920.2, 363.0), (662.6, 456.4)], [(1015.4, 222.8)]]),
        ('Steel City', 'park', [[[(763.0, 378.6), (732.4, 394.6), (712.0, 408.0), (696.0, 418.0), (680.0, 430.6), (658.0, 450.4),
            (638.0, 466.0), (622.6, 476.0)]]]),
        ("Geno's Meadow", 'black', [[[(732.0, 456.6)]]]),
    ],
    'noname': [
        ('Great Divide', 'blue', [[(999.5, 151.4), (857.6, 205.0)]]),
        ('Wapiti', 'blue', [[(353.3, 244.8), (227.0, 314.3)]]),
        ('Bonanza', 'blue', [[(256.7, 393.1), (502.9, 587.8)]]),
        ('Ambush', 'blue', [[(378.1, 284.6), (498.9, 511.4)], [(350.3, 292.1)]]),
        ('Buckhorn', 'black', [[(439.1, 261.1), (537.3, 396.8), (608.0, 534.0), (678.7, 586.6)]]),
        ('Prospector', 'blue', [[(473.1, 248.0), (525.3, 251.3), (664.5, 263.1), (802.6, 271.6)]]),
        ('Eureka', 'blue', [[(562.5, 287.8), (697.4, 452.4)]]),
        ('Snowblind', 'blue', [[(680.2, 311.1), (769.4, 442.9)]]),
        ('Riches', 'blue', [[(753.4, 307.2), (812.5, 417.0)], [(767.9, 295.0)]]),
        ('Mule Train', 'blue', [[(885.7, 256.7), (947.8, 367.0), (822.7, 485.2)]]),
        ('White Pine', 'black', [[(931.7, 279.5), (1037.2, 323.8), (1093.5, 351.6)]]),
        ('Sunset Glades', 'black', [[[(184.5, 431.8)]]]),
        ('North Star Glades', 'black', [[[(1010.6, 424.6)]]]),
    ],
    'mirkwood': [
        ('Southbound', 'black', [[[(366.3, 135.5), (361.0, 138.8), (350.5, 144.2), (340.0, 149.6)]]]),
        ('Mirkwood Bowl', 'expert', [[[(438.9, 123.2), (442.8, 129.5), (450.0, 147.0), (457.3, 165.0)]]]),
        ('Orcs', 'expert', [[[(532.2, 129.6), (531.6, 134.5), (530.3, 143.2)]]]),
        ('Mirkwood Trees', 'expert', [[[(407.1, 158.8), (415.0, 165.0), (430.0, 178.3), (444.5, 191.5)]]]),
        ('Staircase', 'expert', [[[(381.6, 214.2), (389.5, 220.8), (397.5, 227.8), (405.3, 234.8)]]]),
        ('Lodgeview', 'expert', [[[(298.8, 237.7), (293.4, 241.0), (283.5, 247.7), (273.4, 254.4)]]]),
        ('East Trees', 'expert', [[[(335.9, 253.6), (339.6, 261.0), (346.0, 271.0), (352.8, 281.2)]]]),
        ('Elation Ridge', 'expert', [[[(680.9, 248.9), (686.4, 254.4), (697.7, 265.8), (709.0, 277.0)]]]),
        ('Outback', 'black', [[(89.4, 144.8), (25.3, 177.7)]]),
        ('Shagnasty', 'blue', [[(124.3, 149.0), (40.9, 204.6)]]),
        ("B's Bash", 'black', [[(85.1, 204.5), (9.5, 249.9)]]),
        ("Upper Hall's Alley", 'black', [[(150.2, 167.2), (113.0, 198.7), (40.0, 265.7)]]),
        ("Doc's Run", 'blue', [[(52.6, 275.7), (9.6, 284.4)]]),
        ('Little Mo', 'blue', [[(168.8, 164.8), (80.0, 276.8)]]),
        ('Ramble On', 'blue', [[(240.5, 182.4), (109.8, 339.6)], [(200.4, 201.1)]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
