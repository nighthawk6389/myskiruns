"""Homewood's runs as its map prints them, read on zoomed tiles of the map with the drawn lines numbered over it
(tools/trailmap/line_tiles.py), in units of lines.UNIT px of the picture. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per lift, and Quail Face: (NAME, rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a
diamond, expert two diamonds.

Settled on the tiles and by OpenStreetMap's runs (work/homewood/osm.json, from tools/trailmap/osm_check.py fetch):
- A line stops at its run's name or symbol and goes on after it: each is carried through them. Lake Louise's name stands above its line and
  White Lightening's below, with no line on their other side: the stretch along the name.
- Quail Face, the bowl past the end of the Noonchester Traverse, has four names down it and no lines: the stretch down each, from its
  symbol. '55' Chutes has none of its own: the two diamonds of Quail Face. Lasky Lane is a name and a diamond by the lift, with no line
  either. Hobbit Land's name lies level in the trees, below its diamond: a marker there.
- Lower Lake Louise is the black line with a diamond on from Lake Louise. This edition prints no name at it; the one before (skimap.org's
  43085, 2022's and 2017's too) does, and OpenStreetMap has it.
- Kolby's divides below its name: two lines. Rainbow Ridge ends above the gondola's top, Homeward Bound goes down to Quail Village.
- Little Dipper begins at the short line above its name. Between two lines beside or across a name of two rows, points straight on.
- Not runs: two blue links with no name (across the foot of Lake Louise and Kolby's, and from Miner's Delight to Bonanza), the beginners'
  area with the South Carpet and its green circle, the lifts, the boundary.
"""

READING = {
    'quail-face': [
        ('Main Cirque', 'expert', [[[(95.3, 469.9), (100, 480), (106.5, 488), (113.5, 495.3), (118.3, 501.5), (129.7, 512.6),
            (137.5, 522.6)]]]),
        ("'55' Chutes", 'expert', [[[(153.8, 481.4), (156.5, 485.6), (161.4, 490.4), (163.8, 498), (167, 503), (172.8, 511.3),
            (178.3, 520.6)]]]),
        ("Wally's Folly", 'expert', [[[(192.9, 473.2), (196.1, 481.4), (199.2, 495.3), (202.4, 503), (204.2, 509.6), (205.1, 517.5),
            (209.3, 530), (211.7, 536.7)]]]),
        ('The Shoulder', 'black', [[[(256.1, 482), (262.8, 489), (269.7, 497.4), (275, 509.2), (278.3, 523), (278.8, 537),
            (278.5, 544.6)]]]),
    ],
    'ellis': [
        ('Noonchester Traverse', 'blue', [[(437.2, 415.3)]]),
        ('Third Creek', 'blue', [[(322.8, 487.3)]]),
        ('The Glades', 'blue', [[(367, 513.4)]]),
        ('Hobbit Land', 'black', [[[(427.4, 437.4)]]]),
        ('Hidden Vein', 'blue', [[(476.1, 417.1), [(473.3, 430.5), (470.9, 440.5)], (462, 476.9)]]),
        ('Second Creek', 'blue', [[(429.4, 531.3), (383.3, 620.4)]]),
        ('High Grade', 'blue', [[(585.5, 426.3)]]),
        ("Hoop's", 'blue', [[(645.8, 387.5), (641.2, 412)]]),
        ('Ego Alley', 'black', [[(713.9, 368.1), (632.6, 426.2)]]),
        ('Lower Ego Alley', 'blue', [[(498.4, 575.1), (408.7, 658.5)]]),
        ('Blow Off', 'black', [[(500.9, 502.1)]]),
        ('Show Off', 'black', [[(477.2, 535.2)]]),
        ('White Lightening', 'black', [[(747.4, 381.2), [(735, 391.7), (725, 394.4), (711.7, 398.9), (697.2, 404.4), (686.1, 408.9)]]]),
        ('Dutch Treat', 'black', [[(759.7, 421.7), (621, 485)]]),
        ('Big Dipper', 'black', [[(692.9, 488.2)]]),
        ('Little Dipper', 'black', [[(668.3, 480.2), [(661.7, 492.2), (656.1, 498.3), (648.3, 504.4), (640.2, 509.1)], (625.4, 527.6)]]),
        ('Ivory Face', 'black', [[(760.1, 476.9), (598.1, 561.8)]]),
        ("Cassandra's Crossing", 'blue', [[(547.6, 566.9)]]),
        ('Smooth Cruise', 'blue', [[(764.3, 547.8), (578.1, 624.4)]]),
    ],
    'old-homewood-express': [
        ('Rainbow Ridge', 'green', [[(771.3, 366.4), (803.3, 553.9)]]),
        ('Lake Louise', 'blue', [[[(864.1, 381.3), (868.7, 383.9), (879.4, 387.6), (885.8, 388.9), (891.1, 391.1), (897.2, 393.1),
            (906.4, 395.3), (910.6, 396.1)], (983.5, 430.6)]]),
        ('Lower Lake Louise', 'black', [[(1130.2, 507.6)]]),
        ("Kolby's", 'blue', [[(900.2, 415.9), (995.1, 490.6)], [(1005.7, 478.8)]]),
        ('Nugget', 'black', [[(1049.2, 496.5), (1101.9, 530)]]),
        ('Juniper', 'black', [[(1030.7, 520), (1085.2, 566.1)]]),
        ("Miner's Delight", 'blue', [[(819.9, 415.5), (1006.7, 537)]]),
        ('Bonanza', 'blue', [[(842.2, 479.7), (979.7, 607.9)]]),
        ('Lasky Lane', 'black', [[[(855.2, 514.4), (860, 524.1), (866.1, 533.9), (873.3, 541.7), (878.9, 553.3), (886.1, 565)]]]),
        ("Pot O' Gold", 'blue', [[(1079, 599.7), (1037.5, 735.6)]]),
        ('Wash Pan', 'blue', [[(1010.6, 711.7)]]),
        ("Gilbert's Gulch", 'black', [[(871.2, 662.8)]]),
        ('Woody Fellers', 'black', [[(884.1, 606.1), (954.6, 710.4)]]),
    ],
    'gondola': [
        ('Upper Homeward Bound', 'green', [[(713.4, 641.7), (651.8, 671.1)]]),
        ('Homeward Bound', 'green', [[(605.5, 701.1), (230.3, 741.8)]]),
        ('Tailings', 'blue', [[(804.8, 694.1)]]),
        ('Shaft', 'blue', [[(815.6, 749.8)]]),
        ("Jimmy's Run", 'black', [[(734.3, 744.3), (795.6, 813)]]),
        ('Ore Car', 'blue', [[(874, 828.5), [(768, 946.5)], (624.7, 1002.9)]]),
        ('Last Resort', 'blue', [[(730.5, 847.2)]]),
        ('Cradle', 'blue', [[(626.9, 802.9)]]),
        ('Chute', 'blue', [[(599.8, 750.2), (557.7, 781)]]),
        ('Glory Hole', 'black', [[(638.2, 835.1), [(641.3, 868), (642.5, 877)], (657.9, 934.7)]]),
        ('Race Course', 'black', [[(549.9, 866.2), [(540, 901), (537, 912)], (528.6, 938.1)]]),
        ('The Face', 'black', [[(482.2, 869.9), [(477.4, 898.2), (475.8, 912)], (461, 953.9)]]),
        ('Lombard Street', 'blue', [[(405, 863.7)]]),
        ('Northern Return', 'blue', [[(457.7, 754.9)]]),
        ('Cedar Ridge', 'black', [[(399.3, 741.2)]]),
    ],
    'quail': [
        ('Overload', 'green', [[(349.8, 615.7)]]),
        ('Short Cut', 'blue', [[(316.6, 644.6)]]),
        ('Drainpipe', 'black', [[(257.4, 640.6), (288.7, 685.7)]]),
        ('Jug Handle', 'blue', [[(155.6, 639.5)]]),
        ('Sunnyside', 'blue', [[(160.4, 653.4), (55.7, 727.5)]]),
        ('Prospector', 'blue', [[(141.3, 662.5), (87.6, 734.6)]]),
        ("Martin's Lane", 'blue', [[(191.7, 662.7), (140.6, 740.8)]]),
        ('Mighty Fine', 'blue', [[(211.2, 691.8), (175.9, 742.4)]]),
        ('El Capitan', 'blue', [[(226, 640.8), (227, 723.9)]]),
        ('Double Trouble', 'black', [[(234.7, 788.8)]]),
        ('Exhibition', 'black', [[(196, 769), (186.1, 861.6)]]),
        ('Spillway', 'black', [[(117.9, 779.4), (137.3, 861.4)]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
