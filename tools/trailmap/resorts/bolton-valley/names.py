"""Bolton Valley's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per part of the mountain, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a
diamond, expert two diamonds, and the same in the glades' round signs (blue, black, black in a ring of dots); a park has an orange pill. A
line's part (x, y) is the drawn stroke at that point; S(step, ...) is the middle of the run's own painted slope between the points, where the
map draws no stroke: all the black runs, and the ends of others; [(x, y), ...] is a line of points, or with one point a marker.

Settled on the tiles, by the resort's interactive map (interactive_map.py) and by OpenStreetMap (osm_check.py topo):
- Peggy Dow's runs on along its link to the lift's midstation: one stroke, and so in both. Old Turnpike begins there and becomes Lower Turnpike
  where the link from Lower Wilderness joins.
- Sprig o' Pine passes above Bear Run, on the strokes from Snowflake's top to the foot of Mid Mountain; Primer Loop begins as the loop beside
  Bear Run.
- One stroke is Upper and Lower Villager's: cut where Timberline Lane and Five Corners come in.
- Upper Crossover begins at Wilderness Lift's top; Bolton Outlaw leaves it.
- Timberline Run forks at its foot, and its stroke goes round the lift's bottom station.
- Wilderness Woods is printed twice, a black glade and a blue one below it: two trails, as in OpenStreetMap.
- Of the glades, Glades and Deer Path are slopes like the runs. Four others are in the interactive map's list, with a line down each, taken
  from it and carried on to the ends of the painted patch (Vista Glades, TNT, Lost Boyz, Adam's Solitude). The other nine are patches with a
  name and a sign, and not in its list: markers at their signs.
- Not named by the map: the links between Lower Showoff and its neighbours, between Lower Wilderness and the Turnpikes and between
  Spellbinder and Showtime.
"""


def S(step, *points):
    """The middle of a painted slope, the PDF's drawing step (or steps), between these points."""
    return ('slope', step, points)


READING = {
    'mid-mountain': {
        'Mighty Mite': ('green', [[S(73, (330, 386), (323, 406), (311, 431))]]),
        'Beech Seal': ('blue', [[(425.5, 290.4), (397.5, 341.7), (381.4, 368.6), S(67, (369.9, 387.3), (356, 407), (341, 431))]]),
        'Glades': ('blue', [[S(28, (420, 282), (403, 289), (386, 313), (366, 338))]]),
        'Primer Loop': ('green', [[(499.6, 326.1), (463.8, 339.9), (418.8, 341.6), (380.6, 348.1), S(19, (375.4, 348.3), (356, 358), (355, 388))]]),
        'Bear Run': ('green', [[(452.4, 290.9), (478.9, 339.4), (414.6, 396.4), (378.3, 408.1)]]),
        'Hide Away': ('park', [[S(70, (444, 347), (418, 360), (390, 380))]]),
        'Enchanted Forest': ('blue', [[S((1, 21), (437, 289), (437, 303), (452, 321), (456, 330))]]),
        'TFR': ('blue', [[S(17, (469, 306), (463, 325), (457, 337))]]),
    },
    'snowflake': {
        "Sprig o' Pine": ('green', [[S(69, (541, 345), (516, 345), (491.4, 349.4)), (483.5, 351.0), (445.3, 368.1), (380.5, 390.9)]]),
        'Valley Road': ('park', [[(499.7, 363.7), (412.9, 416.4)]]),
        'Moonlight Park': ('park', [[S(23, (557, 355), (537, 361), (519.6, 366.8)), (508.4, 375.2), (442.6, 411.5)]]),
        'Foxy': ('blue', [[S(26, (564, 352), (530, 382), (480, 417))]]),
        'Snowflake Bentley': ('green', [[S(25, (566, 353), (572, 370), (540, 397), (522, 409))]]),
        'Timberline Lane': ('green', [[S(44, (562, 346), (620, 357), (688, 369))]]),
        'Lower Villager': ('green', [[((641, 376.4), (654, 374.4)), (517.7, 414.1), (418.0, 428.5)]]),
        'Lower Foxy': ('green', [[S(26, (474, 420), (449, 432), (409, 466))]]),
        'Lower Bentley': ('green', [[S(25, (505, 421), (470, 443), (424, 467), (402, 471))]]),
    },
    'timberline': {
        'Upper Villager': ('green', [[(855.2, 346.1), ((700, 366.8), (654, 374.4))]]),
        'Sure Shot': ('blue', [[S(49, (845, 352), (800, 379), (739, 417))]]),
        'Timberline Run': ('green', [[S(48, (697, 370), (712, 380), (727.1, 391.2)), (697.2, 453.4), (896.3, 609.7)], [(1022.5, 695.4), (1060.6, 709.7)]]),
        'Spur': ('green', [[(715.5, 533.6), (862.2, 570.2)]]),
        'Upper Tattle Tale': ('black', [[S(50, (898, 338), (850, 384), (789, 448))]]),
        'Lower Tattle Tale': ('blue', [[S(50, (788.5, 448.5), (750, 488), (697, 546))]]),
        'Lost Boyz': ('expert', [[[(920, 351), (907, 361), (892.0, 379.6), (882.3, 389.7), (872.2, 399.3), (861.8, 408.7), (851.4, 418.0), (841.0, 427.3), (830.7, 436.7), (820.6, 446.3), (810.6, 456.1), (800.9, 466.1), (791.7, 476.6), (783.0, 487.5), (775.1, 499.0), (768.2, 511.1), (762.8, 524.0), (760, 534)]]]),
        'Brandywine': ('black', [[S(51, (927, 344), (915, 382), (884, 414), (852, 441))]]),
        'Lower Brandywine': ('blue', [[S(51, (851, 442), (825, 470), (828, 510), (850, 578))]]),
        'Intro': ('black', [[S(53, (931, 358), (944, 390), (959, 420))]]),
        "Wood's Hole": ('blue', [[(939.9, 424.9), (858.5, 447.8)]]),
        'Spellbinder': ('black', [[S(56, (953, 430), (946, 460), (952, 487), (936, 545), (953, 600), (973, 652))]]),
        'Showtime': ('blue', [[S(55, (962, 431), (985, 512), (1008, 590), (1034, 660), (1043, 701))]]),
        'Twice as Nice': ('blue', [[S(54, (962, 423), (984, 432), (1007, 480), (1026, 520), (1035, 570), (1053, 632), (1062, 702))]]),
        'Twice as Nice Woods': ('black', [[[(1004.5, 516)]]]),
        "Doug's Woods": ('black', [[[(1032, 482.2)]]]),
        "Adam's Solitude": ('expert', [[[(933, 342), (947, 348), (960, 358), (975.6, 375.7), (984.9, 386.1), (994.4, 396.3), (1004.1, 406.3), (1013.8, 416.3), (1023.4, 426.4), (1032.9, 436.6), (1042.1, 447.0), (1051.0, 457.8), (1059.5, 468.9), (1067.2, 480.4), (1074.0, 492.6), (1079.8, 505.3), (1084.9, 518.2), (1089.4, 531.4), (1093.2, 544.8), (1096.6, 558.3), (1099.8, 571.9), (1103.6, 585.3), (1111, 620), (1111, 642), (1104, 662), (1090, 680), (1078, 697)]]]),
    },
    'wilderness': {
        "Peggy Dow's": ('blue', [[(118.4, 77.8), S(77, (110, 83.5), (80, 91), (56, 96), (50.5, 99)), (84.1, 123.8)]]),
        'Old Turnpike': ('blue', [[(50.9, 149.0), (106.6, 233.0), S(77, (119.7, 254.7), (128, 267))]]),
        'Lower Turnpike': ('green', [[S(77, (128.5, 268), (149, 307), (156, 350), (166, 376), (198, 394), (222, 415), (245, 441), (264, 454))]]),
        'Bolton Outlaw': ('black', [[S(4, (157, 84), (154, 104), (143, 119), (141, 133))]]),
        'Outlaw Woods': ('expert', [[[(180.5, 108)]]]),
        'Cougar': ('black', [[S(5, (134, 146), (115, 164), (102, 194))]]),
        'Wilderness Woods': ('black', [[[(129.3, 179.5)]]]),
        'Wilderness Liftline': ('blue', [[S(78, (146, 151), (156, 185), (173, 240))]]),
        'Upper Crossover': ('black', [[S(3, (141, 70), (152, 73), (162, 88), (200, 97), (262, 111), (310, 121), (355, 137), (388, 156))]]),
        'Upper Fanny Hill': ('black', [[S(6, (261, 112), (265, 128), (282, 146), (291, 157))]]),
        'Lower Crossover': ('green', [[(168.1, 147.2), (268.7, 162.7)]]),
        'Coyote': ('blue', [[(215.7, 165.2), (263.6, 219.6), S(7, (276.5, 235.2), (287, 251), (284, 266))]]),
        'Work Road': ('green', [[(276.4, 178.1), (185.5, 231.5)]]),
        'Fanny Hill': ('blue', [[(304.9, 204.7), (275.8, 287.7), S(9, (272.7, 302), (271, 318), (272, 334))]]),
        'Lower Wilderness': ('green', [[S(78, (175, 245), (190, 285), (213, 335), (229, 365), (229, 395), (243, 428), (262, 447))]]),
        'Wilderness Woods (lower)': ('blue', [[[(179.1, 324.5)]]]),
        'Abenaki Trail': ('green', [[S(13, (214, 317), (250, 331), (290, 349), (330, 362), (352, 370))]]),
        'Lower Fanny Hill': ('green', [[S(45, (296, 356), (303, 385), (294, 408), (268, 424), (257, 444))]]),
        'Sleepy Hollow': ('black', [[[(327.9, 258)]]]),
        'Moose Woods': ('blue', [[[(314.6, 303.5)]]]),
    },
    'vista': {
        'Cobrass': ('blue', [[S(34, (634, 82), (655, 94), (672, 117), (712, 140), (717, 165), (706, 200), (697, 230), (661, 257))]]),
        'Preacher': ('expert', [[S(35, (651, 97), (650, 118), (666, 145), (661, 185), (625, 228), (595, 246), (575, 261))]]),
        'Devils Playground': ('expert', [[[(629.6, 164.5)]]]),
        'Cobrass Woods': ('black', [[[(687.8, 170.5)]]]),
        'Alta Vista': ('blue', [[S(36, (600, 67), (592.4, 70.5)), (581.6, 77.2), (493.5, 129.0), S(36, (457.7, 143.2), (440, 151))]]),
        'Vista Glades': ('black', [[[(580, 69), (559.0, 74.8), (546.7, 79.9), (534.7, 85.8), (522.9, 92.0), (511.3, 98.6), (499.7, 105.3), (488.3, 112.2), (476.8, 119.0), (465.4, 126.0), (453.9, 132.8), (442.4, 139.4), (436, 145)]]]),
        'Hard Luck Lane': ('blue', [[S(38, (611, 78), (595, 98), (571, 118))]]),
        'Spillway Lane': ('blue', [[S(65, (621, 80), (620, 95), (612, 117))]]),
        "Sherman's Pass": ('green', [[(631.3, 112.6), (561.3, 120.5), (394.2, 159.0), (461.5, 247.4)]]),
        'Hard Luck': ('black', [[S(40, (567, 124), (545, 147), (505, 180), (470, 213), (455, 229))]]),
        'Vermont 200': ('black', [[S(39, (543, 128), (524, 144), (490, 170), (450, 190), (432, 199))]]),
        'Upper Showoff': ('black', [[S(41, (577, 122), (565, 143), (550.5, 164.5))]]),
        'Lower Showoff': ('black', [[S(41, (550, 165), (516, 196), (485, 228), (465, 248))]]),
        'Spillway': ('black', [[S(65, (609, 121), (585, 151), (545, 187), (510, 235), (465, 261))]]),
        'TNT': ('expert', [[[(500, 146), (491.8, 153.0), (479.5, 161.1), (465.7, 166.7), (451.9, 172.0), (439.0, 179.2), (429.9, 190.6), (422, 194)]]]),
        'Schuss': ('black', [[S(58, (390, 160), (397, 180), (407, 198))]]),
        'Swing': ('green', [[(343.4, 156.3), S(11, (340, 156), (324, 155.7), (305.6, 156)), (316.3, 175.1)]]),
        'Mouse Hole': ('blue', [[S(12, (368, 204), (345, 214), (317, 229))]]),
        'Bull Run': ('green', [[(376.4, 207.2), (416.6, 261.1)]]),
        'Moose Run': ('blue', [[(431.9, 246.6), (371.9, 310.1), S(29, (369.6, 319.5), (362, 340), (352, 362))]]),
        'Spillway Exit': ('green', [[S(20, (488, 256), (479, 285), (472, 299))]]),
        'Cobrass Lane': ('green', [[S(33, (655, 259), (620, 265), (540, 269), (490, 278))]]),
        'Deer Path': ('blue', [[S(27, (538, 273), (515, 285), (489, 303))]]),
        'Deer Run': ('green', [[S(24, (474, 296), (491, 303), (512, 315), (528, 341))]]),
        'Cobrass Run': ('blue', [[S(32, (660, 265), (655, 280), (630, 300), (580, 311), (530, 322), (491, 344))]]),
        'Five Corners': ('blue', [[S(43, (659, 284), (665, 316), (684, 350), (691, 364))]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
