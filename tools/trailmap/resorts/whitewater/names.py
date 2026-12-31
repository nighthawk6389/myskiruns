"""Whitewater's runs as its map prints them, read on zoomed tiles of its four photographs with the found lines and labels numbered over
them (lines.py), in units of lines.UNIT px of each picture. prepare.py makes each run's lines from them (tools/trailmap/join_names.py
has a line's parts): a name's label is a part too, by its middle line, so a run is line, label, line.

READING: per picture, (NAME, rating, [line, ...]). A rating is the one of the printed list beside the picture, which is the label's and
the line's colour: green easiest, blue more difficult, black most difficult, expert experts only (black with two diamonds).

Settled on the tiles:
- The black line down from the Summit ridge that ends at the label "Summit Ski Way" is Dynamite's top, which goes on below the label:
  the 2019 edition draws it through (skimap.org, map 14792).
- Backside Ski Way goes round the hairpin at the skier's left and back across under the Glory Chair to Backside Ski Out: the 2019
  edition prints its name on that part too (map 14790).
- Leave Some ends at Backside Ski Way's lower traverse, and the line below it is Silverline's.
- Bonanza begins at the top of the Summit Chair, round Ignitor and under the chair.
- Little Mucker runs on along the slow area to Lower Sluice Box.
- Yankee Girl is listed twice, green down to Little Mucker's line and blue below it: two trails of one name.
- Jack Leg has two lines, one above Backside Ski Way and one below, each with its name.
- Backside Ski Out has two short branches, to Glory Lodge and to first aid.
- Nickel & Dime's label says "Nickle & Dime"; the list and the status page have it right.
- A name with neither a line nor a dash at its ends is a marker: at its two diamonds, or just above the name where it has none.
"""

READING = {
    'raven': [
        ('Hummingbird Ski Way', 'green', [[(129.0, 482.1), (297.7, 523.9), (410.2, 560.8)]]),
        ('Base Area Ski Way', 'green', [[(189.2, 522.9), (199.8, 553.7), (286.5, 563.5), (367.9, 577.2)]]),
        ('Silver King Ski Way', 'green', [[(851.4, 328.9), (725.0, 320.8), (623.6, 316.8), (521.3, 326.8), (464.4, 335.5), (410.4, 339.6), (322.2, 350.3), (225.4, 385.2), (94.4, 416.2)]]),
        ('Upper Concentrator', 'green', [[(626.4, 356.1), (592.5, 397.0)]]),
        ('Crystal Ski Way', 'green', [[(611.0, 406.6), (663.8, 423.3), (725.4, 444.1), (774.6, 455.5), (820.0, 460.2), (866.4, 463.5), (902.7, 466.1)]]),
        ('Lower Sluice Box', 'green', [[(866.2, 501.3), (689.0, 554.0), (567.0, 575.2)]]),
        ('Kootenay Flats', 'green', [[(747.6, 334.9), (769.2, 373.0), (800.2, 401.5)]]),
        ('Little Mucker', 'green', [[(794.8, 360.7), (889.0, 410.8)]]),
        ('Yankee Girl', 'green', [[(818.3, 361.4), (822.7, 400.0)]]),
        ('Canadian Belle', 'blue', [[(192.8, 376.5), (136.8, 431.3), (105.8, 464.0)]]),
        ('Lower Huckleberry Trail', 'blue', [[(272.4, 376.6), (221.1, 426.9), (172.9, 477.0)]]),
        ('Hummingbird Trees', 'blue', [[[(67.8, 505.2)]]]),
        ('Ymir Ski Way', 'blue', [[(645.4, 219.8), (702.0, 233.6), (739.6, 277.5)]]),
        ('Jackpot', 'blue', [[(646.2, 388.1), (614.2, 477.2), (585.4, 540.5)]]),
        ('Silverledge', 'blue', [[(719.6, 392.0), (679.4, 490.3), (662.3, 535.2)]]),
        ('Upper Sluice Box', 'blue', [[(808.4, 267.9), (884.5, 306.8), (962.8, 365.1)]]),
        ('Monkey Trees', 'blue', [[[(879.5, 328.4)]]]),
        ("Racer's Line", 'blue', [[(816.2, 413.8), (839.4, 453.6), (855.8, 492.1)]]),
        ('Yankee Girl (blue)', 'blue', [[(829.0, 410.8), (855.5, 435.2), (886.9, 470.2)]]),
        ('Worth It', 'black', [[(249.1, 236.6), (219.2, 274.5), (185.8, 310.2)]]),
        ('Secret Chutes', 'black', [[(160.0, 336.5), (124.0, 363.8), (73.8, 400.7)]]),
        ('Grizzly Glades', 'black', [[(292.8, 239.1), (267.8, 282.9), (236.5, 328.4)]]),
        ('Upper Huckleberry Trail', 'black', [[(339.0, 238.4), (317.1, 296.8), (288.4, 357.6)]]),
        ('White Queen Ski Way', 'black', [[(584.9, 218.8), (505.0, 225.8), (396.9, 236.6)]]),
        ('Whole Lotta Love', 'black', [[(388.7, 243.5), (371.9, 290.0), (351.6, 334.4)]]),
        ('Nugget Trees', 'black', [[(307.7, 374.5), (278.6, 422.8), (249.8, 473.4)]]),
        ('Nugget', 'black', [[(362.5, 367.7), (345.6, 408.2), (345.2, 487.4)]]),
        ('Trolley Tracks', 'black', [[(444.8, 240.3), (436.1, 284.0), (429.5, 325.5)]]),
        ('Tramline Trees', 'black', [[(418.8, 369.2), (412.6, 431.3), (415.2, 515.6)]]),
        ('Tramline', 'black', [[(481.8, 297.3), (463.6, 382.5), (439.4, 486.4)]]),
        ('Fall Line', 'black', [[(573.1, 234.7), (560.5, 272.1), (548.2, 306.7)]]),
        ('Booster', 'black', [[(587.5, 275.7), (554.3, 351.8), (493.7, 470.7)]]),
        ("Raven's Nest", 'black', [[(662.2, 230.9), (651.6, 269.1), (638.1, 306.5)]]),
        ('Concentrator Trees', 'black', [[(607.7, 346.3), (559.0, 412.9), (492.0, 508.7)]]),
        ('Lower Concentrator', 'black', [[(568.6, 426.7), (518.0, 492.5), (480.2, 551.5)]]),
        ('Kootenay Belle', 'black', [[(758.3, 402.8), (750.5, 464.5), (740.1, 522.3)]]),
        ('Rockers', 'black', [[(797.5, 418.0), (797.5, 458.4), (794.6, 504.7)]]),
        ("Upper Goat's Ski Way", 'black', [[(779.6, 252.8), (841.8, 253.8), (917.1, 243.1)]]),
        ("Goat's Corner", 'black', [[(868.0, 265.7), (900.0, 291.5), (931.4, 318.8)]]),
        ('Goat Trees', 'black', [[(967.0, 238.5), (972.8, 277.8), (982.5, 316.1)]]),
        ("Lower Goat's Ski Way", 'black', [[(994.5, 338.1)]]),
        ("Goat's Ski Out", 'black', [[(1064.2, 422.4), (1017.5, 442.2), (968.6, 465.2)]]),
        ("Lower Goat's", 'black', [[(1080.7, 374.8)]]),
        ("Upper Goat's", 'expert', [[(1092.8, 218.2), (1087.6, 260.2), (1080.8, 319.9)]]),
        ("Jann's Gully", 'expert', [[[(1160, 235), (1144, 267), (1128, 299), (1118.5, 319)]]]),
        ('False Signal', 'expert', [[[(1184, 286), (1161.5, 315.5), (1139, 345), (1126, 362)]]]),
    ],
    'summit': [
        ('Hummer', 'green', [[(427.8, 558.7), (463.2, 569.5), (500.2, 573.2)]]),
        ('Joker', 'blue', [[(493.3, 222.5), (453.9, 291.4), (417.4, 323.1)]]),
        ('Motherlode', 'blue', [[(589.4, 220.6), (510.4, 264.1), (384.1, 442.0)]]),
        ('Sleeper Ski Way', 'blue', [[(596.3, 276.0), (537.3, 287.2), (474.4, 313.3)]]),
        ('Paydirt', 'blue', [[(576.1, 288.2), (517.0, 319.8), (463.1, 356.5)]]),
        ('Bonanza', 'blue', [[(681.8, 246.1), (593.2, 299.9), (525.4, 347.7), (490.2, 481.0)]]),
        ('Gold Pan', 'blue', [[(736.6, 241.6), (687.5, 299.2), (657.1, 302.4), (609.1, 308.2)]]),
        ('Summit Ski Way', 'blue', [[(882.8, 211.2), (797.5, 247.5), (754.4, 275.7)]]),
        ('Blast Ski Way', 'blue', [[(498.1, 409.8), (564.6, 428.8), (612.7, 440.8), (746.7, 481.5)]]),
        ('Summit Chair Ski Way', 'blue', [[(1044.8, 466.8), (890.2, 508.1), (728.5, 524.5)]]),
        ('Parking Lot Ski Way', 'blue', [[(1131.4, 494.7), (1073.2, 529.5), (996.9, 564.8)]]),
        ('Backside Ski Out', 'blue', [[(1170.6, 588.1), (1098.2, 579.0), (1019.6, 572.2)]]),
        ('Catch Basin', 'black', [[[(208.8, 251.8)]]]),
        ('C Shaft', 'black', [[(243.0, 322.8), (279.6, 352.1), (330.6, 393.1)]]),
        ('B Shaft', 'black', [[(270.1, 314.1), (292.6, 336.1), (339.9, 372.8)]]),
        ('A Shaft', 'black', [[(283.2, 301.5), (305.4, 321.0), (349.5, 357.5)]]),
        ('Catch Basin Ski Way', 'black', [[(450.4, 224.6), (365.5, 240.6), (302.1, 254.2)]]),
        ('Enchanted Forest', 'black', [[(310.5, 262.6), (345.6, 299.4), (385.9, 338.4)]]),
        ('High Grade', 'black', [[(392.2, 275.8), (417.4, 308.8)]]),
        ('Powder Keg Bowl', 'black', [[[(491.1, 197.4)]]]),
        ('Galena', 'black', [[(425.1, 238.2), (427.9, 267.2), (427.8, 297.9)]]),
        ('Stanger Steeps', 'black', [[(569.0, 245.6), (528.2, 270.2)]]),
        ('Sleeper', 'black', [[(617.0, 231.4), (585.5, 253.0), (522.4, 276.2)]]),
        ('Planet Dano', 'black', [[(637.2, 227.8), (609.4, 255.4), (564.7, 272.4)]]),
        ('Quicksilver Glades', 'black', [[[(609.7, 321.8)]]]),
        ('Ignitor', 'black', [[(658.5, 239.0)]]),
        ('Blast', 'black', [[(649.2, 316.1), (645.6, 383.2), (636.2, 474.3)]]),
        ('Diamond Drill', 'black', [[(796.2, 306.2), (869.8, 345.8), (957.1, 423.0)]]),
        ('Dynamite', 'black', [[(751.0, 232.0), (829.8, 283.1), (896.7, 313.8), (971.5, 399.1)]]),
        ('Glory Basin', 'black', [[[(869.0, 209.9)]]]),
        ('Pipeline', 'expert', [[[(148.8, 210.8)]]]),
        ('White Lightning', 'expert', [[[(175.8, 220.0)]]]),
        ('Terra Ratta', 'expert', [[[(731.5, 321.7)]]]),
        ('Diamond Glades', 'expert', [[[(940.2, 280.8)]]]),
        ('Sproulers', 'expert', [[[(1016.9, 271.2)]]]),
        ("Kuba's Corners", 'expert', [[[(1103.1, 290.3)]]]),
    ],
    'glory': [
        ('Summit Ski Way', 'blue', [[(579.8, 132.1)]]),
        ('Buckshot', 'blue', [[(517.9, 147.9), (479.2, 160.4), (419.6, 213.6)]]),
        ('Shrine Ski Way', 'blue', [[(401.2, 188.2), (352.9, 201.4), (342.9, 251.8)]]),
        ('Backside Ski Way', 'blue', [[(503.5, 302.8), (630.1, 318.8), (692.0, 326.1), (767.4, 338.2), (932.9, 405.3), (568.9, 535.8)]]),
        ('Backside Ski Out', 'blue', [[(146.1, 498.1), (351.8, 543.4), (554.5, 577.0)], [(590.3, 589.1)], [(641.6, 606.6)]]),
        ('Tailings', 'blue', [[(652.4, 123.6), (677.5, 147.7)]]),
        ('Claim Jumper', 'blue', [[(704.8, 159.3), (758.4, 216.0), (843.5, 257.1)]]),
        ('Morning Glory', 'blue', [[(663.3, 167.8), (752.8, 230.3), (851.5, 295.6)]]),
        ('Ramble On', 'blue', [[(665.5, 190.7), (747.0, 270.9), (814.1, 360.9)]]),
        ('Take Some', 'blue', [[(853.5, 349.3), (861.6, 383.0), (868.0, 417.6)]]),
        ('Leave Some', 'blue', [[(909.5, 379.7)]]),
        ('Nickel & Dime', 'blue', [[(759.2, 488.4), (760.7, 539.0), (762.2, 591.3)]]),
        ('Golddigger', 'blue', [[(827.8, 461.1), (833.6, 505.2), (840.9, 553.4)]]),
        ('Silverline', 'blue', [[(923.2, 425.0), (932.2, 463.0), (939.2, 504.7)]]),
        ('Glory Ski Way', 'blue', [[(951.8, 519.7), (894.2, 551.5), (785.8, 599.4)]]),
        ('Bound For Glory', 'black', [[(567.8, 233.6), (610.3, 361.9), (658.7, 517.8)]]),
        ('Det Cord', 'black', [[(601.0, 173.1), (650.8, 216.8), (692.4, 237.7)]]),
        ('Fuse', 'black', [[(555.4, 155.0), (581.5, 180.1), (605.5, 205.5)]]),
        ('Single Malt', 'black', [[(591.3, 206.3), (648.0, 234.2), (698.4, 247.2)]]),
        ('Back Burner', 'black', [[(590.4, 230.6), (639.6, 251.7), (699.6, 285.8)]]),
        ('Jack Leg', 'black', [[(593.3, 250.3), (628.2, 270.8), (662.3, 297.6)], [(742.2, 354.4), (752.8, 398.0), (760.2, 444.9)]]),
        ('Jack Leg Glades', 'black', [[(644.0, 341.0), (671.1, 399.8), (699.6, 460.6)]]),
        ('Lower Jack Leg Glades', 'black', [[(713.9, 495.0), (723.3, 556.0), (732.2, 621.5)]]),
        ('Trash Traverse', 'black', [[(701.3, 118.2), (753.1, 131.2)]]),
        ('Faceplant', 'black', [[(749.2, 166.9)]]),
        ('Trash Glades', 'black', [[(786.2, 181.0)]]),
        ('Ramble On Glades', 'black', [[(784.2, 471.2), (789.6, 525.0), (795.2, 581.9)]]),
        ('Old Growth Glades', 'black', [[(869.2, 436.6), (871.8, 491.8), (874.2, 544.5)]]),
        ('Copper Corner', 'black', [[(1010.6, 418.2), (1010.0, 478.9)]]),
        ('Gnarl Factor', 'expert', [[(219.5, 250.1), (127.5, 318.1), (50.1, 386.4)]]),
        ('Black Dog', 'expert', [[(268.4, 286.6), (207.8, 356.1), (133.5, 433.2)]]),
        ('Gus Bus Gully', 'expert', [[(344.4, 305.5), (290.0, 371.5), (219.0, 459.1)]]),
        ('Giddy Up Gully', 'expert', [[(366.6, 304.6), (334.7, 376.2), (300.8, 477.5)]]),
        ('Backside Bowl', 'expert', [[(526.8, 158.7), (503.6, 210.0), (476.3, 277.7)]]),
        ('Backside', 'expert', [[(413.2, 317.5), (397.6, 380.5), (379.8, 481.0)]]),
        ('Knee Deep Glades', 'expert', [[(492.8, 327.5), (495.6, 401.2), (499.8, 505.9)]]),
        ('Brake Line', 'expert', [[(552.2, 334.2), (552.0, 387.7), (552.2, 491.7)]]),
    ],
    'short-side': [
        ('Shrine Ski Way', 'blue', [[(404.2, 248.3), (522.7, 311.1), (617.4, 320.2)]]),
        ('Backside Ski Out', 'blue', [[(146.8, 600.9), (523.0, 749.1), (747.8, 723.2), (990.1, 581.2)]]),
        ('Short Side', 'expert', [[(369.4, 331.6), (284.9, 406.5), (166.4, 498.5)]]),
        ('Air Puppy', 'expert', [[(470.6, 371.3), (414.6, 455.4), (321.6, 584.2)]]),
        ('Gnarl Factor', 'expert', [[(570.1, 379.0), (592.2, 530.5), (607.8, 671.6)]]),
        ('Black Dog', 'expert', [[(652.5, 375.7), (728.7, 506.1), (788.4, 598.9)]]),
        ('Gus Bus Gully', 'expert', [[(693.8, 341.9), (832.2, 446.2), (933.6, 534.9)]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
