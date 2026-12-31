"""Powderhorn's runs as its 2022-23 map prints them, read on numbered tiles (tools/trailmap/line_tiles.py), in points of the
PDF's page. prepare.py makes each run's lines from them (tools/trailmap/join_names.py has a line's parts).

READING: per area (resort.AREAS: the chair whose top the run comes down from), NAME: (rating, [line, ...]). A rating is the
line's colour, green, blue or black; "expert" the two diamonds printed before Cannonball and Mudslide.

Every run is two strokes, above its printed name and below it, but Red Eye: that one splits twice around a stand of trees, and
the ways round, drawn without a name of their own, are its too. All 108 strokes are named.
"""

READING = {
    'flat-top': {
        'Stagecoach': ('green', [[(141.8, 417.4), (239.3, 495.2)]]),
        'Upper Peacemaker': ('green', [[(274.5, 597.3), (335.8, 679.9)]]),
        'Lower Peacemaker': ('green', [[(356.8, 747.4), (413.9, 836.9)]]),
        'Greenhorn': ('green', [[(290.7, 677.1), (303.2, 819.4)]]),
        'Boardwalk': ('green', [[(565.7, 742.9), (751.5, 785.7)]]),
        "Bill's Run": ('blue', [[(271.5, 398.6), (404.8, 635.6)]]),
        'Upper Maverick': ('blue', [[(318.7, 409.1), (410.3, 472.6)]]),
        'Lower Maverick': ('blue', [[(419.4, 523.6), (427.3, 643.4)]]),
        'Looky Looky': ('blue', [[(404.9, 518.2), (366.4, 516.1)]]),
        'Upper Dude': ('blue', [[(447.6, 527.5), (561.9, 586.3)]]),
        'Middle Dude': ('blue', [[(612.8, 651.8), (545.3, 696.1)]]),
        'Whistle Pig': ('blue', [[(518.7, 583.2), (522.5, 684.6)]]),
        'Midway Traverse': ('blue', [[(277.4, 519.2), (236.4, 540.7)]]),
        'Lower Equalizer': ('blue', [[(311.9, 548.1), (376, 668.1)]]),
        'Kiddie Keg': ('blue', [[(254.7, 617.9), (287.2, 667.8)]]),
        'Upper Wonderbump': ('black', [[(38.3, 414.6), (59.1, 534.2)]]),
        'Lower Wonderbump': ('black', [[(93.7, 566.3), (236.9, 685.8)]]),
        'Cannonball': ('expert', [[(95, 619.1), (246.9, 762.5)]]),
        "Racer's Edge": ('black', [[(52.4, 447.6), (134.2, 540.1)]]),
        "Racer's Glade": ('black', [[(72, 439.6), (128.5, 500.9)]]),
        'Showdown': ('black', [[(113.6, 398.8), (162.4, 561.6)]]),
        'Powderkeg': ('black', [[(136.5, 411.2), (212.1, 529.8)]]),
        "Harold's Way": ('black', [[(141.4, 493.5), (203.1, 537.6)]]),
        'Quickdraw': ('black', [[(172.1, 535.5), (224.8, 578.8)]]),
        'Yoo Hoo': ('black', [[(200.9, 457.3), (240.1, 512.8)]]),
        'Upper Equalizer': ('black', [[(217.2, 406), (280.8, 498.5)]]),
        "Sven's Bend": ('black', [[(432.2, 437.1), (527.8, 466.4)]]),
    },
    'easy-rider': {
        'E-Z': ('green', [[(416.1, 709.3), (438.1, 800.2)]]),
        'Magic Forest': ('green', [[(423.4, 726.8), (455.1, 801)]]),
        "Bottom's Up": ('green', [[(443.2, 711.7), (462.7, 798.6)]]),
        'Whistle Pup': ('green', [[(465.1, 690.7), (507.3, 709.6)]]),
        'Lower Dude': ('green', [[(525.2, 710.8), (467.2, 801.9)]]),
    },
    'west-end': {
        'Tenderfoot': ('blue', [[(841.6, 364.8), (590.7, 427.9)]]),
        'Red Eye': ('blue', [[(917.1, 414.8), (794.7, 649.8)], [(955.4, 453.1)], [(794.1, 597.9)]]),
        'Middle Snowcloud': ('blue', [[(782.5, 522), (660.8, 601.4)]]),
        'Lower Snowcloud': ('blue', [[(675, 662.2), (771.8, 767.3)]]),
        'Bronco': ('blue', [[(662.5, 685.8), (679.9, 761.6)]]),
        'Upper Snowcloud': ('black', [[(823.8, 399.6), (807.4, 480.1)]]),
        'Cow Camp': ('black', [[(589.1, 456.6), (594.3, 577.7)]]),
        'Mudslide': ('expert', [[(643.6, 433.6), (625.9, 508)]]),
        'Thunder Mountain Glade': ('black', [[(699, 427.8), (645.1, 552)]]),
        'Mad Dog Glade': ('black', [[(786, 417.2), (747.5, 515.2)]]),
        'Upper Thunderbird Glade': ('black', [[(860.5, 368.7), (831.8, 475.2)]]),
        'Lower Thunderbird Glade': ('black', [[(803, 520.3), (767.1, 628.6)]]),
        'Diversion': ('black', [[(867.6, 470.5), (818.8, 493.5)]]),
        'Hooker': ('black', [[(817.9, 506.2), (812.2, 568.2)]]),
        'Upper Hooligan': ('black', [[(752.8, 561.4), (736.2, 620.2)]]),
        'Lower Hooligan': ('black', [[(749, 652.9), (772.6, 720.7)]]),
        'Way Out': ('black', [[(754.8, 631.6), (781.9, 642.7)]]),
        'Upper Sweet Misery': ('black', [[(894.2, 419.3), (869.5, 531.5)]]),
        'Lower Sweet Misery': ('black', [[(858, 624.6), (831.3, 798)]]),
        'Bear Claw': ('black', [[(971.2, 508.5), (906, 628.7)]]),
        'Second Thoughts': ('black', [[(861.1, 656.2), (814.2, 697.7)]]),
    },
}
