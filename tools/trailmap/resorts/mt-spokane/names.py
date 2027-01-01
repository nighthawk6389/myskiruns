"""Mt. Spokane's runs as its two maps print them, read on zoomed tiles of each with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of each PDF's page. prepare.py makes each run's lines from them (tools/trailmap/join_names.py has
a line's parts).

READING: per map, (NAME, rating, [line, ...]). A rating is the printed symbol's, which is the line's colour: green a circle, blue a square,
black a diamond. Twelve runs are on both maps.

Settled on the tiles, by the resort's own trail report (report.json) and by OpenStreetMap's runs:
- To Parkway Express is printed TO PARWKAY EXPRESS, twice: a slip, for the lift of that name.
- Lu's Laine and Skid Row are so printed; the report has Lu's Lane and Skid Road. B29 is B-29 there.
- Lost 200 is two lines, either side of the Illuminator, each with the name: one run, which the report has as an upper and a lower half.
- Lamonga goes on as Lamonga Pass, a name each on the map; the report has the second only. Both are "freestyle terrain", as the Half Hitch
  Terrain Park is, whose line is green.
- Trail to Ridge Run goes behind the ridge on the front map: two lines. Its second is a filled ribbon, read by points; the back map has all of it.
- South Meadows, Elbow, Lost Woods, Gates Park, New Bowl and Short Shot are a symbol and a name: a marker at the symbol. Gates Park is woods
  with a black diamond, not a terrain park.
"""

READING = {
    'front': [
        ('No Alibi', 'black', [[(835.8, 230.2), (699.9, 330.6), (482.6, 531.8)]]),
        ("Al's Alley", 'black', [[(866.1, 253.4), (789.6, 300.8)]]),
        ('Meadows', 'black', [[(910.1, 256.8), (852.4, 317.2)]]),
        ('Upper Siesta', 'black', [[(754.3, 352.4), (689.7, 392.8)]]),
        ("Smuggler's Notch", 'black', [[(781.5, 381.5)]]),
        ('Roller Coaster', 'black', [[(703.1, 425.4), (622.0, 491.0)]]),
        ('Powder Shoot', 'black', [[(605.3, 374.6), (450.8, 514.8)]]),
        ('Hourglass', 'black', [[(524.3, 381.9), (444.0, 465.6)]]),
        ('Teakettle', 'black', [[(438.4, 345.4), (329.3, 385.1)]]),
        ('Jump Hill', 'black', [[(495.0, 578.4), (424.8, 623.3)]]),
        ('Siesta', 'blue', [[(493.0, 494.0), (414.2, 496.0)]]),
        ('B29', 'blue', [[(302.9, 395.8), (333.1, 599.7)]]),
        ('To Vista Cruiser', 'green', [[(690.8, 594.6), (396.5, 623.7)]]),
        ('Gold Cross', 'green', [[(910.7, 217.8), (1029.5, 255.6)]]),
        ('High Five', 'green', [[(1045.9, 241.3), (1090.9, 288.8)]]),
        ('South Meadows', 'black', [[[(657.0, 292.1)]]]),
        ('Elbow', 'black', [[[(470.3, 380.5)]]]),
        ('Lost Woods', 'black', [[[(360.5, 421.9)]]]),
        ('Two Face', 'black', [[(923.9, 340.3), (797.5, 547.8)]]),
        ('Big 200', 'black', [[(1031.2, 324.2), (889.9, 520.5)]]),
        ('Lost 200', 'black', [[(1045.3, 395.5), (901.3, 436.8)], [(706.6, 516.2), (541.5, 552.8)]]),
        ("Allison's Way", 'blue', [[(1061.2, 382.1), (1048.2, 491.0)]]),
        ('Rulon Run', 'blue', [[(715.9, 557.5)]]),
        ('Upper Northwest Passage', 'blue', [[(1010.1, 262.1), (1104.5, 316.9)]]),
        ('Old Northwest', 'black', [[(1124.8, 312.8), [(1134, 312.5), (1145, 314.5), (1154, 318), (1163, 324.5), (1169, 332)], (1173.5, 345.0)]]),
        ('Skookum', 'blue', [[(1133.7, 301.2), (1203.6, 316.9)]]),
        ('Rock Slide', 'black', [[(1116.4, 328.1), (1174.8, 378.0)]]),
        ('Northwest Passage', 'green', [[(1204.8, 381.8), (1145.0, 496.2)]]),
        ('Gates Park', 'black', [[[(1099.8, 399.0)]]]),
        ('Upper Nastar', 'blue', [[(1292.1, 423.5), (1150.5, 508.1)]]),
        ('Lower Nastar', 'blue', [[(1116.9, 545.6), (1014.5, 629.1)]]),
        ("Swede's Folly", 'blue', [[(1365.2, 443.2), (1251.8, 484.0)]]),
        ('Cat Track', 'green', [[(1346.8, 507.8), (1222.8, 530.1), (1025.1, 555.0), (837.5, 585.7)]]),
        ('New Bowl', 'blue', [[[(934.6, 614.4)]]]),
        ('Crash & Burn', 'green', [[(1278.4, 580.8), (1123.0, 622.1)]]),
        ('Trail to Ridge Run', 'blue', [[(1280.9, 354.6)], [[(1638.5, 384.7), (1643, 384.2), (1648, 385.5), (1652, 388.8), (1656, 393), (1660, 395.5), (1667, 397.6), (1678, 400.6), (1690, 403.8), (1695.5, 405.5), (1699.5, 409), (1703.5, 416)]]]),
        ('To Hidden Treasure', 'blue', [[(1455.8, 407.2), (1588.0, 409.9)]]),
        ("Johnson's Run", 'green', [[(822.1, 638.9), (700.5, 715.3)]]),
        ('Ego Flats', 'green', [[(759.8, 629.5), (680.3, 685.8)]]),
        ('Short Shot', 'blue', [[[(869.6, 652.4)]]]),
        ('To Parkway Express', 'green', [[(1474.8, 355.8), (1413.2, 400.2)]]),
        ('Pond Run', 'green', [[(1428.1, 357.1), (1328.1, 398.9)]]),
        ('Sasquatch Crossing', 'green', [[(1497.5, 365.0), [(1490.5, 380), (1481, 391)], (1456.7, 411.5)]]),
        ('Half Hitch Terrain Park', 'green', [[(1398.2, 466.7)]]),
        ("Kevin's Cut", 'black', [[(1186.5, 540.8), (1125.7, 605.0)]]),
        ('Lamonga', 'blue', [[(1339.3, 576.3), (1511.7, 659.2)]]),
        ('Lamonga Pass', 'blue', [[(1729.4, 723.7), (1912.3, 738.8)]]),
        ('Exterminator', 'black', [[(1429.6, 505.9), (1579.3, 664.7)]]),
        ("Lu's Laine", 'black', [[(1457.0, 471.4), (1717.0, 642.9)]]),
        ("Qualchan's Leap", 'black', [[(1631.2, 420.4), (1816.1, 565.4)]]),
        ('Bail Out', 'green', [[(1775.7, 500.2), (1832.7, 500.4)]]),
        ('Ridge Run', 'blue', [[(1702.9, 426.5), (1935.3, 536.8)]]),
        ('Skid Row', 'black', [[(1761.8, 427.0), (1928.8, 479.2)]]),
    ],
    'back': [
        ('Yellowbrick Road', 'green', [[(620.7, 124.6), (767.8, 136.2)]]),
        ('Cub Crossing', 'green', [[(534.5, 146.0), (683.2, 161.2), (799.1, 160.8)]]),
        ("Jim's Gem", 'green', [[(846.5, 184.1), (901.1, 221.8)]]),
        ('Big Timber', 'green', [[(898.1, 295.2), (1006.3, 442.1)]]),
        ("Gary's Glory", 'blue', [[(750.0, 171.9), (850.3, 254.3)]]),
        ('Secret Squirrel', 'blue', [[(722.7, 205.0), (861.6, 339.5)]]),
        ("Caren's Colors", 'blue', [[(603.1, 156.5), (749.5, 308.9)]]),
        ('Broken Thumb', 'green', [[(801.5, 344.7), (890.4, 364.4)]]),
        ('Yeti Crossing', 'green', [[(611.7, 404.3), (809.5, 440.6)]]),
        ('Slingshot', 'black', [[(534.1, 171.3), (517.3, 341.9)]]),
        ('Pinball', 'black', [[(551.8, 231.3), (573.4, 328.8)]]),
        ('Gold Cross', 'green', [[(462.6, 150.9)]]),
        ('High Five', 'green', [[(504.9, 163.4), (405.9, 176.5)]]),
        ('Skookum', 'blue', [[(369.5, 179.3), (319.9, 210.2)]]),
        ('Trail to Ridge Run', 'blue', [[(302.2, 252.3), (205.3, 294.7)]]),
        ('To Parkway Express', 'green', [[(199.4, 225.6), (121.2, 245.1)]]),
        ('Sasquatch Crossing', 'green', [[(167.4, 245.1), (37.6, 259.6)]]),
        ('Pond Run', 'green', [[(237.5, 221.4)]]),
        ('To Hidden Treasure', 'blue', [[(76.9, 265.6)]]),
        ("Qualchan's Leap", 'black', [[(115.2, 311.7), (48.2, 379.6)]]),
        ('Bail Out', 'green', [[(85.6, 408.8)]]),
        ('Ridge Run', 'blue', [[(211.8, 239.7), (51.7, 481.6)]]),
        ('Skid Row', 'black', [[(218.2, 314.1), (122.7, 438.1)]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
