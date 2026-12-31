"""Attitash's runs as its map prints them, read on zoomed tiles of the map with the drawn lines numbered over it
(tools/trailmap/line_tiles.py), in units of lines.IMAGE_UNIT px of the image. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per peak, as in the resort's trail report (report.json), NAME: (rating, [line, ...]). A rating is the printed symbol's:
green a circle, blue a square, black a diamond, park an orange pill.

Settled on the tiles, and by OpenStreetMap's runs (tools/trailmap/osm_check.py topo):
- A line stops at its run's name and symbol and goes on after them: each is carried through them. U., M. and L. are written out, as
  the report does: Upper, Middle, Lower. Saco's middle and Wandering Skis have their names twice.
- Upper Highway ends where Middle Ptarmigan comes down to it, Middle Highway takes over there, and Lower Highway at Grandstand.
- Tightrope ends at the road above the Progression chair (Upper Far Out); the black line on from there is Spillway's, whose second top
  is the short line from that chair. White Horse has two tops there too.
- Morning Star runs into Lower Morning Star where Snow Dancer comes in.
- Councilor's Run is the outer of the two green lines that pass close by each other below the Progression chair, Inside Out the inner.
- Middle Ptarmigan has only a dash of line above its symbol, Carrigan and Snowbelt none at all: the stretch along their names.
- The orange pill by Attitash Lodge has no name. It is the only park on that peak, and the report has one there, Ptarmigan Park.
- The four glades have a brown sign with no rating: theirs are the report's. No line: a marker at the sign.
"""

READING = {
    'attitash-peak': {
        'Upper Saco': ('blue', [[(533.9, 226.7), (476.2, 258.0)]]),
        'Middle Saco': ('blue', [[(462.1, 292.5), (329.0, 338.7), (222.5, 445.4)]]),
        'Lower Saco': ('blue', [[(270.9, 510.6), (282.7, 577.5)]]),
        'Hall Street': ('blue', [[(497.5, 253.1), (534.1, 260.1)]]),
        'Northwest Passage': ('blue', [[(553.6, 271.1), (576.0, 369.7)]]),
        "Wilfred's Gawm": ('black', [[(570.5, 226.0), (605.5, 291.1)]]),
        "Humphrey's Ledge": ('black', [[(535.9, 244.7)]]),
        'Tightrope': ('black', [[(515.1, 278.7), (550.3, 356.3)]]),
        'Upper Ptarmigan': ('black', [[(493.8, 311.4), (515.0, 372.3)]]),
        'Middle Ptarmigan': ('black', [[(506.9, 393.8), [(502.9, 403.4), (500.5, 409.5), (498.1, 414.9), (494.7, 421.6),
                             (492.1, 427.4)]]]),
        'Lower Ptarmigan': ('blue', [[(488.1, 435.7), (427.7, 509.9), (348.2, 605.7)]]),
        'Upper Far Out': ('blue', [[(497.9, 382.4), (593.6, 399.3)]]),
        'Lower Far Out': ('green', [[(652.2, 469.8), (540.4, 623.2)]]),
        'Cathedral': ('blue', [[(436.8, 395.2), (319.6, 462.0)]]),
        'Homeward Bound': ('blue', [[(382.7, 407.2), (321.1, 430.6)]]),
        'Turkey Chute': ('blue', [[(477.7, 394.9)]]),
        'Carrigan': ('blue', [[[(466.8, 400.3), (465.5, 405.6), (464.1, 411.7), (463.2, 415.5), (462.2, 419.5)]]]),
        'Upper Highway': ('blue', [[(412.6, 411.5), (463.7, 425.6)]]),
        'Middle Highway': ('blue', [[(525.2, 440.8), [(529.4, 459.7), (521.9, 461.0), (513.3, 462.2), (505.8, 463.1),
                           (499.6, 464.0)], (442.7, 472.5)]]),
        'Lower Highway': ('blue', [[(363.5, 479.1), (304.6, 556.4)]]),
        'Hunky Dory': ('blue', [[(339.4, 501.0), (319.0, 550.8)]]),
        'Moat': ('blue', [[(441.8, 416.5), (367.5, 536.0)]]),
        'Grandstand': ('black', [[(416.2, 428.4), (385.5, 499.9)]]),
        'Ammonoosuc': ('black', [[(317.4, 335.0), (264.8, 358.2)]]),
        "Chicken's Option": ('blue', [[(319.7, 362.1)]]),
        "Tim's": ('black', [[(332.7, 365.7), (301.3, 444.7)]]),
        "Idiot's Option": ('black', [[(272.9, 414.4)]]),
        'Straight Shot': ('blue', [[(252.3, 383.2), (322.9, 445.1)]]),
        'White Horse': ('black', [[(517.0, 437.5), (425.8, 542.9)], [(530.9, 400.3)]]),
        'Spillway': ('black', [[(593.8, 446.9), (445.5, 567.3)], [(597.9, 451.7)]]),
        "Thad's Choice": ('blue', [[(594.7, 470.6), (456.5, 574.3)]]),
        'Alley Way': ('blue', [[(571.4, 508.3)]]),
        "Councilor's Run": ('green', [[(603.7, 497.0), (522.4, 577.5)]]),
        'Inside Out': ('green', [[(616.8, 488.8), (555.0, 580.6)]]),
        'Farther Out': ('blue', [[(619.0, 589.6)]]),
        'Bear Notch Pass': ('blue', [[(690.3, 524.9)]]),
        'Stony Brook Bypass': ('blue', [[(669.0, 547.3), (588.3, 630.9)]]),
        'Stony Brook': ('green', [[(695.3, 565.6), (614.0, 646.5), (533.8, 662.6)]]),
        'The Learning Center': ('green', [[(491.5, 605.8), (439.4, 646.9)]]),
        'Snowbelt': ('green', [[[(410.0, 678.9), (414.8, 678.2), (420.6, 677.5), (427.3, 676.7), (433.8, 675.8)]]]),
        'Bear Right': ('green', [[(706.3, 571.7)]]),
        'Ptarmigan Park': ('park', [[(274.9, 631.5)]]),
    },
    'bear-peak': {
        'Morning Star': ('blue', [[(1086.0, 317.1), (985.1, 352.0)]]),
        'Lower Morning Star': ('blue', [[(915.6, 384.8), (783.4, 486.9)]]),
        'Snow Dancer': ('blue', [[(1019.4, 349.3), (968.0, 369.7)]]),
        "Cub's Cut": ('blue', [[(894.3, 408.5), (885.6, 482.1)]]),
        'Bumper': ('blue', [[(854.9, 446.3), (870.8, 480.6)]]),
        'Mythmaker': ('black', [[(1006.6, 376.6), (920.1, 429.0)]]),
        'Pinball Alley': ('blue', [[(825.4, 511.6), (737.0, 550.9)]]),
        'Tilt': ('blue', [[(896.1, 525.7), (842.1, 528.7)]]),
        'Arcade': ('park', [[(882.0, 497.9), (854.7, 522.8)], [(829.6, 535.8), (789.9, 580.6)]]),
        'Ski-Ball': ('park', [[(856.8, 582.8), (793.8, 610.4)]]),
        'Kachina Falls': ('black', [[(1063.9, 347.2)]]),
        'Upper Kachina': ('black', [[(1030.5, 384.4), (996.2, 469.5)]]),
        'Middle Kachina': ('blue', [[(927.1, 519.6), (875.7, 564.3)]]),
        'Lift Line': ('black', [[(991.3, 407.9), (938.6, 475.0)]]),
        'Bearfoot': ('blue', [[(891.8, 578.3), (936.5, 623.5)]]),
        'Trillium': ('blue', [[(963.7, 531.4), (968.9, 606.2)]]),
        'Quiver': ('black', [[(985.4, 531.5), (993.3, 600.3)]]),
        'Moonbeam': ('green', [[(1009.8, 512.5), (1007.7, 616.4)]]),
        'Blueberry Lane': ('green', [[(1045.0, 604.9), (1017.9, 676.4)]]),
        'Avenger': ('black', [[(1106.0, 353.1), (1080.9, 555.8)]]),
        'Illusion': ('black', [[(1136.1, 346.0), (1131.7, 558.0)]]),
        'Wandering Skis': ('blue', [[(1160.8, 316.0), (1316.0, 500.2), (1149.1, 686.7)]]),
        'Crawford Path': ('blue', [[(1203.8, 626.2), (1129.9, 632.3)]]),
        'Hotel Way': ('green', [[(1087.7, 657.0), (1119.3, 680.6)]]),
        'Ski Way': ('green', [[(1088.6, 700.2)]]),
        'Bear Necessity': ('green', [[(734.4, 541.3), (755.3, 618.1)]]),
        'Chilly Mac': ('green', [[(716.6, 599.3), (679.5, 663.6)]]),
        "Billy's BBQ": ('green', [[(708.2, 615.9), (741.0, 643.0)]]),
        'Bearfoot Creek Trail': ('green', [[(752.6, 642.2)]]),
        'Bearback': ('green', [[(932.6, 659.5), (787.5, 627.8)]]),
        'Barksville Glade': ('blue', [[[(838.0, 558.4)]]]),
        'Lumberyard Glade': ('black', [[[(934.3, 578.8)]]]),
        'Quiver Glade': ('black', [[[(1000.1, 543.4)]]]),
        'Broken Arrow Glade': ('black', [[[(1295.2, 456.6)]]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
