"""Ski Santa Fe's runs as its map prints them, read on zoomed tiles of this season's image with the 2019-20 PDF's lines
numbered over it (tools/trailmap/line_tiles.py), in points of that PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per area of the trail report, NAME (as the report spells it): (rating, [line, ...]). A rating is the printed
symbol's: green a circle, blue a square, black a diamond, expert two diamonds.
UNNAMED: the drawn lines with no name on the map.

Settled on the tiles and by which runs meet where in OpenStreetMap (osm_check.py topo):
- One line under two names is cut where they meet: Sunset Trail and Sunset at Sunrise's foot, Molly Hogan and Burro Alley where
  Pipeline comes in, Wizard and Lower Wizard where the line to Pope Snows leaves, Fall Line and Lower Fall Line at Santa Fe
  Trail (where Road Runner and Parachute change names too), Midland and Thruway where Lower Midland leaves.
- Sunset and Alpine: OpenStreetMap has the change at Pope Snows' foot, but Alpine is printed above that; cut where Lobo and
  Camp Robber leave, just above its square.
- Pope Snows has its name between a black part, with a diamond, and a blue one, with a square (OpenStreetMap: Snows, and Pope).
  The trail report has one black trail, and so has this list.
- Little Alpine and Lower Burro share a line below Pope Snows: Little Alpine's down to where its own leaves it, the rest and the
  link from Pope Snows' blue part Lower Burro's.
- Midland starts where Crossover and Upper Midland end; Davey Lane comes in below that.
- Lower Sunnyside: the 2019 line, then without a name, goes on under the name printed on it since 2023.
- Easy Street has a second line that leaves it at the top and comes back; Adventure Land two ways down from its name.
- Terrain parks are orange bars. The 2025 sign (skimap.org 38250) has a size in each, M, XS and S, and the resort's
  terrain park page says which park is where: the advanced one on Cornice, the beginners' on Broadway, the progression one
  lower down.
- Chipmunk Corner is the children's area at Lift 5, a green trail in the report.
"""

READING = {
    'upper': {
        'Highline': ('blue', [[(532, 50.6), (606.5, 82.5)]]),
        'Sunrise': ('blue', [[(498.4, 61.3), (437.1, 133)]]),
        'Sunset Trail': ('blue', [[(790, 60.8), ((599.6, 100), (426.4, 147.4))]]),
        'Sunset': ('blue', [[((387.7, 182.5), (426.4, 147.4)), ((535.1, 229.6), (552.5, 299))]]),
        'Alpine': ('blue', [[((570.3, 313.6), (552.5, 299)), (659.8, 385.9)]]),
        'Camp Robber': ('blue', [[(531, 341), (728.1, 482.6)]]),
        'Lobo': ('blue', [[(575.2, 355.1), (741.9, 471.9)]]),
        'Little Alpine': ('blue', [[((632.3, 327.7), (644, 335.5)), (655.4, 342.1), (689.2, 401.9)]]),
        'Lower Burro': ('blue', [[((700, 342.3), (644, 335.5)), (759, 407.5)], [(634, 338.9)]]),
        'Gayway': ('blue', [[(953.5, 98.8), (1060.6, 280.3)]]),
        'Saddle': ('blue', [[(1080, 259), (1170.2, 310.8)]]),
        'Central Park': ('blue', [[[(590.4, 405.8)]]]),
        'Coyote': ('black', [[(521, 57.7), (548.2, 104.2)]]),
        'Columbine': ('black', [[(555, 126), (539.9, 208.6)]]),
        "Richard's Run": ('black', [[(596.9, 128.3), (592.7, 268.1)]]),
        'Raven': ('black', [[(452, 235), (514, 271.5)]]),
        'Wizard': ('black', [[(664.9, 110), ((669.7, 180.7), (675.6, 191.8))]]),
        'Lower Wizard': ('black', [[((695, 210.7), (675.6, 191.8)), (660, 306)]]),
        'Pope Snows': ('black', [[(682.6, 225), ((614.8, 338.4), 'blue')]]),
        'Ristra': ('black', [[(690, 334.3), (741.6, 400.7)]]),
        'Molly Hogan': ('black', [[(803.6, 72), ((753, 185), (751.7, 209.4))]]),
        'Burro Alley': ('black', [[((751.6, 220), (751.7, 209.4)), [(750.5, 231.9), (749.8, 250.2), (749.1, 268.8)],
                                   (749, 310)]]),
        'Pipeline': ('black', [[(795.1, 115), (767.6, 192.5)]]),
        'Luge': ('black', [[(770.8, 217.2), (824.5, 261.4)]]),
        'Roadrunner': ('black', [[(825, 74), (852.7, 280.1)]]),
        'Fall Line': ('black', [[(846.1, 109.7), ((890, 312), (908.8, 397.5))]]),
        'Avalanche Bowl': ('black', [[(848.6, 282.8), (776.2, 348.5)]]),
        'Desperado': ('black', [[(852, 323), (792.8, 370)]]),
        'Double Eagle V': ('black', [[(863.1, 335.9), (795.2, 390.5)]]),
        "Cody's Glade": ('black', [[[(842.9, 310.9), (833.9, 320.5), (823.6, 326.9), (812.1, 333.5), (805.5, 343.1),
                                     (794.5, 351.3), (784.7, 358.8)]]]),
        'Upper Parachute': ('black', [[(906.7, 103.8), (940, 260)]]),
        'Parachute': ('black', [[[(939.8, 333), (939.8, 344.1), (939.7, 360.1), (939.6, 381.5)], (939.9, 388)]]),
        'Ripcord': ('black', [[(1043.7, 270.3), (956.4, 310.4)]]),
        'Cornice': ('black', [[[(1035.5, 162.4), (1045.4, 174), (1054.3, 184.4), (1064.9, 196.9)]]]),
        'Sunrise Glade': ('black', [[[(510, 106.5)]]]),
        'Highline Glade': ('black', [[[(569.5, 101.7)]]]),
        'Sunset Glade': ('black', [[[(420.7, 186.3)]]]),
        'Tequila Sunrise Glade': ('black', [[[(732.2, 138.2)]]]),
        'North Burn': ('black', [[[(886.2, 151)]]]),
        'South Burn': ('black', [[[(993.8, 232)]]]),
        'Sunset Bowl': ('expert', [[[(502.4, 182.6)]]]),
        'Big Rocks Glade': ('expert', [[[(630, 166)]]]),
        'Easter Bowl': ('expert', [[[(813.2, 214.3)]]]),
        'First Tracks Glade': ('expert', [[[(791, 293.2)]]]),
        'Chiles Glade': ('expert', [[[(713.2, 304.5)]]]),
        'Buena Vista Terrain Park': ('blue', [[[(1118.3, 261.3)]]]),
    },
    'lower': {
        'Santa Fe Trail': ('green', [[(1119.9, 340.7), (899.9, 398.1), (920.4, 537.5)]]),
        'Riblet Road': ('green', [[(1075, 309.6), (1163, 332.2)]]),
        'Davey Lane': ('green', [[(1052, 365.5), ((1107.1, 410), (1106.8, 415))]]),
        'Crossover': ('green', [[(1273.3, 350.4), (1200, 404)]]),
        'Midland': ('green', [[(1116, 406), ((1101, 423), (1106.8, 415)), ((1064, 466), (1059, 474.5))]]),
        'Thruway': ('green', [[((1057, 490), (1059, 474.5)), (1099.4, 552)]]),
        'Lower Broadway': ('green', [[(1077.4, 619.2), (966, 822)]]),
        'Adventure Land': ('green', [[(1099.6, 600), (1046, 698.6)], [(1059.3, 714.7)]]),
        'Spruce Catwalk': ('green', [[(1122.6, 718.2), (1009.9, 795.7)]]),
        'Sierra Cat': ('green', [[(1019.5, 631), (1028.3, 700)]]),
        'Easy Street': ('green', [[(975, 696), (928.5, 817.2)], [(954.5, 670)]]),
        'Pine Flats': ('green', [[(926, 743), (900, 814)]]),
        'Sunnyside': ('green', [[(903.1, 667.7), (843.7, 765.3)]]),
        'Lower Sunnyside': ('green', [[(889.4, 712)]]),
        'Chipmunk Corner': ('green', [[[(860.5, 915)]]]),
        'Open Slope': ('blue', [[(1015.7, 380.6), (978.7, 495.7)]]),
        'Lower Gayway': ('blue', [[[(1040.8, 363.5), (1035.2, 384.3), (1029.8, 407.2), (1025.2, 425.8)], (1036.7, 471.2)]]),
        'Lower Parachute': ('blue', [[(941, 402.5), (980.9, 467.9)]]),
        'Old Burro Runout': ('blue', [[(802, 419), (865.8, 493)]]),
        'Marmot': ('blue', [[(776, 443.6), (850, 534.6)]]),
        'JC': ('blue', [[(1118.6, 349), (1105.8, 382)]]),
        'Upper Midland': ('blue', [[(1201.5, 331), (1132, 390)]]),
        'Lower Midland': ('blue', [[(1052, 484), (1000.4, 559.2)]]),
        'Thunderbird': ('blue', [[(1173.5, 412), (1110.6, 489.1)]]),
        'Lower Thunderbird': ('blue', [[[(1077.5, 519.6), (1063.9, 530.6), (1050.6, 540), (1036.8, 550), (1022.5, 560.6),
                                         (1014.1, 569.6)], (1006, 575)]]),
        'Broadway': ('blue', [[(1215.5, 414), (1161, 503)]]),
        'Azmataz': ('blue', [[(1142.3, 555), (1156, 652)]]),
        'Spruce Bowl': ('blue', [[(1177.4, 494.9), (1174.6, 639.8)]]),
        'Adventure Land Glade': ('blue', [[[(1065.4, 758.3)]]]),
        'Upper Thunderbird': ('black', [[[(1239.4, 329.2), (1228.8, 343.4), (1214.2, 359.7), (1200.4, 378.1),
                                          (1190.7, 389.4)], (1184.5, 397.5)]]),
        'Upper Broadway': ('black', [[[(1258, 330.5), (1250.3, 347.9), (1240, 367.5), (1232, 381.8), (1227.1, 390.1)],
                                      (1223.5, 400)]]),
        'Muerte': ('black', [[(1283, 412), (1206.7, 530.1)]]),
        'Desafio': ('black', [[(1291.2, 369.4), (1236, 596)]]),
        'Slalom Slope': ('black', [[[(1087.4, 565.7), (1072.7, 570.5), (1055, 575.7), (1036.7, 581.3)], (1020.5, 588)]]),
        'Bozo': ('black', [[(883, 431), (897.5, 521)]]),
        'Lower Fall Line': ('black', [[((916, 424), (908.8, 397.5)), (946, 531)]]),
        'Free Fall': ('black', [[(955.1, 451.4), (967, 513)]]),
        'Pinball Alley': ('black', [[(1019, 454), (985.2, 532.4)]]),
        "Bozo's Glade": ('black', [[[(850.5, 440.5)]]]),
        'Dr. Rich': ('black', [[[(903.8, 447.7)]]]),
        'T Bird Glade': ('black', [[[(1122, 444.8)]]]),
        'Shred or Green Terrain Park': ('blue', [[[(1118.8, 599.3)]]]),
        "Harper's Hideout Terrain Park": ('blue', [[[(1082.3, 659.8)]]]),
    },
}

UNNAMED = [
    ((476, 110), 'a link from Sunrise to Sunset Trail'),
    ((890, 373), 'a link from Road Runner to Fall Line above Santa Fe Trail'),
    ((830, 490), 'a link from Santa Fe Trail to Marmot'),
]


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
