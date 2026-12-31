"""Purgatory's runs as its 2026-27 maps print them, read on zoomed crops: the main map and the Colorado Couloir map, in
points of their PDFs' pages. prepare.py makes each run's lines from them.

READING: per panel and area, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square,
black a diamond, expert two diamonds, with EX in them or not (the legend's Expert and Extreme Terrain). A line is its
parts from the top down, joined along the printed name that stands between two of them:
  (x, y)              the drawn line at this point
  ((x, y), (cx, cy))  that line's part on the point's side, cut nearest the second point
  [(x, y), ...]       points down the middle of a printed name where no line runs on both sides of it
and [[(x, y)]] a level name with no line: a marker at its symbol.
UNNAMED: the drawn lines with no name on this map, the 2024 and 2025 editions or OpenStreetMap.

Settled on the crops, the two older editions and OpenStreetMap (which runs meet where: osm_check.py):
- Upper Hades and Cherub are one unbroken line, cut at the bend where Lower Hades starts; Divinity and Lower Divinity
  too, cut where they cross Yellow Brick Road under Lift 4; and the line shaded from Bank's green to Lower Bank's blue,
  cut under Angels Tread's name. OpenStreetMap has all three there. Upper Bank becomes Bank where its line turns green.
- Upper Tinker's has a line but no name since the 2025 edition: the 2024 one prints the name there.
- Tinker's Dam and Tinker's Detour share the word TINKER'S and its symbol, and both run along it. The line below it is
  the Dam's, which goes on to Lower Demon in OpenStreetMap; the Detour ends on it.
- Where goes on below the place where it touches Peace, Boogie ends there. OpenStreetMap has both go on to Lift 3.
- Blackburn's Bash goes on below Legends beside Lift 8, and so does Ray's Ridge, whose line this edition carries down
  past Elliott's end (the 2024 one had it the other way round, as OpenStreetMap still has).
- Lower Paul's Park has a second short line beside its name.
- YBR is Yellow Brick Road, printed in full further down the same line.
- A name down a slope with no line (Ambassadors' Glade, Limbo Alley, Gateway ...) is that stretch.
- The four orange bands of the terrain park table have no rating and are shown blue. Not runs: the NASTAR Race Area,
  Animas City (a purple area), the tubing hill, the lifts' avalanche-gated terrain.
"""

READING = {
    'main': {
        'frontside': {
            'Styx': ('black', [[(609.6, 201.2), (508.2, 334.1)]]),
            'Brimstone': ('black', [[(598.7, 205.5), (514.1, 317.5)], [(483.5, 409.7), [(481.5, 423.5), (473.4, 461),
                (472.2, 464.2)]]]),
            'Upper Hades': ('blue', [[(623, 222.6), ((557.4, 316.3), (547, 341))]]),
            'Cherub': ('blue', [[((572.6, 365.2), (547, 341)), (645.3, 425.5)]]),
            'Lower Hades': ('black', [[(531.9, 368.7), (496.3, 455.1)]]),
            'Paradise': ('blue', [[(659.9, 214.3), (608.7, 318.4)]]),
            'Exodus': ('blue', [[(677.3, 212.7), (656.8, 266.9)]]),
            'Upper Catharsis': ('expert', [[[(649.3, 291), (623.1, 342.5)], (611, 369.2)]]),
            'Upper Pandemonium': ('expert', [[[(633.1, 296.3), (592.4, 352.5)], (585.8, 368.1)]]),
            'Pandemonium': ('black', [[(578.5, 382.9), (551.4, 446), (540, 472)]]),
            'Catharsis': ('black', [[(603.1, 397.7), (578.9, 445.5)]]),
            'Tribulation': ('expert', [[(555.2, 390.2), (519.5, 469.8)]]),
            'Sheol': ('black', [[(524.2, 338.2), (512.7, 393.3)]]),
            '777': ('black', [[(637.6, 330.9), (663.7, 380.8)]]),
            '666': ('black', [[(633.6, 341), [(638.5, 346.7), (644.5, 355)], (644.9, 385.7)]]),
            "Upper Tinker's": ('blue', [[(628, 386.1)]]),
            "Tinker's Dam": ('blue', [[(623.6, 419.8), [(618.8, 433.3), (614.8, 441.9), (606, 448.5), (593.2, 453.6),
                (582.8, 457)], (579.6, 478.6)]]),
            "Tinker's Detour": ('blue', [[(642.2, 429), [(638.5, 434.9), (630.7, 440), (620.6, 445.4), (611, 447),
                (601.2, 450.8), (590, 454.7), (582.8, 457)]]]),
            'BC': ('blue', [[(554.9, 496.5), (524.3, 525.5)]]),
            'Upper Demon': ('blue', [[(733.9, 393.4), (646.1, 460.7)]]),
            'Lower Demon': ('green', [[(599, 499.6), (526.5, 535.3)]]),
            'Yellow Brick Road': ('green', [[[(691.5, 527.5), (668.5, 535.5), (649.3, 542), (634.8, 542.2)], (629.1,
                518.8), (510.9, 480.4)]]),
            'Divinity': ('green', [[(805.9, 480.8), [(750, 510.5), (739, 506.7), (728.3, 507)], ((669.8, 512.9), (621,
                508))]]),
            'Lower Divinity': ('green', [[((606.6, 515.3), (621, 508)), [(549.3, 537.3), (546.3, 539.3)]]]),
            'Pinkerton Toll Road': ('green', [[(824.1, 462.7), (711.3, 539.5)]]),
            'Nature Trail': ('green', [[(800.2, 498.2), (718.5, 528.7)]]),
            'Angels Tread': ('green', [[(756.1, 397.1), (694.9, 491.7)]]),
            'Columbine': ('green', [[(790.9, 419), [(760.6, 425.8), (746, 437.3), (743.4, 442.5)]]]),
            "Lil' Toot": ('expert', [[(718.6, 463.7), [(688.5, 479.6), (681.4, 483)]]]),
            'Bank': ('green', [[(799.4, 394.6), ((745.8, 424.7), (736.5, 429))]]),
            'Lower Bank': ('blue', [[((725.8, 432.5), (736.5, 429)), [(697, 441.3), (692, 445.5), (677, 457.5)],
                (666.7, 489.2)]]),
            'Upper Bank': ('blue', [[(795.6, 201.4), [(775, 218), (771.5, 224), (767.3, 240)], (788.8, 303.8)]]),
            'Mercy': ('green', [[(684.1, 221.4), (727.3, 372.7)]]),
            'Who': ('green', [[(678.5, 247.2), (681.4, 299.3)]]),
            "Mark's Park": ('blue', [[(683.9, 239.7), [(684.8, 262), (684.5, 275), (688, 288)], (695.8, 315.1)]]),
            'When': ('blue', [[(693.8, 217.7), (696.5, 291.6)]]),
            'What': ('blue', [[(706.3, 236.1), (705.1, 330.9)]]),
            'Limbo': ('blue', [[(732.7, 253), (745.5, 322.8)]]),
            'Westfork': ('blue', [[(722.6, 234.5), (778.8, 348.9)]]),
            'Limbo Alley': ('black', [[[(744.6, 332.5), (748.4, 353.3), (753.8, 370.2), (754.4, 374.3)]]]),
            "Ambassadors' Glade": ('black', [[[(697.2, 357.5), (698.5, 379), (690, 402), (679, 424), (675.6, 427)]]]),
            'El Diablo': ('blue', [[[(799, 357), (779, 376.5)], (765.4, 386.5)]]),
            "Sa's Psyche": ('green', [[(768, 273.4), (796.8, 360.7)], [(800.5, 379.1)]]),
            'Silvertip': ('green', [[(827.4, 184.6), (745, 205.4)]]),
            'Walk-A-Lot': ('green', [[(768.7, 262), (823.2, 340.7)]]),
            'Nirvana': ('green', [[[(801.2, 298.3), (804.4, 301), (827, 315)], (839, 354.9), (873.8, 448.2)]]),
            'Cool It': ('black', [[(786.3, 226.8), (792.3, 267.2)]]),
            'Skiway': ('blue', [[(461.6, 554.6), [(478, 552.3), (493.5, 548.2)]]]),
            'Lower Pando': ('green', [[[(533.3, 487.3), (515.7, 521.2)], (511.3, 532.7)]]),
            'Headwaters': ('blue', [[[(721, 178), (723.2, 198), (728, 217)]]]),
            'Horns': ('blue', [[[(705.4, 179.2), (710, 197)]]]),
            'Halo': ('blue', [[[(707.7, 170.3), (719.2, 164.6)]]]),
            'Pitchfork': ('blue', [[[(719.2, 259), (720, 274), (722.8, 290), (727.7, 308.7), (735.4, 335)]]]),
        },
        'backside': {
            'Lower BD&M': ('green', [[(977, 197.3), (816.5, 219.5)]]),
            'Upper BD&M': ('blue', [[(1206.5, 138.8), (1062.8, 191.3)]]),
            'Hermosa Parkway': ('green', [[(882, 427.2), (1084.6, 470.9)]]),
            'Salvation': ('green', [[(821.4, 417.1), (872.3, 527.3)]]),
            'Airmail': ('blue', [[(825.5, 207.3), (831.4, 295.8)]]),
            'Zinfandel': ('blue', [[(857.4, 203.9), (856.2, 302.3)]]),
            'Where': ('blue', [[(876.5, 232.6), (876.7, 349.9), (915.7, 500.6)]]),
            'Boogie': ('blue', [[(890.7, 249.4), (882.7, 359.8)]]),
            'Peace': ('blue', [[(916.4, 238.4), (915.2, 374.1), (952.9, 517.9)]]),
            'Path to Peace': ('blue', [[(1005.8, 257.8), (929.1, 311.3)]]),
            'Legends': ('blue', [[(908.3, 228.4), (1120.3, 312.1), (1338.1, 365.2), [(1380.8, 371.5), (1412.8,
                377.9)]]]),
            'Legends Bypass': ('blue', [[(1418, 379.8), [(1412.4, 384.3), (1402.7, 388.3), (1393.2, 392.4)], (1423.4,
                398.5)]]),
            'Harris Hill Run': ('blue', [[(913.6, 385.1), [(917.3, 397.3), (917.5, 419), (917, 428), (921, 436)],
                (948.4, 488.4)]]),
            'Snag': ('black', [[(988.1, 296.6), (947.9, 437.1)]]),
            'Gutless': ('black', [[(1002.3, 291.9), (1030, 341.2)]]),
            "Yote's Chute": ('black', [[[(980.3, 366.3), (970, 373), (963.4, 382.5), (962.8, 384.8)]]]),
            'Grizzly Gulley': ('black', [[(961.5, 388), (990.1, 451.8)]]),
            "Crazy Joe's": ('black', [[[(985.2, 421.6), (989.5, 423.5), (1005.7, 432), (1024.1, 437.8)]]]),
            'Deadspike': ('blue', [[(1033.7, 289.6), [(1046.4, 339.4), (1050.5, 353)], (1046.1, 429)]]),
            'Lower Deadspike': ('black', [[(1077.8, 396.5), [(1072.5, 410.5), (1071.7, 422.7), (1074, 434), (1077,
                448)], (1093, 468.9)]]),
            'Upper Bull Run': ('black', [[(1047.3, 245.3), (1126.4, 334)]]),
            'Lower Bull Run': ('expert', [[[(1168.3, 374.2), (1167, 384), (1169.2, 402.5), (1174, 414), (1181, 424)],
                (1160.2, 459.9)]]),
            'Wapiti': ('black', [[(1056, 280.7), (1115.2, 404.6)]]),
            'Elevator Shaft': ('expert', [[[(1091.9, 373.7), (1095.5, 381.7), (1111.1, 421)]]]),
            "Joan's Jubilee": ('blue', [[(1119.1, 179), (1055.8, 221.9)]]),
            'Poets Glade': ('black', [[[(1118, 209.4), (1121.6, 212.3), (1140, 225.4), (1152.3, 239.2)]]]),
            'Major Fun': ('blue', [[(1094.4, 222.2), (1146.2, 300.8)]]),
            "Vincent's": ('blue', [[(1121.6, 230), (1210.5, 313.9)]]),
            "Sally's Run": ('blue', [[(1153.9, 220.5), (1253.3, 334.7)]]),
            "Chet's": ('blue', [[(1171.7, 193.6), (1273.2, 298.5)]]),
            "Lower Paul's Park": ('blue', [[(1205.1, 213.4), [(1221.2, 220.2), (1231.6, 231.8), (1249.1, 249.4),
                (1266, 269)], (1270.2, 280)], [(1257.2, 245.9)]]),
            'Cathedral Tree Way': ('blue', [[(1080.4, 282.9), (1176.3, 329.3)]]),
            'Gateway': ('blue', [[[(1137.1, 322.5), (1163.1, 334)]]]),
            "Blackburn's Bash": ('black', [[(1225.3, 156.9), (1298, 286.1)], [(1366, 404.4)]]),
            "Boudreaux's": ('black', [[[(1263.2, 172.8), (1263.7, 176), (1265.2, 199.2), (1269.8, 219.2)]]]),
            "James' Gang": ('black', [[[(1290.7, 191.5), (1288.3, 195.4), (1279, 233)]]]),
            'Kim-Kim': ('black', [[[(1305, 202), (1303.6, 205.4), (1296.7, 230)]]]),
            "Ray's Ridge": ('black', [[(1298.7, 189.7), (1369.8, 328.5), (1386.8, 396.7)]]),
            "Elliott's": ('black', [[(1333.3, 214.1), [(1352.1, 233.8), (1357.4, 243.8), (1357.4, 253)], (1345.1,
                279.4)]]),
            "Hoody's": ('black', [[(1372.2, 278.5), (1401.8, 321.7)]]),
            "McCormack's Maze": ('expert', [[(1360.4, 220.9), [(1383.6, 241.5), (1397.4, 260.8), (1407, 279)],
                (1413.9, 307.2)]]),
            "Dirty's Secret": ('expert', [[(1230.8, 362.3), (1270, 434.5)]]),
            'Siegele Street': ('black', [[(1251, 363.2), (1312.4, 420.4)]]),
            'Sicklicious': ('expert', [[[(1293, 368.2), (1299.8, 376.3), (1312, 394.8)], (1320.4, 414.6)]]),
            "Bottom's Chute": ('expert', [[[(1306.7, 365.9), (1313.6, 373.3), (1325.1, 396.3), (1328.2, 408.7),
                (1326.4, 423.3)]]]),
            'Gunsight': ('black', [[[(968.9, 465.3), (969.5, 468.8), (977.2, 497.3)]]]),
            'Easiest Way Down': ('green', [[(1027.4, 483.8)]]),
            "Paul's Park": ('black', [[[(1178.6, 174.8)]]]),
            'Harris Park': ('blue', [[[(935.7, 463)]]]),
        },
        'columbine': {
            'Flume': ('green', [[(406.4, 479.1), (418.2, 501.1)]]),
            'Ph.D.': ('green', [[(412.2, 507.5)]]),
            'Professor': ('green', [[(429.6, 526.8), (391.9, 543.1)]]),
            'Graduate': ('green', [[(441.6, 549.2), (401.1, 560.7)]]),
            'Apprentice': ('green', [[[(443.9, 561), (418, 567.7)], (411.4, 569.5)]]),
        },
        'couloir': {
            'Monkey Brains': ('expert', [[(509.8, 291.9), (427.8, 349.3)]]),
            'Monkey Gully': ('expert', [[(496.2, 315.6), [(425.7, 363.3), (418.2, 367.4)]]]),
            'Sun Dog': ('expert', [[(470.1, 373.2), (418.1, 383.5)]]),
            'Gelande': ('expert', [[(471.7, 397.2), [(431.1, 392.5), (420, 394)]]]),
            'Monkey Launch Chutes': ('expert', [[(470.3, 323.8)], [(482.4, 315.7)], [(492.5, 310.1)]]),
        },
    },
    'couloir': {
        'frontside': {
            'Styx': ('black', [[(1200.2, 384.8), (1722.8, 916.5)]]),
            'Brimstone': ('black', [[(1150.8, 419), (1708.6, 1030.9)]]),
        },
        'couloir': {
            "Virgil's Traverse": ('green', [[(992, 305.6), (1234.5, 337.1)]]),
            'Ferryman': ('blue', [[(997.1, 325.3), (1192.8, 392.3)]]),
            'Dark Wood': ('black', [[(1023.5, 372.3), (1101.4, 623.3)]]),
            'Redemption': ('expert', [[(992.2, 392.4)]]),
            'Treachery': ('expert', [[(994.5, 529.5), (1058.8, 1087.1)]]),
            'Abandon Hope': ('expert', [[(1090, 740), (1170.5, 1189.8)]]),
            'Monkey Brains': ('expert', [[(1220, 860.6), (1236.9, 1366.4)]]),
            'Monkey Gully': ('expert', [[(1390.7, 758.5), (1282.7, 1385.9)]]),
            'Charon': ('black', [[(1092.6, 689.5), (1536.1, 914.9)]]),
            'Sun Dog': ('expert', [[(1647.5, 1155.2), (1375.3, 1539.7)]]),
            'Gelande': ('expert', [[(1826.3, 1314.7), (1463.8, 1689.2)]]),
            'Grand Colorado Couloir': ('expert', [[(962.1, 461.2), (686.6, 1159.7)], [(491.8, 1285.9)]]),
            'Monkey Launch Chutes': ('expert', [[[(1300, 891)]]]),
        },
    },
}

UNNAMED = [
    ((916.1, 468.9), 'from Hermosa Parkway to Salvation'),
    ((509.3, 493.2), 'below Yellow Brick Road, by Lower Pando'),
    ((1333.3, 321.2), "from Chet's to Legends, across Blackburn's Bash"),
    ((1050.9, 445), 'from Deadspike to Hermosa Parkway'),
    ((1129.6, 257.5), "into Major Fun from Vincent's side"),
    ((1130.3, 265.7), "into Major Fun from Vincent's side"),
    ((1349.3, 395.3), "below Legends, beside Blackburn's Bash"),
    ((849, 427.8), "from Hermosa Parkway's upper end down past Salvation, its first part"),
    ((891.5, 515.9), 'the same line, down to Lift 3'),
]


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
