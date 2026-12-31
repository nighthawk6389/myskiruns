"""Red River's runs as its three maps print them, read on ruled close-ups (tools/trailmap/grid_crop.py), in points of each PDF's page.

NAMED: per panel, NAME: (colour, [(x, y), ...]), the middle of the name each time it is printed. The colour is the name's and its
line's: green easier, blue more difficult, black most difficult, orange a terrain park. Every line is a stroke that runs on under its
name, so prepare.py takes the one of that colour under each point.

ALSO: strokes of a named run that its name isn't on, a point on each:
- the short dashes at the two ends of a dashed line, and Mineshaft's two halves, which meet under its name;
- the short black line above WILD TURKEY is its second top: the resort's interactive map and OpenStreetMap both draw it as Wild Turkey's;
- on the base map Boomtown Face, Landing Strip and Pasture Ability come in from above with no name, each where the front map names it.

CUTS: a stroke that turns from one run into the next, (a point on it, the place, the run above, the run below). The interactive map and
OpenStreetMap's runs change there too: Cowpokes Cruise into Lariat at the Platinum Chair, Lariat into Gold Rush at the top of the Gold
Chair, Purkapiles Secret Trail into Whoopdedoo Haven where it crosses Golden Treasure, Moon Shadow into Cowpokes Cruise at the foot of
Cracker Jack.

BY_NAME: the four with no line, a stretch read down the printed name (and on to the park's orange pill).

UNNAMED: a line the map leaves without a name: the black one down from Lariat below Powder Keg. The 2006, 2012, 2017 and 2020 editions
have it without one too, and neither the resort's list nor its interactive map has it (OpenStreetMap calls it E - Town Ditch).
"""

NAMED = {
    'front-side': {
        'Main Street': ('blue', [(329, 375)]),
        'Kit Carson': ('blue', [(273, 428)]),
        "Linton's": ('blue', [(351, 406)]),
        'Ricochet': ('blue', [(436, 453)]),
        'Copper Toll Road': ('blue', [(191, 531)]),
        'Last Chance': ('blue', [(611, 364)]),
        'Lucky Strike': ('blue', [(593, 329)]),
        'Silverado': ('blue', [(642, 331)]),
        'True Grit': ('blue', [(733, 317)]),
        'Boomtown': ('blue', [(235, 705)]),
        'Downtown': ('blue', [(423, 653)]),
        'Broadway': ('blue', [(497, 643)]),
        'No Name': ('blue', [(505, 772)]),
        'Snappers': ('blue', [(500, 918)]),
        'Sidewinder': ('blue', [(357, 937)]),
        'Bear Trap': ('blue', [(569, 880)]),
        'Re-Run': ('green', [(661, 276)]),
        'Cowpokes Cruise': ('green', [(270, 500)]),
        'Lariat': ('green', [(625, 616)]),
        'Gold Rush': ('green', [(849, 1001)]),
        'Do Drop Inn': ('green', [(420, 981)]),
        'Prospectors Lane': ('green', [(518, 1046)]),
        'Gold Avenue': ('green', [(775, 1040)]),
        'Platinum Way': ('green', [(816, 1090)]),
        'Little Blue': ('green', [(868, 1100)]),
        'Maverick': ('black', [(310, 473)]),
        "Linton's Leap": ('black', [(368, 466)]),
        'Ute Chute': ('black', [(468, 442)]),
        'Liftline': ('black', [(436, 354)]),
        'EMS': ('black', [(476, 358)]),
        'Mineshaft': ('black', [(494, 394)]),
        'Chicken Drop': ('black', [(523, 517)]),
        'Dropout': ('black', [(530, 416)]),
        'Catskinner': ('black', [(595, 447)]),
        'Powder Keg': ('black', [(606, 533), (633, 497)]),
        'Bad Medicine': ('black', [(684, 457)]),
        'Wild Turkey': ('black', [(705, 342)]),
        'Bumps R Us': ('black', [(768, 301)]),
        "Rainbow's End": ('black', [(790, 298)]),
        'Miners Alley': ('black', [(298, 670)]),
        'Tailings': ('black', [(284, 787)]),
        'Boomtown Face': ('black', [(291, 960)]),
        'Cowboys Gulch': ('black', [(698, 739)]),
        'Airplane': ('black', [(768, 747)]),
        'Landing Strip': ('black', [(829, 866)]),
        'Pasture Ability': ('black', [(881, 837)]),
        "Toni's Twist": ('black', [(623, 1040)]),
        'The Face': ('black', [(746, 1148)]),
    },
    'backside': {
        'Golden Treasure': ('green', [(332, 352), (982, 760)]),
        'Buffalo': ('green', [(398, 397)]),
        'La Belle': ('green', [(254, 491)]),
        'Moon Star': ('green', [(221, 582)]),
        'Purkapiles Secret Trail': ('green', [(656, 398), (830, 358)]),
        'Cow Patty Lane': ('green', [(598, 530)]),
        'Sunnyside': ('green', [(658, 260)]),
        'Jayhawk': ('green', [(784, 306)]),
        'Re-Run': ('green', [(706, 210), (1188, 292)]),
        'Whoopdedoo Haven': ('green', [(469, 795)]),
        'Moon Shadow': ('green', [(1189, 454)]),
        'Cowpokes Cruise': ('green', [(1457, 764)]),
        'Dipsy Doodle': ('green', [(1568, 651)]),
        'Backslider': ('blue', [(958, 471)]),
        'Green Acres': ('blue', [(1137, 553)]),
        'Cracker Jack': ('blue', [(1285, 520)]),
        'Last Chance': ('blue', [(1554, 391)]),
        'Main Street': ('blue', [(1717, 558)]),
        'Bobcat': ('blue', [(1563, 590)]),
        'Catskinner': ('black', [(1493, 308)]),
        'Ute Chute': ('black', [(1743, 442)]),
    },
    'base-camp': {
        'Sidewinder': ('blue', [(142, 51)]),
        'Downtown': ('blue', [(331, 69)]),
        'Snappers': ('blue', [(428, 70)]),
        'Broadway': ('blue', [(611, 112)]),
        'Bear Trap': ('blue', [(448, 191)]),
        'Do Drop Inn': ('green', [(242, 96)]),
        'Prospectors Lane': ('green', [(378, 256)]),
        'Gold Avenue': ('green', [(778, 175)]),
        'Platinum Way': ('green', [(799, 272)]),
        'Gold Rush': ('green', [(991, 131)]),
        'Little Blue': ('green', [(931, 253)]),
        "Toni's Twist": ('black', [(491, 246)]),
        'The Face': ('black', [(608, 309)]),
    },
}
ALSO = {
    'front-side': {'Cowpokes Cruise': ('green', [(293, 359)]), 'Gold Rush': ('green', [(883, 1042)]),
                   'Mineshaft': ('black', [(497, 350), (496, 455)]), 'Wild Turkey': ('black', [(697, 300)])},
    'backside': {},
    'base-camp': {'Boomtown Face': ('black', [(90, 80)]), 'Landing Strip': ('black', [(1015, 34)]),
                  'Pasture Ability': ('black', [(1127, 45)]), 'Lariat': ('green', [(884, 28), (895, 44)])},
}
CUTS = {
    'front-side': [((270, 500), (493, 559), 'Cowpokes Cruise', 'Lariat'),
                   ((625, 616), (807, 951), 'Lariat', 'Gold Rush')],
    'backside': [((656, 398), (385, 725), 'Purkapiles Secret Trail', 'Whoopdedoo Haven'),
                 ((1189, 454), (1225, 733), 'Moon Shadow', 'Cowpokes Cruise')],
    'base-camp': [],
}
BY_NAME = {
    'front-side': {
        'Popo': ('black', [(446, 339), (449, 346), (450.5, 352), (451, 359), (449.5, 369)]),
        'Sluice Box Glades': ('black', [(550, 431), (544, 448), (538, 464), (531, 483)]),
        'Hollywood': ('orange', [(529, 616), (536, 632), (544, 652), (552, 672), (560, 693), (563.5, 706), (567, 719)]),
        "Pot O' Gold": ('orange', [(862, 934), (871, 942), (889, 956), (903, 966), (926, 983), (935, 990), (947, 1000)]),
    },
    'backside': {},
    'base-camp': {"Pot O' Gold": ('orange', [(1020, 54), (1036, 69), (1046, 76), (1060, 88), (1081, 105), (1094, 114), (1103, 123)])},
}
UNNAMED = {'front-side': [(620, 670)], 'backside': [], 'base-camp': []}
