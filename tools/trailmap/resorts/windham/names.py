"""Windham's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per lift the run is reached from, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square,
black a diamond, expert two; a blue square with a diamond in it is "more difficult (advanced)", blue as its line. park is an orange
pill (features small, medium, large) with no rating.

Settled on the tiles, by the 2022 and 2023 editions (skimap.org 23123, 29671) and by OpenStreetMap's runs:
- Wanderer's last stretch is the short dashed line from Way To Go down to the East Peak lift: OpenStreetMap's Wanderer ends there.
- Lower Wraparound goes on below its name to the mountain's foot, where its name is printed again; Way To Go starts at the name's end.
- Old Wolverine leaves Upper Wolverine and comes back to it: the line below its name, left of the lift, is its second half.
- The black line from the top of the Westside Six across to Wedel is Wedel's: its symbol is at the line's lower end.
- Whiskey Jack goes on across Lower Wraparound to the East Peak lift.
- Lower Warpath Path is so printed in 2022 and in 2024 (Lower Warpath in 2023). It and Lower Whirlwind Park are blue lines through a park's area.
- No line is drawn for Wintuck, Wigeon, Wrangler, Whistler Chute and Upper Whirlwind: points down the middle of each one's painted slope,
  which lie where OpenStreetMap's runs do (from Why Not to Wing'n It, from Waltz to Wizard, ...). Upper Wolverine has one below its name only.
- Jib Park and Whistler Park are orange areas: the line down the middle of each. Mini Park's area lies on Lower Wraparound, whose line that
  is: a marker at its name. Whataride Glades and Wooly Bear are a symbol and a name: markers.
- No run: Wilderness Bowl, the woods between World Cup and Wildcat, with no symbol.
"""

READING = {
    'east-peak': {
        'Wanderer': ('green', [[(96.4, 417.2), (794.5, 595.5)]]),
        'Why Not': ('black', [[(461.7, 340.5), (545.0, 458.0)]]),
        "Wing'n It": ('black', [[(514.2, 291.3), (625.8, 440.0)]]),
        'Wicked': ('black', [[(564.0, 292.6), (671.2, 402.1)]]),
        'World Cup': ('blue', [[(553.1, 267.2), (742.0, 402.6)]]),
        'Wintuck': ('black', [[[(511, 412.4), (526, 413.5), (541.3, 414.7), (556, 416.8), (570, 420.5), (580, 423.8), (590, 427), (600, 429.2), (611, 431.5)]]]),
        'Wigeon': ('black', [[[(566, 457.5), (580, 458.6), (592.8, 459.4), (605, 459.8), (617, 461.5), (628, 464.5), (638, 468), (647, 470.5)]]]),
        "Where's Charlie": ('green', [[(775.2, 614.7)]]),
    },
    'westside': {
        'Upper Wraparound': ('blue', [[(1239.1, 270.5), (1038.8, 343.6)]]),
        'Lower Wraparound': ('green', [[(1033.8, 451.5), (954.0, 696.7)]]),
        'Wildcat': ('blue', [[(903.0, 356.8)]]),
        "Wolf's Prey": ('blue', [[(966.9, 383.6)]]),
        'Way To Go': ('green', [[(821.6, 526.1)]]),
        'Wapeka': ('green', [[(858.7, 577.2)]]),
        'Mini Park': ('park', [[[(902, 520.4)]]]),
        'Whiskey Jack': ('blue', [[(951.7, 490.1), (873.0, 599.7)]]),
        'Lower Warpath Path': ('blue', [[(1042.6, 456.3), [(1018, 471.5), (1008, 478), (998, 484.5), (990, 491)], (978.8, 539.9)]]),
        'Whistler Chute': ('black', [[[(1212.5, 281.5), (1215, 291), (1221.5, 300), (1230, 310.5), (1234.5, 320), (1236, 328)]]]),
        'Warpath Chute': ('blue', [[(1178.4, 296.0), [(1179.5, 305), (1183.5, 312), (1190, 318)], (1199.2, 323.6)]]),
        'Waltz': ('blue', [[(1133.4, 301.3), (1169.0, 328.8)]]),
        'Wizard': ('blue', [[(1085.5, 320.2), (1130.8, 352.4)]]),
        'Wrangler': ('blue', [[[(1143, 314), (1138, 321), (1130.7, 328), (1121, 332), (1111, 335.5)]]]),
        'Upper Warpath': ('blue', [[(1177.9, 352.8), (1086.2, 420.3)]]),
        'Upper Wiseacres': ('blue', [[(1174.9, 375.6), (1097.9, 445.7)]]),
        'Lower Wiseacres': ('blue', [[(1036.5, 516.9), (959.5, 672.8)]]),
        'Upper Whistler': ('blue', [[(1220.5, 355.6), (1136.1, 458.7)]]),
        'Lower Whistler': ('blue', [[(1109.7, 498.6), (1004.3, 656.7)]]),
        'Upper Whirlwind': ('blue', [[[(1199, 396.5), (1196.3, 404.7), (1194.7, 413.4), (1191.5, 421.5), (1187, 431), (1181.7, 441.4), (1175.5, 453.7), (1170, 462), (1165.2, 469.2), (1161.5, 475)]]]),
        'Lower Whirlwind Park': ('blue', [[(1132.3, 515.5), [(1095, 565.5), (1083, 580.5), (1071, 595.5), (1060, 609)], (1033.7, 647.4)]]),
        'Mini Wall Bypass': ('blue', [[(981.2, 623.4)]]),
        'The Wall': ('expert', [[(1297.7, 283.8), (1243.2, 336.0)]]),
        'Old Wolverine': ('black', [[(1281.2, 339.6), (1208.5, 414.8)]]),
        'Upper Wolverine': ('expert', [[[(1327, 294.5), (1325.3, 299), (1322.5, 308), (1311, 332), (1300, 355), (1289.5, 377)], (1259.0, 434.2)]]),
        'Lower Wolverine': ('blue', [[(1198.6, 536.1), (1096.6, 631.8)]]),
        'Upper Wheelchair': ('expert', [[(1379.5, 308.2), (1341.8, 407.9)]]),
        'Lower Wheelchair': ('blue', [[(1320.2, 442.2), (1105.6, 667.7)]]),
        'Warm Up Road': ('black', [[(1312.4, 400.2)]]),
        'Wedel': ('expert', [[(1343.9, 298.6), (1421.8, 412.9)]]),
        'Wide Connection': ('expert', [[(1470.4, 296.0), (1615.1, 302.0)]]),
        'Way Out': ('expert', [[(1707.7, 331.8)]]),
        'Upper Wipeout': ('expert', [[(1611.2, 413.2)]]),
        'Windfall': ('blue', [[(1497.8, 317.1)]]),
        'Whataride Glades': ('black', [[[(1538.2, 421.4)]]]),
        'Wall St.': ('blue', [[(1237.5, 504.5)]]),
        'Whistler Park': ('park', [[[(945, 711), (944, 719), (941.5, 727), (939, 734)]]]),
    },
    'wonderama': {
        'Upper Wall St.': ('blue', [[(1324.6, 503.8)]]),
        'Warm Up': ('blue', [[(1399.5, 484.0), (1212.1, 608.5)]]),
        'What': ('blue', [[(1383.6, 529.9), (1265.9, 608.7)]]),
        'Wonderama': ('green', [[(1453.7, 493.0), (1193.5, 664.1)]]),
        'Lower Wipeout': ('blue', [[(1457.0, 558.2), (1338.9, 637.6)]]),
    },
    'whiteway': {
        'Whiteway': ('green', [[(497.3, 652.4), (737.6, 711.3)]]),
        "What's Next": ('green', [[(708.6, 631.0), (857.0, 711.3)]]),
        'Wilbur Park': ('black', [[(771.7, 673.4), (840.1, 756.4)]]),
        'Jib Park': ('park', [[[(765, 713), (778, 727), (791, 741), (804, 755)]]]),
    },
    'learning': {
        "Wosie's Way": ('green', [[(657.1, 759.7)]]),
        'Will Power': ('green', [[(691.9, 758.7), (774.4, 781.7)]]),
        'Wooly Bear': ('green', [[[(930.2, 825.6)]]]),
        'Whisper Run': ('green', [[(796.5, 922.6)]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
