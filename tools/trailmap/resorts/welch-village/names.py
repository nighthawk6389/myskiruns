"""Welch Village's runs as its two maps print them, the front side and the Back Bowl, read on zoomed tiles of each with the found lines numbered over
it (tools/trailmap/line_tiles.py), in units of lines.UNIT px (two thirds of a px of the front map, 3 px of the Back Bowl's). prepare.py makes each
run's lines from them (tools/trailmap/join_names.py has a line's parts).

READING: per map, (NAME, rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a diamond, expert two
diamonds, park the orange pill.

Settled on the tiles, by the maps of 2018 and 2021 (skimap.org 17333 and 21078) and by OpenStreetMap's runs (tools/trailmap/osm_check.py topo):
- A line stops at its run's symbol and name and goes on after them. Where no line stands on both sides of a name, it has points down the letters.
- Sunrise Bowl is printed twice, above and below where Mary Jane comes in: one run. It begins below Amazing Grace's name.
- Harley's Hollow ends at its circle, where Dream Catcher, Dream Crossing and Harley's East meet; the line from there down is Harley's East's.
- Triple R, Long Way Home, Coulee and Paul's Trail meet where the blue line crosses the green one: Coulee and Paul's Trail begin there.
- Crosstrail Right has two ways in from the top, one on each side of the West Quad. It ends where Crosstrail Left and Twister begin.
- The short black line from Dud's Dream's top to Dan's Dive is Dud's Dream's: in 2018 and 2021 it hangs from that run's diamond.
- Nicola's Nook begins at the Look Out Quad and ends at Lookout's square; the line from Nicola's square straight down to that one is Lookout's.
- On the Back Bowl, Lauren's Ledge branches off Adam's Abyss, and Four Score off Lauren's Ledge. And Seven, Four Score and Lauren's Ledge end at
  Great Gorge's diamond; the five on the other side at the top of Carters Cliff.
- Black Forest has its two diamonds and its name in the trees and no line: a glade, its line along the name.
- The orange line beside the rope tow is the Terrain Park. Ski Bob is a blue run with two orange pills on it: the second of the two terrain parks
  the resort's trail map page counts (resort.PARKS). The snow report lists it as blue.
- Allie's Alley, the way back from the Back Bowl, is on both maps.
- The magic carpet, a run in the snow report's list, is a lift on the map.
"""

READING = {
    'front': [
        ('Mary Jane', 'green', [[(301.5, 83.4), [(276, 84.5), (269, 86.7), (262.5, 90.5), (257.5, 94.5), (254.5, 100), (252.8, 106.5), (253.2, 112), (257, 120.5)], (268.4, 134.0), ((295.5, 167.4), (301.5, 197.5))]]),
        ("Martha's Vineyard", 'green', [[(326.8, 83.2), [(336, 78.2), (344, 77.2), (353, 76.3), (362, 78), (370, 80.3), (377, 83.3), (384, 87.8), (389.7, 93.3), (393.2, 99.3), (393.6, 105.3), (391.8, 111), (387.3, 116), (381.5, 119.4)]]]),
        ('Amazing Grace', 'green', [[[(327, 91.3), (337.8, 95), (344, 98.1), (351, 101.9), (356.2, 104.7), (360.3, 106.9), (364.2, 109.2), (369.8, 112.1), (372.5, 114.5)]]]),
        ("Allie's Alley", 'blue', [[(399.1, 76.7)]]),
        ('Sunrise Bowl', 'green', [[(374.3, 124.2), (309.5, 190.9), ((250.6, 244.8), (301.5, 197.5)), (180.4, 287.7), (110.0, 379.0)]]),
        ('Cannon Ball', 'black', [[[(302.6, 88.2), (296.2, 96.5), (288.6, 106.2), (280.2, 117.8), (276.8, 125.2), (274.5, 128)]]]),
        ('Belle Creek Ridge', 'blue', [[(229.4, 111.4), (172.9, 218.5)]]),
        ('Dike Run', 'blue', [[(209.2, 165.9), (174.6, 258.9)]]),
        ("Rachel's Run", 'blue', [[[(277.8, 154.5), (275.6, 163), (271.5, 176), (265, 193), (258.5, 209.5), (253.5, 224), (252.8, 229)]]]),
        ('Leapin Liz', 'blue', [[(431.3, 150.1), (295.1, 237.0)]]),
        ('Ski Bob', 'blue', [[(453.4, 151.9), (405.0, 171.4), (329.8, 227.6), (304.9, 252.6)]]),
        ('Dream Catcher', 'blue', [[[(480, 152), (474, 156), (464.5, 161.5), (452, 170), (444, 174.3), (433, 180.2), (425, 185.8), (418, 190.6), (410, 196), (402, 202), (393.3, 207)]]]),
        ("Harley's Hollow", 'green', [[[(484.3, 162), (486.6, 169), (487.3, 178.5), (485.2, 187), (480.5, 193), (476.3, 198), (471.3, 202.3), (465, 205.4), (456, 207), (446, 207), (436, 206.5), (428, 206), (418.5, 205.8)]]]),
        ("Harley's East", 'green', [[(388.9, 214.1), (286.3, 275.9), (139.9, 386.0)]]),
        ('North Cut', 'black', [[(226.9, 326.9), [(209, 344.5), (201, 350), (194, 353.5), (187, 356.5), (181, 361), (176, 366.5), (172.5, 373.5)], [(169.3, 385.5), (165.6, 396.3)]]]),
        ('Dream Crossing', 'black', [[(382.9, 242.1), (177.6, 389.8)]]),
        ("Dud's Dream", 'black', [[(428.1, 224.2), (352.5, 279.2), (266.2, 331.1)], [(436.2, 227.1)]]),
        ("Dan's Dive", 'black', [[(418.6, 252.2), (246.2, 390.5)]]),
        ("Pete's Pike", 'black', [[(384.2, 307.1), (272.8, 395.0)]]),
        ('Long Way Home', 'green', [[[(489.6, 155), (496.5, 152.2), (506, 151), (517, 149.5), (530, 149), (547, 150), (561, 151.8), (576, 155), (587, 157.5)], (624.9, 168.1)]]),
        ('Chicken', 'black', [[(457.9, 275.2), (510.3, 417.2)]]),
        ('Bakkelyka', 'black', [[(502.9, 232.4), (574.5, 381.4)]]),
        ('Crosstrail Right', 'black', [[(543.4, 187.6), [(531, 199), (524.5, 204.5), (520.7, 211), (519.2, 218), (521, 225.5), (526.5, 230), (533, 237.5), (538.5, 244.5), (543.5, 252), (547, 261.5), (549.3, 271)], (551.2, 289.2)], [(512.5, 194.9)]]),
        ('Twister', 'black', [[(563.2, 319.3), (606.6, 406.6)]]),
        ('Crosstrail Left', 'black', [[(562.1, 285.7), [(577.5, 294.8), (584, 297), (597, 299.5), (610, 302.5), (622, 305.5), (632.5, 309)]]]),
        ('Wild Finale', 'black', [[(560.7, 188.6), (614.6, 283.6), (675.5, 352.2)]]),
        ("Nicola's Nook", 'blue', [[(571.1, 182.6), [(581.5, 191.5), (591.5, 193.5), (601, 197), (609.5, 201), (618, 204.8), (624.5, 210), (629.5, 217), (632.3, 226), (633.8, 236)], (635.2, 245.5)]]),
        ('Lookout', 'blue', [[(605.4, 228.5), (699.6, 351.5)]]),
        ('Cedar Fork', 'black', [[(709.5, 114.9), (659.5, 163.4)]]),
        ('Triple R', 'blue', [[[(711, 131.8), (707, 134.8)], ((657.8, 177.0), (655.8, 181.3))]]),
        ('Coulee', 'blue', [[((656.5, 195.8), (655.8, 181.3)), (733.6, 327.3)]]),
        ("Paul's Trail", 'green', [[[(656.5, 181.5), (661, 184.5)], (728.6, 241.7), (757.0, 255.5)]]),
        ('Lift Face', 'black', [[(724.2, 247.0), (741.2, 316.5)]]),
        ('Jon Jon', 'black', [[[(751.3, 166), (750.2, 172.3)], (768.5, 232.3)]]),
        ('Sweeny', 'black', [[(758.1, 162.7), (790.9, 241.6)]]),
        ("Anna's Alley", 'green', [[[(719.3, 128), (722.3, 123.9)], [(733.6, 115.1), (738.3, 112.9), (744.5, 112.8), (751, 113.7), (757.5, 115.1), (764.3, 117.3), (771, 120.3), (778, 124), (784, 128.3), (790, 133)], (812.8, 153.2)]]),
        ("Nanny's Knob", 'green', [[[(723.8, 131.4), (728, 129.8)], [(742, 131.3), (745.6, 132.7)], (815.2, 171.5)]]),
        ("Paula's Party", 'green', [[(851.7, 182.1), (869.2, 347.2)]]),
        ('Fowl Play', 'green', [[(778.2, 266.6), (788.6, 379.1)]]),
        ('Terrain Park', 'park', [[(849.9, 259.2), (859.0, 307.7)]]),
    ],
    'back': [
        ("Allie's Alley", 'blue', [[(159.9, 29.5), [(184, 25.3), (189, 27), (192.6, 31)]]]),
        ('And Seven', 'black', [[(109.5, 47.5), ((26.3, 230.0), (98, 276.3))]]),
        ("Lauren's Ledge", 'expert', [[((117.7, 96.2), (102.4, 104)), (98.1, 112.0), (78.3, 226.5), ((92.1, 259.9), (98, 276.3))]]),
        ('Four Score', 'black', [[((92.5, 104.9), (102.4, 104)), (63.4, 243.1)]]),
        ("Adam's Abyss", 'expert', [[(138.9, 82.5), (108.9, 231.4), (128.5, 267.0)]]),
        ('Great Gorge', 'black', [[[(99, 276.8), (108.5, 279), (124, 282.5), (133, 285), (141.5, 288), (150, 291), (158.5, 294), (167.5, 298.2), (177.8, 303.5), (186, 308), (194, 313), (204, 320)]]]),
        ('Black Forest', 'expert', [[[(187.5, 104), (187.8, 117), (192.5, 131), (197.5, 142.5), (205, 154.5), (211, 166.5), (218.3, 180), (224.5, 191), (231, 202.5)]]]),
        ('Great Scott', 'black', [[(180.8, 51.8), (257.6, 186.2)]]),
        ("Camryn's Cove", 'black', [[[(294, 57.3), (295.5, 65), (296.3, 75), (296.5, 85), (296, 95), (293.5, 105), (291, 114.5), (289.5, 124), (287.7, 134), (286, 144), (284, 154.5), (283, 165)], (283.6, 173.2)]]),
        ("Tyler's Turn", 'black', [[[(336.2, 65.5), (335, 72), (334.5, 82), (332, 92.5), (328, 103), (324.3, 113), (320.5, 123), (316, 134), (310, 144)], (281.6, 186.2)]]),
        ('Lucas Loop', 'black', [[[(365.7, 67), (368.3, 75.5), (367, 85), (363.5, 95.5), (359, 104), (354.5, 112.5), (349.5, 121), (343.5, 130.5), (337.5, 139)], (303.5, 186.3)]]),
        ("Mason's Basin", 'black', [[(394.6, 80.5), (307.2, 202.8)]]),
        ('Carters Cliff', 'black', [[[(263.2, 221), (263, 228.5), (260, 239), (257.3, 248), (253.5, 256.5), (249.5, 265), (246.5, 272.5), (243.3, 279.5), (240, 286.5), (237.5, 294), (234.5, 303.5), (231.5, 311.5), (228, 318.5)]]]),
    ],
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
