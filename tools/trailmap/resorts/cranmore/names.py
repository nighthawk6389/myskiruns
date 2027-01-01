"""Cranmore's runs as its map prints them, read on zoomed tiles of the map with the found lines numbered over it
(tools/trailmap/line_tiles.py), in units of 1.5 px of the image (lines.py). prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per lift it is skied from, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a
diamond; the three names without one (East Branch, K1, Competition Slope, whose sign is a race gate) are their letters' blue, and Gentoo
Lane, in black letters without a symbol, is the trail report's green. 'park' is an orange line.

Settled on the tiles, by the 2023-24 PDF's strokes and by OpenStreetMap's runs (tools/trailmap/osm_check.py topo):
- Three lines start side by side at the top of the Lookout Triple: North Conway's, left of the lift; Hurricane's, which passes under it
  twice; and the short one by the first letter of Split Decision's name, which ends where Middle's name begins.
- The one blue stroke down the right side is two runs': Lower East Slope's as far as Lower Schneider's end, Upper Tommy's Trail's below.
- The green line from the foot of Upper Beginner's Luck is the top of Outta Luck, which Snow Train runs into.
- Lower Gibson begins where the Schneider Triple crosses Gibson, and its last piece goes down to that lift from the circle.
- South Slope has two tops, and Gentoo two ways out at its foot.
- K-Connector, K1, East Branch, Southway, Quick Way, Lower Tommy's Trail and Rockhopper are a name and no line: the stretch of open
  slope they name, along the letters. K1, which the trail report leaves out, is the gap in the trees under its two letters, from
  Kandahar to Rattlesnake.
- Gibson Chutes Glades are the four numbered openings below Gibson, with one name: a line down the middle of each.
- Seven glades (a diamond and a name in the trees), Beginner Basin and Gentoo Lane have no line: markers.
- Not runs: the purple dashes (uphill routes, Mountain Road among them), "Race Finish", the moguls' blue marks.
"""

READING = {
    'lookout-triple': {
        'Kandahar': ('blue', [[(437, 181.2), [(354.2, 196.7), (323.8, 206.5), (315.8, 208.5)], (293.7, 215.8), (222.4, 248)]]),
        'K1': ('blue', [[[(361.7, 195.8), (362.6, 201.7), (365.8, 205.8), (369.5, 208)]]]),
        'K-Connector': ('blue', [[[(341, 220.8), (330, 224.6), (307, 226), (285, 227), (279.5, 226.2)]]]),
        'Rattlesnake': ('blue', [[(407.9, 193.8), [(389.2, 202.5), (351.7, 215.8), (345, 219.7)], (342, 229.5)]]),
        'Skimeister': ('blue', [[(429.3, 198.3), (278.1, 271.3)]]),
        'Arlberg': ('blue', [[(483.1, 178.2), (412.1, 222.8), (271, 316.5)]]),
        'Jughandle Glade': ('black', [[(344.1, 254.7), (332.6, 259.2), [(312, 273.7), (289.9, 286)]]]),
        'North Conway': ('black', [[(506, 175.8), (439.3, 219.8), (328.7, 337.3)]]),
        'Hurricane': ('black', [[((507.1, 179.6), (518.6, 171.5)), [(473.5, 206.3)], (456.1, 239.5), (384.5, 323.5)]]),
        'Black Forest Glades': ('black', [[[(192.9, 286.5)]]]),
        'Pipe Line Glades': ('black', [[[(263.8, 294.6)]]]),
        'Lower Kandahar': ('black', [[(151.5, 296.5), (29.2, 414.6)]]),
        'Bandit': ('blue', [[(187.2, 319.9), (238.9, 400.5)]]),
        'Tree Meister Glades': ('black', [[[(120, 328.7)]]]),
        'Lower Skimeister': ('blue', [[(166.3, 376), (82.5, 531.2)]]),
        'Lower Arlberg': ('blue', [[(204.2, 418.2), (111.5, 485.4)]]),
        'Lower Hurricane': ('blue', [[(307.6, 388.1), (230.1, 483)]]),
        'Evergreen': ('blue', [[(185.7, 494.3), (109.5, 543.8)]]),
    },
    'skimobile-express': {
        'Split Decision': ('black', [[[(521.3, 172.6), (517.3, 179.6)], (474.6, 245.5), (479.7, 266.8)]]),
        'Red Pine Glades': ('black', [[[(541.2, 226.7)]]]),
        'Middle': ('black', [[[(492, 264.6), (486, 274), (480, 283.5)], (451.8, 340)]]),
        'The Ledges': ('black', [[(558.3, 222.7), (489.9, 335.2)]]),
        'Zip Trail': ('blue', [[(353.5, 391), (298.1, 461.6)]]),
        'Competition Slope': ('blue', [[(391.8, 387), (322.1, 502.6)]]),
        'North Slope': ('blue', [[[(420.8, 393.4), (419.5, 396.5)], (401.6, 437.7), (327.8, 591.7), [(302.5, 646.7), (297.5, 655)]]]),
        "Morton's 60": ('park', [[(393.9, 500.5)]]),
        'Southway': ('blue', [[[(492, 390), (497.5, 396.5), (517, 419), (522, 423)]]]),
        'Quick Way': ('blue', [[[(502.6, 381), (508.5, 387), (533, 408), (541, 414.5)]]]),
        'The Alley': ('blue', [[[(477, 434), (475, 438)], (466.1, 453), (420.3, 557.8), [(406.5, 592.5), (404, 598)]]]),
        'Quad Chute': ('blue', [[[(284.5, 502), (285.8, 505.2)], (301.5, 556.3)]]),
    },
    'schneider-triple': {
        'Easy Street': ('green', [[(621.4, 181.6), (800.8, 250.1)]]),
        'East Slope': ('blue', [[(599.8, 189.3), (636.4, 207.8), (751, 247.2)]]),
        'Schneider': ('blue', [[(581.9, 202.9), (602.3, 216.2), [(614.2, 220), (619.2, 223.3), (648, 239.2)], (688.4, 280.7), (748.3, 323.8)]]),
        'East Branch': ('blue', [[[(706, 232), (699, 240), (690.5, 247.7), (682, 256), (678, 261)]]]),
        'Gibson Pitch': ('black', [[(710.6, 245.9), (767.3, 299.5)]]),
        'Redline Glade': ('black', [[(695.6, 268.7), (762.4, 316.5)]]),
        'Artist Falls': ('blue', [[(666.2, 278.9), (718.2, 384.8)]]),
        'Koessler': ('black', [[(582.2, 239.5), (633.1, 358)]]),
        'Lower East Slope': ('blue', [[[(795.5, 296), (798.5, 299.4)], (848.1, 358.6), ((853.2, 396.1), (854, 403))]]),
        'Lower Schneider': ('blue', [[[(792, 337.5), (794.2, 340.3), (805.8, 350), (815.8, 359.2), (820.8, 367.5), (826.7, 377.5), (832.5, 389.2)], (841.5, 395.9)]]),
        'Gibson': ('green', [[(786.7, 353.9), (764.2, 420.5)]]),
        'Gibson Chutes Glades': ('black', [
            [[(791.7, 386.7), (803.3, 394.2), (813.3, 400), (822.5, 406.7), (830.8, 414.2), (838.3, 421.7), (846.7, 428.3)]],
            [[(789.2, 395.8), (800, 404.2), (808.3, 410), (818.3, 418.3), (828.3, 430.8), (836.7, 437.5), (842, 442.5)]],
            [[(776.7, 406.7), (787.5, 415.8), (795, 421.7), (805, 428.3), (815, 435), (824.2, 441.7), (831, 449)]],
            [[(773.3, 424.2), (779.2, 429.2), (786.7, 436.7), (796.7, 443.3), (807.5, 450.8), (818.3, 458.3), (827.5, 465)]],
        ]),
        "Upper Tommy's Trail": ('blue', [[((853.9, 414), (854, 403)), (831.7, 521.1)]]),
        'Triple Shot': ('green', [[(787.6, 472.3), [(798.5, 478), (806, 480.5), (815, 482.5)], (828.1, 485.2)]]),
        "Jimmy's Run": ('blue', [[(705.9, 374), (678.6, 401.5), (576.5, 413.3)]]),
        'Lower Koessler': ('blue', [[[(685, 402), (690.5, 404.2)], (746.8, 443.5)]]),
        'The 38 Terrain Park': ('park', [[(711.5, 431.3)]]),
        'Lower Gibson': ('green', [[(776.2, 468.5), (780.9, 495.8), [(783, 512), (784.4, 525.7)], (794.3, 538.6)]]),
        "Lower Tommy's Trail": ('green', [[[(818, 552), (814.7, 553.3), (780, 558.5), (744.2, 564), (738.5, 565.5), (728, 567.5)]]]),
    },
    'south-quad': {
        'South Slope': ('green', [[(513.4, 434.5), (508.9, 474), (513.6, 505), (474.5, 590.9), (455.2, 629.9)], [(500.2, 438.7)]]),
        "Upper Beginner's Luck": ('green', [[(605.9, 437.2), (748.9, 487.3)]]),
        'Snow Train': ('green', [
            [[(568.7, 434.7), (571, 436)], (592.6, 449.6), (621.6, 465.6), (690.1, 498.9), [(709, 506.7), (713, 508.3)]],
        ]),
        'Roundabout Glade': ('blue', [[(617.6, 474.8), [(625.4, 486), (631, 494), (645, 504.5), (658, 512.5)], (672.2, 521.4)]]),
        'Outta Luck': ('green', [
            [(746, 510.2), [(713, 520), (706, 523.5), (700, 525)], (662.5, 538.2), (542, 565.9), [(509, 570), (504, 572.4)]],
        ]),
        'Lucky Pitch': ('blue', [[(713.6, 522.9), [(712.3, 536), (712.2, 545.8)], (711.2, 554.6)]]),
        'Stemboggen Glades': ('black', [[[(465.8, 508.4)]]]),
        'Beech Glades': ('black', [[[(575.4, 575.7)]]]),
        "Lower Beginner's Luck": ('green', [[(712.4, 571.6), (542.4, 648.3)]]),
        "Reed's Progression Park": ('park', [[(474.9, 608.8)]]),
        "Tschol's Terrain Garden": ('park', [[(526.7, 667.2)]]),
    },
    'c-more-double': {
        'Emperor': ('green', [[(221.6, 512.6), (190.2, 532.2), (117, 611)]]),
        'Macaroni': ('green', [[[(249, 501.5), (247.2, 504.2)], (205.6, 561.5)]]),
        'Rockhopper': ('green', [[[(187.5, 583.2), (184, 584.8), (177.6, 586), (158, 593.5), (139.7, 601.2), (132, 604.5)]]]),
        'Gentoo': ('green', [[[(247.5, 533), (247.9, 536)], (262.7, 588.3), (270.9, 620.8)], [(255.3, 625.5)]]),
        'Chinstrap': ('green', [[[(241.5, 560.5), (240.6, 563)], (212.1, 611.6)]]),
        'Beginner Basin': ('green', [[[(208.6, 669)]]]),
        "C-More's Return": ('green', [[(404.6, 616.3), (300.5, 656), (263.1, 658.6)]]),
        'Gentoo Lane': ('green', [[[(347.2, 686)]]]),
    },
}


def is_marker(line):
    """A name with no line: [[(x, y)]] (tools/trailmap/join_names.py)."""
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
