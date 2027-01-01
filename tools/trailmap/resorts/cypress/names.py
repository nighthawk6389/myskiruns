"""Cypress Mountain's runs as its two 2026-27 maps print them, read on zoomed tiles of each with the found lines numbered over it
(tools/trailmap/line_tiles.py), in lines.py's units. prepare.py makes each run's lines from them (tools/trailmap/join_names.py has a
line's parts).

READING: per map, (NAME, rating, [line, ...]). A rating is the printed symbol's, which is the line's colour: green a circle, blue a
square, black a diamond, expert two diamonds, park the orange pill. Ski Out has no symbol: green, as its line.

Settled on the tiles, by the 2017 to 2023 editions (skimap.org, maps 12887, 14480, 28143) and by OpenStreetMap's runs
(tools/trailmap/osm_check.py topo):
- A name lies on its run's line, which shows between its words: BLOW BY, THE B HIP have their hyphens from the resort's trail list.
- Crazy Raven has two heads, one from Panorama (OpenStreetMap's begins there); Shore Line and Top Gun fork, as they do there.
- Fork and Lower Fork are one line: Lower Fork from where Cascade leaves it. Upper Bowen and Bowen Face are one too, from symbol to
  symbol: Bowen Face from the way across the slope, which is where OpenStreetMap has one become the other.
- Slash's line is lost to the line finder where trees touch it: that stretch is read by its points.
- Horsefly Canyon's line and Upper Rainbow's run between the two lines of their names.
- Cat Track Park is the upper half of Cat Track, and the line there is Cat Track's: the park is a marker at its pill. The other three
  parks are orange areas: the line down the middle of each.
- The glades are a symbol and a name among the trees: a marker at the symbol.
- The short green line from Panorama's foot to the Lions Express has no name on any edition, nor in OpenStreetMap: no overlay.
- Detention Glades to Darkside: two diamonds each. Shore Glades has one.
"""

READING = {
    'black': [
        ('Shore Line', 'black', [[(386.5, 179.5)], [(369.5, 205.6)]]),
        ('Shore Glades', 'black', [[[(393.2, 151.2)]]]),
        ("Benny's", 'blue', [[(114.0, 288.0)]]),
        ('Black Fly', 'expert', [[(181.1, 282.3)]]),
        ('Meteor', 'expert', [[(191.5, 333.9)]]),
        ('Black on Black', 'expert', [[(213.6, 370.8)]]),
        ('First Sun', 'black', [[(231.5, 417.2)]]),
        ('Crazy Raven', 'blue', [[(366.8, 423.5)], [(434.6, 271.3)]]),
        ('Upper Coyote 7', 'black', [[(376.3, 332.8)]]),
        ('Lower Coyote 7', 'blue', [[(274.7, 454.9)]]),
        ('3 Bears', 'blue', [[(363.1, 540.2)]]),
        ('Access to Raven Ridge', 'blue', [[(614.0, 528.3)]]),
        ("Bilodeau's Gold", 'black', [[(473.8, 417.8)]]),
        ('Ride Out', 'blue', [[(544.6, 119.6)]]),
        ('Unrun', 'blue', [[(621.5, 120.7)]]),
        ('Panorama', 'green', [[(508.1, 277.9)]]),
        ('Blow-By', 'black', [[(514.5, 235.4)]]),
        ('Windjammer', 'green', [[(614.0, 358.8)]]),
        ('Detention Glades', 'expert', [[[(653.0, 171.2)]]]),
        ('The B-Hip', 'black', [[(683.8, 211.5)]]),
        ('Hose Side', 'black', [[(708.7, 247.5)]]),
        ('Trumpeter', 'black', [[(734.3, 225.4)]]),
        ('Lower Trumpeter', 'black', [[(797.6, 344.2)]]),
        ('PGS', 'blue', [[(774.5, 209.5)]]),
        ('Fork', 'blue', [[((711.4, 105.7), (868.0, 312.0))]]),
        ('Lower Fork', 'blue', [[((935.1, 487.4), (868.0, 312.0))]]),
        ('Cascade', 'blue', [[(881.6, 413.3)]]),
        ('Ski Out', 'green', [[(758.1, 486.0)]]),
    ],
    'strachan': [
        ('Glades', 'black', [[(100.2, 92.3), (78.2, 153.8)]]),
        ('T-33', 'blue', [[((125.8, 92.2), (124.3, 116.0)), ((143.4, 185.4), (176.0, 186.3)), ((234.9, 186.0), (218.0, 185.4))]]),
        ('Tomcat', 'black', [[(135.2, 92.2), ((165.4, 136.2), (160.0, 135.0))]]),
        ('Rip Cord', 'black', [[(167.4, 94.2), ((269.0, 157.4), (238.0, 138.0))]]),
        ('Horsefly Canyon', 'blue', [[[(123.0, 154.3), (127.0, 155.8), (131.0, 157.4), (134.5, 159.0), (139.0, 161.8), (143.3, 165.3),
                                       (147.6, 169.8), (151.0, 174.0), (153.2, 177.6), (155.0, 182.6)]]]),
        ('Top Gun', 'expert', [[(97.9, 241.0), (116.7, 446.2)], [(203.0, 497.4)]]),
        ('Area 51 Glades', 'expert', [[[(135.5, 338.4)]]]),
        ('Sunshine Face Glades', 'expert', [[[(58.8, 375.2)]]]),
        ('Humpty Dumpty', 'blue', [[((346.3, 209.8), (346.5, 229.0)),
                                     [(347.6, 232.0), (348.6, 238.4), (350.2, 244.8), (351.0, 251.2), (351.2, 257.6), (350.6, 264.0),
                                      (349.0, 270.4), (347.2, 276.0), (345.4, 281.6), (343.4, 287.2), (341.4, 295.2), (340.2, 301.6),
                                      (339.9, 307.2)], (341.8, 314.2)]]),
        ('Horizon', 'blue', [[((461.9, 235.0), (425.0, 270.5)), ((342.7, 350.2), (318.0, 383.0)), (249.8, 510.2),
                              ((450.2, 605.5), (394.5, 593.6))]]),
        ('Horizon Bypass', 'blue', [[[(301.0, 480.6), (303.5, 481.7), (307.5, 484.2), (313.0, 487.6), (318.2, 491.5), (322.3, 496.2),
                                      (325.3, 501.0), (327.2, 507.0), (327.0, 513.0), (324.6, 519.0), (321.0, 524.4), (316.5, 529.6),
                                      (312.0, 534.4), (308.8, 539.3), (307.2, 544.0), (308.2, 549.0), (311.0, 553.6)]]]),
        ('Primary Power', 'blue', [[(316.2, 477.0), (443.0, 494.2)]]),
        ('Gibsons', 'black', [[[(401.8, 194.5), (402.2, 199.0), (402.6, 203.5), (403.2, 209.0), (404.3, 217.0), (405.8, 224.0),
                                (407.4, 231.0), (408.8, 237.0)], ((413.5, 250.0), (409.8, 243.5))]]),
        ('Gibsons Glades', 'expert', [[[(382.0, 244.2)]]]),
        ('Upper Rainbow', 'black', [[[(411.5, 303.8), (413.6, 307.8), (415.3, 312.0), (416.1, 316.5), (416.1, 321.0), (415.3, 326.0),
                                      (413.8, 331.0), (411.4, 335.4), (407.0, 340.0)]]]),
        ('Rainbow', 'black', [[(411.5, 365.4), (513.4, 558.2)]]),
        ('Bowen West Glades', 'expert', [[[(457.8, 350.3)]]]),
        ('Sunrise Park', 'park', [[[(467.5, 268.0), (471.0, 283.0), (477.0, 299.0), (483.5, 315.0), (488.5, 327.5)]]]),
        ('Upper Bowen', 'black', [[(445.0, 213.8), (468.6, 245.0), [(501.9, 309.2), (505.1, 316.4), (509.8, 327.0),
                                                                                       (514.3, 336.9), (518.0, 344.4)]]]),
        ('Bowen Face', 'black', [[((531.4, 365.9), (518.0, 342.0)), (577.8, 453.0)]]),
        ('L.T.D', 'expert', [[[(514.5, 231.2)]]]),
        ('Cat Track', 'blue', [[(519.8, 213.1), (637.0, 245.4)]]),
        ('Cat Track Park', 'park', [[[(521.8, 171.2)]]]),
        ('Hutch', 'blue', [[[(613.7, 205.0), (617.0, 210.2), (621.2, 216.0), (626.0, 220.6), (631.0, 224.8), (636.0, 229.4), (641.0, 233.8),
                             (645.0, 236.8)], ((651.0, 239.4), (648.5, 238.3))]]),
        ('Elevator', 'expert', [[[(600.6, 250.4)]]]),
        ('Slash', 'black', [[((522.2, 266.7), (552.0, 270.6)), [(560.0, 271.2), (568.0, 273.1), (576.0, 274.9), (582.4, 276.6),
                                                                (588.8, 278.8), (594.0, 281.4), (598.4, 284.2), (601.4, 287.6)], ((605.0, 304.6), (600.5, 292.5)),
                             ((702.6, 399.8), (668.0, 371.5))]]),
        ('Under the Volcano Glades', 'expert', [[[(594.0, 342.2)]]]),
        ('Moons', 'black', [[(691.0, 311.4), (769.4, 378.6)]]),
        ('Crater Glades', 'expert', [[[(702.6, 344.4)]]]),
        ('Darkside', 'expert', [[[(737.0, 322.4)]]]),
        ('Collins', 'green', [[(627.4, 203.8), (773.0, 458.6), (680.2, 559.9), (635.9, 587.1)]]),
        ('Shuttle', 'green', [[(652.6, 441.2), (735.4, 459.0)]]),
        ('Blaster', 'blue', [[(660.2, 454.7), ((741.4, 476.4), (727.5, 474.8))]]),
        ('Hut Run', 'blue', [[(663.0, 482.2), (761.4, 491.9)]]),
        ('Webb Site', 'blue', [[[(657.5, 489.3), (662.5, 492.0), (670.0, 495.6), (676.0, 499.0), (680.2, 503.2), (684.0, 508.6),
                                 (687.0, 514.6), (687.7, 520.0), (686.0, 526.0), (682.8, 531.0)], (673.1, 539.5)]]),
        ('Midway Park', 'park', [[[(620.8, 474.0), (622.5, 490.0), (627.0, 510.0), (633.0, 530.0), (639.0, 550.0), (644.3, 566.0)]]]),
        ('Lower Bowen', 'blue', [[(621.1, 464.6), (595.6, 577.4)]]),
        ('Collins Park', 'park', [[[(753.0, 548.0), (742.0, 557.5), (728.0, 570.5), (712.0, 585.0), (697.0, 599.0), (682.0, 612.0)]]]),
        ('Runway', 'green', [[(817.4, 529.4), (738.3, 606.7)]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
