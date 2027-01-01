"""Eldora's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per part of the mountain (the resort's own trail list's), NAME: (rating, [line, ...]). A rating is the printed symbol's: green a
circle, blue a square, black a diamond, expert two diamonds, with EX on them (Extreme Terrain) or without.

Settled on the tiles, by OpenStreetMap (osm_check.py topo), and by the older maps (skimap.org 33370 of 2024, 12224 of 2016, 1927 of 1999):
- Jolly Jug's line runs on without a break to Bonanza's square. It is cut where Summer Road leaves it (lines.CUTS), OpenStreetMap's top of
  Bonanza.
- The line below Gabor's and Trick Ditch, with the large park's sign on it, is Trick Ditch's: OpenStreetMap's Gabor's runs into it. Gabor's
  has a square and its name, no line.
- City Lights is a run of the resort's list and of OpenStreetMap, from the top of the Indian Peaks lift across Corona Traverse and Hornblower into
  Windmill. The map draws it, two blue lines and a square, without its name.
- The short blue line with a square and the medium park's sign above Trick Ditch is a second way into it from Summer Road. No map since 1999
  names it, nor does OpenStreetMap: no overlay.
- Corona Traverse is printed CORONA TRV: spelled out, as the resort's list has it.
- Almost Perfect has a blue line and no symbol: blue. The Fun Zone has neither: green, as the resort's list has it.
- Corona Road falls from Lower Diamond Back to Around the Horn (the ground on the USGS's model): its square is at its upper end.
- Fun Gully, Foxtail, Gabor's, Crewcut, Brian's Glades and the Fun Zone have no line: the stretch along the printed name. Psychopath's ends
  with its name.
- Jolly Jug, Gully, Salto, Moose and Placer Glades are a symbol and a name among the trees: markers.
- No runs: the yellow dashes (uphill routes for touring skis), the Woodward parks' signs (they stand on named runs), Caribou Meadows
  Learning Zone. Of the resort's list the map lacks Powderhorn Glades, Caribou Crossing, EZ Liftline, and the Tenderfoot and Sunkid carpets.
"""

READING = {
    'little-hawk': {
        'Upper Bunnyfair': ('blue', [[(131.9, 456.5), [(102, 465), (89, 470), (81, 475), (76, 480), (73.5, 487), (73.5, 494), (75, 502),
                                                        (78, 513)], (84.1, 531.9)]]),
        'Easy Way': ('green', [[(61.1, 488.7), [(47, 496), (43, 500), (39.5, 507), (37.5, 515), (37.5, 524), (38, 532)], (48.4, 559.5)]]),
        'Fun Gully': ('green', [[[(52, 508), (54, 538), (57, 561)]]]),
        'Foxtail': ('green', [[[(69, 570), (57, 589), (46, 606)]]]),
        'Bunnyfair': ('green', [[(87.3, 588.3), (129.1, 669.1)]]),
        'Sundance': ('blue', [[(141.6, 485.0), (180.3, 625.3)]]),
        "Ryder's": ('green', [[(134.1, 538.8), (164.2, 659.6)]]),
        'Little Hawk': ('green', [[(52.9, 620.1), (129.9, 682.1)]]),
        "Uncle Bob's": ('green', [[(45.9, 641.1), (133.9, 709.1)]]),
        'Fun Zone': ('green', [[[(36, 647), (76, 684)]]]),
        "Gabor's": ('blue', [[[(193, 597), (210, 617), (223, 634)]]]),
        'Trick Ditch': ('blue', [[(210.0, 555.0), (238.1, 653.0)]]),
        'Chute': ('blue', [[(242.5, 570.0), (266.9, 649.1)]]),
    },
    'challenge': {
        'Summer Road': ('green', [[(284.9, 525.4)]]),
        'Almost Perfect': ('blue', [[[(262.5, 538), (275, 604)], (278.0, 616.5)]]),
        'Bonanza': ('blue', [[(301.2, 552.2), (292.9, 654.8)]]),
        'Sunset': ('blue', [[(309.6, 570.0), (318.8, 640.0)]]),
        'Jolly Jug': ('blue', [[(494.2, 316.7), (380.3, 422.3)]]),
        'Jolly Jug Glades': ('expert', [[[(378.3, 364.0)]]]),
        'Powderhorn': ('blue', [[(487.4, 352.5), (384.2, 479.1)]]),
        'Challenge': ('black', [[(469.9, 406.9), (369.6, 549.7)]]),
        'Cannonball Run': ('black', [[(543.8, 325.9), (430.3, 512.2)]]),
        'Psychopath': ('black', [[(509.6, 410.0), [(505, 441), (491, 465), (477, 491)]]]),
        'La Belle Dame': ('blue', [[(554.7, 342.4), (519.0, 493.7)]]),
        "Mary's Way": ('black', [[(391.3, 546.1), [(370.5, 574), (369.5, 592), (367, 610)], (352.6, 638.1)]]),
        'Hotdog Alley': ('blue', [[(457.6, 512.5), (396.9, 598.9)]]),
        'City Lights': ('blue', [[(642.5, 306.6), (618.0, 346.7)]]),
        'Corona Traverse': ('blue', [[(582.0, 305.4), [(613, 309.5), (625, 312.5), (637, 316.5), (649, 320.5), (658, 324)], (689.5, 336.9)]]),
        'Hornblower': ('blue', [[(594.5, 315.6), [(632, 328), (643, 332), (654, 338.5), (661, 347), (663.5, 355), (663, 366)], (626.9, 454.9)]]),
        'Dream & Scream': ('blue', [[(648.5, 348.9), [(645, 367), (639, 374), (633.5, 381), (632.5, 388), (634, 395), (637, 405), (638.5, 415)],
                                     (639.4, 432.4)]]),
        'Windmill': ('blue', [[(596.1, 339.4), (589.8, 439.3)]]),
        'International': ('blue', [[[(579, 484), (563, 492), (545, 504), (529, 515)], (484.5, 561.2)]]),
        'Crewcut': ('blue', [[[(485.6, 574), (488.5, 590), (491.5, 620), (493, 631)]]]),
        'Klondike': ('blue', [[(592.5, 497.7), (554.3, 580.5)]]),
        "Four O'Clock Trail": ('blue', [[(680.1, 539.2), (450.8, 650.9)]]),
    },
    'indian-peaks': {
        'Upper Diamond Back': ('black', [[(629.7, 478.2), (653.6, 534.8)]]),
        'Lower Diamond Back': ('blue', [[(694.2, 591.5), (795.2, 775.6)]]),
        'Sidewinder': ('blue', [[(676.8, 500.0)]]),
        'Ambush': ('expert', [[(699.8, 404.7), (716.9, 485.0)]]),
        'Lower Ambush': ('blue', [[(730.6, 544.9), (801.2, 699.8)]]),
        'Liftline': ('expert', [[(699.6, 364.3), (842.8, 614.1)]]),
        'Placer Glades': ('expert', [[[(839.2, 491.0)]]]),
        'Reel It In': ('blue', [[(919.8, 659.9), (930.1, 755.9)]]),
        'Around the Horn': ('blue', [[(746.7, 521.3), [(849, 591), (868, 597.5), (885, 603.5), (902, 609), (919, 615)], (971.0, 639.2)]]),
    },
    'corona': {
        'Pipeline': ('blue', [[(795.0, 282.2), (618.0, 294.3)]]),
        'Wayback': ('blue', [[(837.0, 285.1), (708.9, 339.9)]]),
        'Red Tail': ('black', [[(752.1, 312.0), (769.1, 366.9)]]),
        'Gully Glades': ('expert', [[[(799.3, 321.0)]]]),
        'Muleshoe': ('black', [[(718.7, 330.0), (959.3, 533.8)]]),
        'Alpenhorn': ('black', [[(828.8, 300.0), (880.3, 419.7)]]),
        'Wolf Tongue': ('black', [[(851.9, 298.0), (911.5, 399.9)]]),
        "Brian's Glades": ('expert', [[[(889, 322), (897, 334), (912, 360), (929, 391)]]]),
        'Corona': ('black', [[(905.7, 312.1), (1010.3, 482.9)]]),
        'Cascade': ('black', [[(1058.3, 477.7), (1131.5, 553.4)]]),
        'West Ridge': ('expert', [[(999.9, 281.9), (1181.0, 590.0)]]),
        'Salto Glades': ('expert', [[[(1022.0, 306.5)]]]),
        'Moose Glades': ('expert', [[[(1183.0, 397.5)]]]),
        'Corona Road': ('blue', [[(819.8, 665.2), (1008.0, 694.9)]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
