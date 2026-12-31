"""Mt. Hood Skibowl's runs as its map prints them, read on zoomed tiles of the map with the found lines numbered over it
(tools/trailmap/line_tiles.py), in units of lines.UNIT px of the picture, points on the lines' own ink. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per chair, and the Outback: (NAME, rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a
diamond, expert two diamonds, park the orange pill.

Settled on the tiles and by OpenStreetMap's runs (work/skibowl/osm.json, from tools/trailmap/osm_check.py fetch):
- A line stops at its run's name or symbol and goes on after it: each is carried through them. A symbol stands next to its name, and the
  line beyond it is that name's: West Boundary's goes on to Red Label's name, Red Label's to Black Label Pitch's, and that one's to the
  foot of Fistful of Willows, where Log Road begins, as in OpenStreetMap.
- No symbol of their own: Pizzaz, Hanna Ridge, Peak Hike, Shortcut (black lines) and Lower Left (green).
- East Traverse goes down to where Carolyn's Woods leaves it; the rest of its line is Scotty's Way.
- Upper Cutoff goes down to where TT5 leaves it; the rest of its line is Kelly's Cut.
- Fistful of Willows leaves Ruins of Bruun (Lower Cutoff joins it there); below the fork Ruins of Bruun's line is Gunsight Notch.
- Hanna Ridge goes to where Treviso's Traverse leaves it; the rest of its line is Peak Hike, up to Tom Dick Peak.
- Skyline goes down to the top of the Multorpor chair, High Road from there to the warming hut; Roundhouse down to Skidaddle, Expressway from
  there to the base.
- The middle of Broadway is drawn as the Multiverse Terrain Park, in orange, between two orange pills.
- Jesse's Flight Rope Tow Park is the orange line between two pills beside its rope tow (5). Kev's Korner Terrain Park has only its sign, by
  the ski school's conveyor (6): a marker there. Tom Dick Bowl, Outback Glades and Five Lakes Basin are a name and two diamonds: markers.
- The Chutes are three dashed lines under one name. Others are dashed too; the key does not say why.
- Not runs: the yellow band (uphill travel), Lake Road, West Summit Loop Trail and Machine Road (cross country), the lifts, the boundaries.
"""

# drawn lines too short, or too close to a letter, for lines.py
SHORT_LINES = [
    ('black', [(611.8, 178.7), (610.0, 182.2)]),
    ('black', [(626.8, 242.6), (633.1, 251.5)]),
    ('black', [(679.8, 144.3), (673.6, 155.9)]),
    ('black', [(670.0, 194.3), (672.1, 200.5)]),
    ('black', [(808.4, 101.4), (806.6, 104.3)]),
    ('black', [(790.0, 119.2), (784.0, 122.9)]),
    ('black', [(809.6, 158.9), (800.6, 168.5)]),
    ('black', [(798.7, 201.9), (794.5, 208.8)]),
    ('black', [(760.1, 226.2), (755.3, 228.6)]),
    ('black', [(680.3, 327.9), (676.6, 330.1)]),
    ('black', [(522.8, 225.4), (519.9, 227.3)]),
    ('black', [(490.2, 250.8), (486.8, 254.3)]),
    ('black', [(550.8, 269.1), (550.5, 272.7)]),
    ('black', [(566.8, 216.5), (568.5, 220.1)]),
    ('black', [(589.6, 242.9), (591.6, 245.1)]),
    ('black', [(893.9, 127.5), (895.7, 129.4)]),
    ('black', [(945.8, 127.4), (961.2, 128.9)]),
    ('black', [(1013.5, 128.8), (1018.8, 128.3)]),
    ('black', [(861.5, 288.2), (863.8, 291.3)]),
    ('green', [(588.1, 250.9), (586.4, 251.4)]),
    ('green', [(561.1, 274.3), (560.0, 275.7)]),
    ('green', [(536.6, 503.8), (535.7, 511.0)]),
    ('blue', [(665.6, 409.3), (665.8, 414.6)]),
    ('blue', [(582.8, 403.1), (580.1, 407.7)]),
    ('green', [(491.7, 266.4), (489.8, 268.6)]),
    ('orange', [(327.7, 350.1), (324.9, 353.5)]),
    ('black', [(83.1, 374.8), (82.6, 379.5)]),
]
READING = {
    'upper-bowl': [
        ('Skyline', 'green', [[(772.3, 100.2), (619.1, 162.4), [(529.6, 220.6)], ((528.2, 231.1), (502.3, 256.5))]]),
        ('East Traverse', 'black', [[(727.5, 123.2), ((645.2, 162.3), (613.3, 174.5))]]),
        ("Carolyn's Woods", 'black', [[(610.9, 180.45), (629.95, 247.05)]]),
        ("Scotty's Way", 'black', [[((620.9, 185.2), (613.3, 174.5)), (650.8, 255.8)]]),
        ('Oh Shoot', 'black', [[(651.9, 164.7), (661.1, 237.6)]]),
        ('Anthrax', 'black', [[(676.7, 150.1), (671.05, 197.4)]]),
        ('Accelerator', 'black', [[(703.5, 135.5), (675.2, 214.8)]]),
        ('Radical', 'black', [[(727.2, 134.4), (686.9, 228.3)]]),
        ('Cannonball', 'black', [[(756.2, 118.4), (711.4, 206.6)]]),
        ('Canyon', 'black', [[(785.7, 116.9), (729.9, 184.5), (683.5, 261.7)]]),
        ('Pizzaz', 'black', [[(807.5, 102.85), (787.0, 121.05)]]),
        ('Cliffhanger', 'black', [[(816.5, 114.0), (775.5, 168.5), (748.2, 178.2)]]),
        ('Calamity', 'black', [[(805.1, 163.7), (756.0, 218.7), (710.6, 272.3)]]),
        ("Jane's", 'black', [[(796.6, 205.35), (783.3, 217.5), (757.7, 227.4)]]),
        ('West Wall', 'black', [[(776.3, 235.2), (710.0, 287.5)]]),
        ("Bob Strand's Downhill", 'black', [[(821.4, 112.5), (795.4, 218.2), ((721.8, 296.0), (719.8, 298.0))]]),
        ('Dog Foote', 'black', [[((716.6, 300.8), (719.8, 298.0)), (678.45, 329.0)]]),
        ('Upper Surprise', 'black', [[(521.35, 226.35), (488.5, 252.55)]]),
        ('Upper Reynolds', 'black', [[(565.1, 197.5), (550.65, 270.9)]]),
        ('Shortcut', 'black', [[(567.65, 218.3), (590.6, 244.0)]]),
    ],
    'outback': [
        ('Hanna Ridge', 'black', [[(854.2, 116.5), ((933.8, 126.3), (944, 126.5))]]),
        ('Peak Hike', 'black', [[((972.3, 119.1), (944, 126.5)), (1035.6, 106.4)]]),
        ('Banfield', 'expert', [[(848.2, 123.4), (830.0, 159.2), (818.1, 165.3)]]),
        ('Outback 1', 'expert', [[(861.9, 125.6), (874.3, 153.2)]]),
        ('Outback 2', 'expert', [[(894.8, 128.45), (909.8, 157.1)]]),
        ('Outback 3', 'expert', [[(926.8, 132.8), (937.7, 164.5)]]),
        ("Treviso's Traverse", 'expert', [[(953.5, 128.15), (1016.15, 128.55)]]),
        ('The Chutes', 'expert', [[(1044.6, 145.5)], [(1057.0, 149.4)], [(1073.2, 150.4)]]),
        ('Tom Dick Bowl', 'expert', [[[(1012.1, 164.4)]]]),
        ('Outback Glades', 'expert', [[[(965.6, 175.1)]]]),
        ('Five Lakes Basin', 'expert', [[[(891.8, 194.6)]]]),
        ('Upper Cutoff', 'expert', [[(839.4, 214.7), ((800.7, 281.7), (796.0, 298.2))]]),
        ('Lower Cutoff', 'expert', [[(835.7, 232.6), (862.65, 289.75)]]),
        ("Kelly's Cut", 'expert', [[((787.7, 301.5), (796.0, 298.2)), (722.2, 322.9), (696.0, 334.9)]]),
        ('TT5', 'expert', [[(804.5, 318.4), (822.7, 373.7)]]),
        ('Powder Keg', 'expert', [[(767.0, 273.9), (724.1, 316.0)]]),
        ('Ruins of Bruun', 'expert', [[(923.3, 217.6), ((889.2, 283.6), (883.4, 286.4))]]),
        ('Gunsight Notch', 'expert', [[((884.6, 300.2), (883.4, 286.4)), (856.2, 373.1)]]),
        ('Fistful of Willows', 'expert', [[(858.5, 294.3), (844.7, 381.5)]]),
        ('West Boundary', 'expert', [[(1044.0, 186.4), ((1012.6, 263.8), (1007.5, 284.5))]]),
        ('Red Label', 'expert', [[((1006.5, 288.0), (1007.5, 284.5)), ((965.0, 328.5), (952.8, 337.2))]]),
        ('Black Label Pitch', 'expert', [[((950.6, 340.2), (952.8, 337.2)), ((883.1, 389.1), (845, 391))]]),
        ('Log Road', 'expert', [[((801.0, 436.7), (845, 391)), (635.7, 510.8)]]),
    ],
    'lower-bowl': [
        ('Upper Entrance', 'blue', [[(609.6, 252.6), (667.8, 283.5)]]),
        ("Art's Corner", 'green', [[(604.8, 256.1), (663.0, 289.1)]]),
        ('Lower Left', 'green', [[(587.25, 251.15), (560.55, 275.0)]]),
        ('Middle Reynolds', 'black', [[(543.3, 284.9), (524.9, 362.4)]]),
        ('Lower Reynolds', 'green', [[(526.9, 389.7), (562.0, 511.2)]]),
        ("Joe's Run", 'green', [[(543.0, 491.5), (536.15, 507.4), (550.2, 546.7)]]),
        ('Low Road', 'green', [[(635.3, 322.5), (520.1, 375.3), (336.5, 414.5)]]),
        ('Lower Bowl', 'green', [[(649.7, 332.1), (603.4, 415.5), (580.8, 532.5)]]),
        ('Rock Garden', 'green', [[(658.0, 337.4), (616.7, 403.4)]]),
        ("Bill's Gold", 'blue', [[(675.9, 340.0), (640.9, 430.6)]]),
        ('Fire Hydrant', 'blue', [[(665.7, 411.95), (665.8, 425.0), (630.9, 500.0)]]),
        ('Tally Ho', 'blue', [[(581.45, 405.4), (564.8, 456.2)]]),
        ("Jesse's Flight Rope Tow Park", 'park', [[[(595.6, 535.3), (595.0, 537.9), (592.0, 550.4), (589.0, 562.9), (588.2, 565.7)]]]),
        ("Kev's Korner Terrain Park", 'park', [[[(630.7, 585.7)]]]),
    ],
    'multorpor': [
        ('High Road', 'green', [[((504.0, 258.9), (502.3, 256.5)), (565.5, 279.8), (645.9, 308.1)]]),
        ('Broadway', 'green', [[(490.75, 267.5), ((458.5, 288.1), (434.7, 296.4)), [(432.1, 297.9), (428.7, 299.9),
            (425.6, 302.0)]], [(317.2, 359.9), (264.1, 416.1)]]),
        ('Easy Street', 'green', [[((404.7, 299.9), (434.7, 296.4)), (321.0, 330.8)]]),
        ('Multiverse Terrain Park', 'park', [[(407.1, 315.1), (326.3, 351.8)]]),
        ('Surprise', 'blue', [[(454.4, 262.0), (393.6, 280.5), (363.6, 297.4)]]),
        ('Mt Hood Lane', 'blue', [[(382.6, 332.5), (295.4, 413.8)]]),
        ('Spotlight', 'black', [[(487.1, 286.1), (376.5, 374.1)]]),
        ('Wildfire', 'black', [[(504.8, 284.4), (436.8, 335.1)]]),
    ],
    'cascade': [
        ('Roundhouse', 'green', [[(92.3, 309.5), (125.1, 309.0), (166.0, 357.0)]]),
        ('Expressway', 'green', [[(167.6, 381.1), (153.0, 429.6)]]),
        ('Parent Trap', 'green', [[(181.1, 343.2), (255.7, 392.7)]]),
        ('Stumpgarden', 'black', [[(92.5, 317.2), (153.2, 347.7)]]),
        ('Skidaddle', 'blue', [[(105.9, 340.8), (175.3, 377.0), (229.3, 430.1)]]),
        ('Challenger', 'black', [[(102.3, 349.7), (140.9, 420.3)]]),
        ("Maryanne's Raceway", 'black', [[(81.5, 359.3), (133.9, 442.3)]]),
        ('Yumper', 'black', [[(82.85, 377.15), (91.3, 425.0)]]),
        ('Rhododendron', 'black', [[(52.0, 336.5), (67.2, 423.5), (94.4, 432.1)]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
