"""Snowriver's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per part of the two mountains, as the mountain report groups its trails, NAME: (rating, [line, ...]). A rating is the printed
symbol's: green a circle, blue a square, black a diamond, expert two diamonds. PANEL_OF: the panel each part is on.

Settled on the tiles, by the resort's 2023 and 2024 maps on skimap.org, its mountain report and its interactive map:
- Voyageur Funpark is the teal line beside Voyageur's Highway: two Fun Slope shields and no name here, Flow Park on the 2024 map, a
  terrain park of this name in the report and on the interactive map. It has no difficulty: blue, as other maps' parks.
- Bear Creek Egress is the dashed green line from the top of Bear Creek's chair back to the Maple tow: no name here or in 2024, this
  one in the report and on the interactive map.
- The short teal line with a shield under the top of Cloudfront's chair has no name on any of them, and is not in the 2024 map: left out.
- Privateer is orange with a pill (M) and no difficulty: a terrain park in the report, blue on the 2023 map, blue here.
- Gitche Gumee Gulch and Artesian Alley are mogul slopes with no line, their names down the middle of each: a stretch along the
  name from its diamonds to the foot of the slope. Voyageur's Headwall's name stands above its slope: a marker at its diamonds.
- The glades have brown names and a sign, Boomer's Hideout and Glader's Gulch black ones and the same sign: a marker at the symbol.
- The spelling is the map's: Yooperliite with two i's, Ox Bow, Port Side, Sailors' Delight, Gitche (resort.py has the report's).
"""

READING = {
    'the-east': {
        'Cascade': ('blue', [[(443.5, 282.8), (296.7, 378.2)]]),
        'Channel': ('blue', [[(418.8, 414.8), (361.3, 480.2)]]),
        'Confluence': ('blue', [[(475.4, 383.7), (330.7, 424.7)]]),
        'Current': ('blue', [[(349.0, 409.4)]]),
        'Capsize': ('expert', [[(465.6, 299.6), (344.6, 392.1)]]),
        'Chute': ('expert', [[(510.8, 302.6), (479.0, 354.4)]]),
        "Densow's Dream": ('expert', [[[(378.2, 353.5)]]]),
        'Catamaran Cliffs': ('expert', [[[(433.4, 370.1)]]]),
        'Bowline Bluff': ('expert', [[[(500.4, 366.1)]]]),
    },
    'main-face': {
        'Maple': ('green', [[(807.7, 306.4), (758.6, 342.1)]]),
        'Sugar Hills': ('green', [[(744.1, 289.8), [(726, 295.5), (721, 299.5), (717.5, 303)], (712.2, 309.6)]]),
        "Voyageur's Highway": ('green', [[(626.8, 312.7), (447.1, 435.1), (354.4, 602.6)]]),
        'Superior': ('blue', [[(670.8, 319.6), (521.9, 485.3)]]),
        'Alpenglow': ('blue', [[(668.6, 355.4), (594.5, 418.2)]]),
        'Sundance': ('blue', [[(680.9, 378.2), (592.8, 464.5)]]),
        "Jack's Cutoff": ('blue', [[(529.6, 447.6), (433.7, 520.8)]]),
        'Borealis': ('black', [[(669.2, 418.2), (561.8, 532.8)]]),
        'F.I.S.': ('black', [[(699.4, 457.3), [(667.5, 495.5), (662, 501)], (589.8, 563.6)]]),
        'Nimbus': ('black', [[(750.1, 458.3), (677.5, 557.5)]]),
        'Stormfront': ('black', [[(793.6, 446.9), (765.4, 544.7)]]),
        'Supercell': ('black', [[(745.7, 614.3), (726.1, 675.9)]]),
        'Torrent': ('black', [[(866.1, 415.4), (830.1, 587.5)]]),
        'U.S.2': ('black', [[(875.3, 357.8), (755.9, 400.1)]]),
        'Stratus Wall': ('expert', [[(689.3, 587.6), (673.8, 644.9)]]),
        'Voyageur Funpark': ('blue', [[((482.5, 426.8), 'teal')]]),
        "Voyageur's Headwall": ('expert', [[[(569.7, 314.0)]]]),
        'Gitche Gumee Gulch': ('expert', [[[(484, 550), (461.5, 578), (441, 601.5), (435.5, 608)]]]),
        'Artesian Alley': ('expert', [[[(501, 569), (489, 596), (480.5, 614.5), (477.5, 621)]]]),
        'River Ridge': ('blue', [[[(516.4, 427.3)]]]),
        'U.P. A Creek': ('expert', [[[(506.8, 554.2)]]]),
        'Coriolis Effect': ('black', [[[(689.4, 532.6)]]]),
        'Flash Flood': ('black', [[[(825.5, 467.0)]]]),
        'Gully Washer': ('expert', [[[(634.1, 627.3)]]]),
        'Hailstrike': ('expert', [[[(706.6, 653.6)]]]),
    },
    'bear-creek': {
        'Bear Creek Access': ('green', [[(838.3, 312.1), (915.2, 331.4)]]),
        'Bear Creek Egress': ('green', [[(818.1, 324.8)]]),
        'Deer Track': ('green', [[(1021.9, 340.1), (1228.4, 458.8)]]),
        'Running Bear': ('green', [[(1061.1, 358.2), (1165.7, 438.1)]]),
        'Kodiak Crossing': ('blue', [[(877.0, 344.8), (948.1, 365.9)]]),
        'Elkhorn': ('blue', [[(963.4, 374.6), (1061.7, 475.9)]]),
        'Buffalo': ('black', [[(904.4, 381.5), (1017.5, 466.2)]]),
        'Grizzly': ('black', [[(999.2, 380.1), (1096.5, 448.3)]]),
        'Bear': ('black', [[(1087.1, 454.0), (1104.9, 492.5)]]),
        "Goldi's Glade": ('blue', [[[(1131.9, 412.8)]]]),
        "Papa's": ('black', [[[(1060.2, 400.8)]]]),
    },
    'frontside': {
        'Maiden Voyage': ('green', [[(2086.8, 437.5), (1866.2, 536.2), (1796.7, 672.1)]]),
        'Lost Tarn': ('green', [[(1954.9, 500.0), (1864.5, 580.9)]]),
        'Privateer': ('blue', [[((2047.7, 460.4), 'orange'), ((1935.7, 572.1), 'orange')]]),
        'Ox Bow': ('blue', [[(2103.6, 456.7), (1983.8, 581.1)]]),
        'River Drive': ('blue', [[(2206.6, 463.6), (2178.9, 573.0), (2030.4, 664.3)]]),
        'River Guide': ('blue', [[(2182.2, 563.4), (2060.0, 580.7)]]),
        "Sailors' Delight": ('black', [[(2140.1, 467.1), (2067.3, 533.3)]]),
        'Starboard': ('black', [[(2103.1, 525.5), (1992.3, 616.3)]]),
        'Port Side': ('black', [[(2100.3, 546.5), (1986.7, 650.3)]]),
        'Nautical Mile': ('black', [[(2186.9, 512.8), (2075.0, 602.0)]]),
        'Treasure Trove': ('green', [[[(1973.8, 514.0)]]]),
        'Red Night': ('expert', [[[(2065.8, 514.9)]]]),
        'Blimey Bluff': ('expert', [[[(2152.4, 507.0)]]]),
    },
    'westside': {
        'Tintalle Turnout': ('green', [[(2353.6, 479.7), (2619.2, 667.8)]]),
        'Powder Pank': ('green', [[(2528.5, 589.5), (2586.8, 669.5)]]),
        'Brookeside': ('blue', [[(2452.7, 559.3), (2489.9, 658.1)]]),
        'Upper Spillway': ('blue', [[(2261.7, 465.5), (2241.0, 562.2)]]),
        'Whitesides Crossing': ('blue', [[(2303.0, 561.6), (2141.1, 613.6)]]),
        'Draw Stroke': ('black', [[(2301.9, 460.3), (2353.4, 599.2)]]),
        'Log Jam': ('black', [[(2271.8, 508.0), (2320.9, 712.2)]]),
        'Yooperliite': ('black', [[(2371.5, 568.6), (2429.8, 656.2)]]),
        'Lower Spillway': ('black', [[(2251.8, 603.9), (2272.2, 695.1)]]),
        'Cool Runnings': ('blue', [[[(2426.1, 594.1)]]]),
        "Boomer's Hideout": ('black', [[[(2552.0, 683.1)]]]),
        'Paddle Shaft': ('black', [[[(2409.7, 679.3)]]]),
        "Glader's Gulch": ('expert', [[[(2351.7, 682.1)]]]),
        'Microburst': ('expert', [[[(2472.0, 704.9)]]]),
    },
}
PANEL_OF = {'main-face': 'jackson-creek', 'bear-creek': 'jackson-creek', 'the-east': 'jackson-creek',
            'frontside': 'black-river', 'westside': 'black-river'}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
