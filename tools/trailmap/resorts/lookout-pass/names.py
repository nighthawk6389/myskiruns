"""Lookout Pass's runs as its map prints them, read on zoomed tiles of its two paintings with the PDF's lines numbered over them
(tools/trailmap/line_tiles.py), in points of the brochure's second page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per painting, (NAME, rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a diamond, expert
two diamonds. Ten runs are on both paintings.

Settled on the tiles, by the resort's snow report (report.json), which lists every run with its ratings:
- Five runs are rated green and blue there, Bigfoot Skiway, Desperado, Eagle's Flight, Olympia and Rainbow Ridge, and the map has five blue
  lines going on in green below: each green foot is the run's above it, one run with its upper symbol's rating. Coyote is black above the
  Bigfoot Skiway and blue below it, one run (black and blue in the report): black here.
- Huckleberry Ridge ends two ways round an island of trees; Dilly Dally Alley forks above Rainbow Ridge.
- That Way is a green circle and a name on a short cut with no line: points along it.
- Big Dipper and Purgatory have their lines on the Northstar painting only; the front one has a symbol and a name on a strip of snow: the
  stretch from the one along the other.
- The three terrain parks are orange bands with an orange pill: points down their middle. The eight glades are a name and a symbol: markers.
- Left out: the Nor Pac Trail, a road through the valley, and Race Finish, a place.
"""

READING = {
    'front': [
        ('Bigfoot Skiway', 'blue', [[(188.9, 169.6), (233.8, 241.7), (464.4, 275.9), ((463.1, 355.9), 'green'), ((394.7, 435.9), 'green')]]),
        ('Thunderbird', 'black', [[(231.2, 225.1), (349.1, 362.8)]]),
        ("Eagle's Flight", 'blue', [[(212.3, 177.8), (310.9, 262.5), (402.0, 328.5), (437.7, 380.4), [(442.7, 388.3)], ((454.2, 404.4), 'green')]]),
        ('Eldorado', 'blue', [[(229.9, 169.4), (302.4, 240.2), (417.1, 278.5)]]),
        ('Parachute', 'black', [[(279.5, 242.4), (305.4, 248.7)]]),
        ('Rubicon', 'black', [[(262.5, 166.2), (379.8, 215.1), (454.6, 252.4), (457.5, 276.6)]]),
        ('Coyote', 'black', [[(390.2, 223.6), (414.3, 244.7), ((429.3, 252.6), 'blue'), ((442.5, 274.5), 'blue')]]),
        ('Badger', 'black', [[(373.2, 262.4), (402.9, 287.8)]]),
        ('Ironheart', 'black', [[(350.4, 277.5), (397.2, 299.9)]]),
        ('Elkhorn', 'black', [[(342.6, 306.6), (372.7, 380.1)]]),
        ('Skadi', 'blue', [[(400.3, 311.5), (427.9, 317.4)]]),
        ('Desperado', 'blue', [[(421.9, 329.4), (456.7, 351.8), ((470.1, 411.5), 'green')]]),
        ('Olympia', 'blue', [[(395.7, 337.5), (406.1, 390.5), ((439.1, 436.9), 'green')]]),
        ('Bigfoot Glades', 'black', [[[(184.7, 215.1)]]]),
        ('Paradise Glades', 'black', [[[(311, 210.7)]]]),
        ('Thunder Glades', 'black', [[[(318.1, 300.2)]]]),
        ('Rainbow Ridge', 'blue', [[(728.0, 401.3), (556.2, 434.3), ((519.2, 586.4), 'green')]]),
        ('Tamarack', 'green', [[(589.7, 409.5), (502.5, 436.4)]]),
        ('Get Back', 'green', [[(507.4, 439.2), (496.1, 467.5)]]),
        ('R2C2', 'green', [[(464.8, 469.3), (507.1, 496.8)]]),
        ('That Way', 'green', [[[(533.5, 482.5), (529.3, 485.3), (524, 488.5), (517, 492.7), (511.5, 496), (508.5, 497.8)]]]),
        ('This Way', 'green', [[(527.4, 496.2), (514.6, 520.0)]]),
        ('Dilly Dally Alley', 'blue', [[(725.0, 410.8), (648.4, 413.8)], [(615.9, 419.3)]]),
        ('Cloud 9', 'blue', [[(699.2, 419.2), (572.7, 482.7)]]),
        ('Keystone', 'blue', [[(696.7, 432.8), (604.2, 486.1)]]),
        ('Whitetail', 'black', [[(690.4, 453.2), (583.8, 520.2)]]),
        ('Sundance', 'black', [[(725.5, 440.9), (607.8, 547.4)]]),
        ('Meadows Glades', 'black', [[[(595.9, 448.1)]]]),
        ('Buffalo Gulch Glades', 'expert', [[[(572.8, 554.7)]]]),
        ('Quicksilver', 'blue', [[(590.9, 489.1), (648.7, 514.4), (703.0, 615.9), (865.0, 666.2)]]),
        ('Golden Eagle', 'blue', [[(752.6, 436.9), (762.7, 520.4), (880.5, 631.2)]]),
        ('Bonanza', 'blue', [[(756.9, 440.1), (808.8, 526.6), (933.8, 622.7)]]),
        ('Interstate', 'blue', [[(775.4, 451.3), (760.3, 484.8)]]),
        ('Exit 0', 'blue', [[(803.5, 551.5), (876.2, 606.0)]]),
        ('Hoot Owl', 'blue', [[(725.7, 524.3), (697.2, 580.1)]]),
        ('Montana Face', 'black', [[(777.5, 444.6), (829.6, 512.2)]]),
        ('Idaho Face', 'black', [[(789.8, 441.5), (848.4, 502.7)]]),
        ('Niagara', 'black', [[(821.6, 442.8), (861.9, 480.7)]]),
        ('Black Bear', 'blue', [[(807.6, 432.6), (874.0, 458.2)]]),
        ('Moose Lips', 'blue', [[(880.8, 493.8)]]),
        ('Gold', 'blue', [[(897.6, 493.1), (936.5, 589.1)]]),
        ('Silver', 'blue', [[(959.9, 530.1), (967.6, 586.1)]]),
        ('Silver Spur', 'blue', [[(949.8, 567.9)]]),
        ('Copper', 'black', [[(984.0, 541.7), (996.8, 604.9)]]),
        ('Copper Spur', 'blue', [[(981.4, 588.5)]]),
        ('Huckleberry Ridge', 'green', [[(789.6, 419.3), (889.6, 464.2), (1048.8, 566.4)], [(1075.8, 592.9)]]),
        ('Grub Stake', 'green', [[(1074.0, 610.3), (1017.1, 646.5)]]),
        ('Rolling Thunder', 'blue', [[[(716, 477.5), (712, 482), (708.3, 486.4), (702, 492.5), (696, 498.5), (690, 505), (683, 512.5), (676, 520), (671.5, 526), (670.5, 532), (672.5, 538), (676, 544)]]]),
        ('Huckleberry Jam Terrain Park', 'blue', [[[(1001.5, 541.5), (1005, 545.2), (1010, 550), (1023, 561.5), (1036.9, 573.1), (1051, 586), (1064, 597.5), (1069, 603)]]]),
        ('Progression Park', 'blue', [[[(897.5, 472.5), (900.2, 474.8), (905, 479), (914, 485), (923, 490.5), (932.5, 496.2), (942, 501.5), (945, 503.5)]]]),
        ('Lucky Friday Glades', 'black', [[[(737.5, 583.1)]]]),
        ('Last Chance Glades', 'black', [[[(795.5, 614.6)]]]),
        ('Silver & Gold Glades', 'black', [[[(920.8, 536.2)]]]),
        ('Red Dog', 'blue', [[(909.8, 463.2), (966.9, 479.3)]]),
        ('Marmot', 'blue', [[(926.6, 476.9), (983.3, 491.3)]]),
        ('Big Dipper', 'black', [[[(898, 428.3), (903.5, 431), (914.4, 435.7), (926.5, 441)]]]),
        ('Purgatory', 'black', [[[(891.7, 445.3), (897, 448.2), (908, 452.3), (920.5, 457.2)]]]),
        ('Success', 'green', [[(882.7, 685.8), (929.4, 685.7)]]),
    ],
    'north': [
        ('Purgatory', 'black', [[(1073.2, 78.6), (1105.4, 178.1)]]),
        ('Hercules', 'black', [[(1131.0, 88.4), (1125.5, 170.8)]]),
        ('Big Dipper', 'black', [[(1140.5, 84.4), (1187.6, 184.8)]]),
        ('Red Dog', 'blue', [[(1024.5, 110.8), (1078.5, 181.6)]]),
        ('Marmot', 'blue', [[(995.0, 117.0), (1060.5, 192.4)]]),
        ('Black Bear', 'blue', [[(1045.6, 56.5), (1015.5, 88.9)]]),
        ('Rainbow Ridge', 'blue', [[(1075.8, 43.2), (1191.5, 64.8)]]),
        ('Huckleberry Ridge', 'green', [[(1093.6, 53.5), [(1111.6, 71), (1105, 73.1), (1098.4, 75.1), (1091.7, 77.1), (1084.3, 79.2)], (982.7, 105.6), (811.0, 166.8)], [(795.0, 169.8)]]),
        ('Grub Stake', 'green', [[(797.9, 156.9)]]),
        ('Huckleberry Jam Terrain Park', 'blue', [[[(836.5, 150.6), (831.3, 151.8), (825, 154.5), (818, 159.5), (811.5, 163.5), (806.8, 166)]]]),
        ('Progression Park', 'blue', [[[(971.5, 110), (968.3, 111), (961.7, 114), (949.6, 116.8), (938, 119.2), (930, 120)]]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
