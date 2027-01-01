"""Belleayre's runs, read on zoomed tiles of its map with the found lines (lines.py) numbered over it (tools/trailmap/line_tiles.py), in units of
4 px of the picture. prepare.py makes each run's line from them (tools/trailmap/join_names.py has a line's parts).

READING: area -> {name: (rating, [line, ...])}, the areas being the lifts the runs are reached from: the map names none. 'expert' is two black
diamonds ("most difficult"), 'black' one ("expert").

Settled on the tiles, by OpenStreetMap's network (tools/trailmap/osm_check.py topo), which has every run, and by the map's own count: 62.
- Eleven names are printed twice, black above and blue below: two runs each. The map's progression chart calls the upper ones "Upper Seneca", "Upper
  Algonquin" and so on, and the resort's snow report has an Upper and a Lower of each: so they are named here. Deer Run and Dakota are
  printed twice too, in one colour: one run each.
- The two black diamonds over the ridge, with two arrows, are Upper Tongora's and Chippewa Glades'.
- Onondaga's line goes on as Howes Highway from Lower Winnisook's top; the ridge's as Roaring Brook from Onondaga's top (Ridge Trail before it).
- The blue line under the words "Skier Bridge" is a run of that name. The other under them, to Overlook Lodge, is the Expressway's end.
- The short black line from Upper Peekamoose's diamond to Pepacton's top is Upper Peekamoose's.
- Glades, and the upper runs whose names fill them, have no line: theirs runs along the name. Papoose Flats is a marker; Teepee Flats' line is its
  arrow.
"""

READING = {
    'gondola': {
        'Thunderhawk Learning Area': ('green', [[[(785, 37)], (803.8, 36.3)]]),
        'Route 9': ('blue', [[(691.9, 58.1), (782.8, 46.3)]]),
        'Upper Peekamoose': ('black', [[(785.0, 52.5), (767.4, 126.2)], [[(775.5, 116)], (785.1, 125.0)]]),
        'Lower Peekamoose': ('blue', [[(770.6, 147.1), (756.0, 239.4)]]),
        'Pepacton': ('blue', [[(794.1, 143.3), (786.3, 236.8)]]),
        'Upper Seneca': ('expert', [[[(817, 47.5), (818.6, 60), (818.8, 74), (820, 86), (823, 97), (826, 106), (829, 112)], (834.9, 120.8)]]),
        'Lower Seneca': ('blue', [[(843.0, 152.7), (837.8, 243.5), (811.9, 269.9)]]),
        'Lift Line Glades': ('expert', [[(833.8, 63.0), (843.4, 86.3), (882.0, 181.5)]]),
        'Tuscarora': ('black', [[(846.3, 245.0), (868.7, 308.8)]]),
        'Upper Dot Nebel': ('black', [[(843.3, 47.0), (892.9, 109.1)]]),
        'Lower Dot Nebel': ('blue', [[[(896.7, 137.5), (898, 146), (901, 157), (905, 170), (911, 182)], (942.9, 262.2)]]),
        'Deer Run': ('blue', [[(877.1, 42.8), (1171.8, 101.1), (973.1, 280.3)]]),
        'Dreamcatcher Glades': ('expert', [[[(990, 85), (1002, 97), (1013, 108.5), (1029, 128.5), (1040, 143), (1048, 156)]]]),
        'Cayuga': ('blue', [[(940.1, 144.5), (1043.4, 217.5)]]),
        'Expressway': ('blue', [[(907.3, 211.7), (857.2, 229.3), ((797.3, 244.7), (757, 252.6)), (734.8, 258.9), [(653, 279.3), (646.5, 280)],
            ((636.1, 283.3), (641, 281.4)), ((619.1, 289.9), (608, 294)), [(603, 299), (598, 303.5)], (591.6, 307.9)]]),
    },
    'overlook': {
        'Ridge Trail': ('blue', [[(636.6, 63.4), (552.7, 68.8), [(520, 71.3)], ((483.3, 74.7), (469, 76.5))]]),
        'Goat Path': ('blue', [[(682.1, 67.2), (665.9, 72.9), (673.1, 118.3)]]),
        'Upper Yahoo': ('expert', [[(641.5, 77.0), (629.0, 131.5)]]),
        'Lower Yahoo': ('blue', [[(622.9, 153.8), (614.3, 188.5), (586.8, 282.2)]]),
        'Upper Onteora': ('expert', [[(605.0, 81.3), (593.8, 153.0)]]),
        'Lower Onteora': ('blue', [[(593.3, 181.3), (584.1, 250.8)]]),
        'Utsayantha': ('blue', [[(629.2, 189.2), (611.5, 270.0)]]),
        'Upper Algonquin': ('black', [[(717.5, 75.2), (666.8, 136.1)]]),
        'Lower Algonquin': ('blue', [[[(660.5, 145), (657.5, 156), (653.5, 172), (649, 187), (645.5, 203)],
            (640.5, 218.2), ((619.7, 271.1), (608, 294))]]),
        'Esopus': ('blue', [[(698.3, 142.3), (665.1, 232.8), ((645.3, 277.8), (641, 281.4))]]),
        'Big T Glade': ('black', [[[(719.5, 153), (715, 172), (712, 190), (710.5, 203), (710, 214)]]]),
        'The Crossing': ('blue', [[(661.0, 212.4), ((744.3, 248.9), (757, 252.6)), (793.8, 272.9), (874.4, 317.2)]]),
    },
    'belleayre': {
        'Roaring Brook': ('blue', [[((405.1, 84.2), (469, 76.5)), (250.2, 136.5), (384.1, 211.8), (527.3, 293.6), (544.6, 309.6)]]),
        'Cathedral Brook': ('black', [[(216.0, 199.6), (370.1, 284.4)]]),
        'Onondaga': ('blue', [[[(465, 88.7), (457, 91), (437, 95.5), (416, 99.5), (408, 102.5), (406, 107)], ((448.7, 124.4), (484, 141))]]),
        'Howes Highway': ('blue', [[((507.7, 147.1), (484, 141)), (627.8, 174.7), [(640, 182.5), (642.5, 186.5)]]]),
        'Horseshoe Pass': ('blue', [[(453.7, 142.1), [(439.5, 149.5), (432.5, 154), (427, 160.5), (425.6, 168), (426.4, 176), (425.5, 184.5),
            (419.5, 189), (410, 191.8), (399, 195), (387, 198.8)], (381.4, 201.0)]]),
        'Upper Winnisook': ('black', [[[(472.5, 86), (475.5, 100), (479, 116), (482.5, 128), (485, 134)]]]),
        'Lower Winnisook': ('blue', [[(486.5, 150.5), (497.4, 222.7), (462.5, 278.0)]]),
        'Winnisook Glades': ('expert', [[[(491.5, 89), (495.5, 104), (499.5, 119), (503, 132)]]]),
        'Upper Tongora': ('expert', [[[(511.5, 77.5), (510, 85), (507.5, 97), (508, 108)], (512.2, 120.2)]]),
        'Lower Tongora': ('blue', [[(513.8, 174.1), (513.5, 318.2)]]),
        'Chippewa Glades': ('expert', [[[(516, 66), (517.5, 90), (519, 112), (520.5, 133)]]]),
        'Upper Belleayre Run': ('black', [[[(523, 65), (525, 93), (527, 120), (528, 130)]]]),
        'Lower Belleayre Run': ('blue', [[(529.3, 149.0), (528.0, 311.7)]]),
        'Belleayre Glades': ('black', [[[(547.5, 176), (548, 205), (548.7, 235), (549, 262)]]]),
        'Upper Wanatuska': ('black', [[[(550, 72), (552, 95), (553.5, 118), (553, 127)]]]),
        'Lower Wanatuska': ('blue', [[(557.3, 149.2), (566.4, 201.1), (557.0, 309.5), (526.4, 366.3)]]),
        'Upper Mohawk': ('black', [[[(565, 73.5), (567.5, 83), (571.5, 94), (574.5, 104), (576, 113), (576, 121)]]]),
        'Lower Mohawk': ('blue', [[[(577, 127), (577, 145), (576.7, 158), (579.3, 168)]]]),
        'Ashokan': ('blue', [[(443.4, 278.6), (429.3, 307.4), (513.5, 375.7)]]),
    },
    'lower': {
        'Skier Bridge': ('blue', [[[(588.5, 289.5), (596, 298)], (603.9, 309.0), (616.0, 330.4), (619.3, 362.7)]]),
        'Chinook': ('green', [[[(584, 352), (579, 358.5), (575.5, 366), (571, 378), (570.5, 390), (573, 400), (574, 405)]]]),
        'The Canyon': ('blue', [[[(576.5, 408.5), (579, 418), (579.3, 427), (577, 434), (573, 440.5), (568, 446), (561.5, 450), (555, 451)]]]),
        'Area 15': ('blue', [[[(602.4, 363), (602, 371), (602, 395), (602.3, 410), (602.7, 420), (603.3, 428)]]]),
        'Dakota': ('green', [[[(614, 371), (612.5, 385), (612.5, 400), (613, 416)], (626.9, 429.9), [(643, 441.5)],
            (650.7, 446.9), ((696.8, 474.3), (710, 476))]]),
        'Mohican': ('green', [[[(632, 365.5), (632, 372)], (636.2, 382.3), (681.4, 452.0), ((724.0, 482.8), (710, 476)),
            ((782.5, 512.3), (743.5, 494.5))]]),
        'Oneida': ('blue', [[[(645, 378), (652.5, 384), (661, 392), (669, 401)], (671.3, 417.1)]]),
        'Huron': ('green', [[[(665.7, 373.5), (673, 380), (684, 389)], (770.8, 457.2)]]),
        'Iroquois': ('green', [[(724.8, 388.0), (812.6, 470.2)]]),
        'Eagle Falls': ('blue', [[[(714.5, 408.5), (720.5, 418), (728, 424.5), (747, 440.5), (761, 453.5)], (767.2, 458.6)]]),
        'Easy In': ('green', [[(659.4, 438.2), (591.6, 454.7)]]),
        'Transfer Line': ('green', [[((740.4, 507.0), (743.5, 494.5)), [(735, 524), (735.5, 530)]]]),
        'Discovery Way': ('green', [[(537.5, 410.5), (558.1, 422.2), (606.1, 443.6), (705.8, 523.4), (768.9, 542.3)]]),
        'Lower Deer Run': ('green', [[(1005.3, 362.8), (850.2, 435.4), (824.0, 466.9)]]),
        'Teepee Flats Learning Area': ('green', [[[(843.8, 544), (841.3, 549), (840.3, 555), (840.5, 563)]]]),
        'Papoose Flats Learning Area': ('green', [[[(884, 567)]]]),
    },
}
PARKS = {'Area 15'}  # the sign for freestyle terrain stands at its top


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
