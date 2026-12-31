"""Cannon Mountain's runs as its map prints them, read on zoomed tiles of the map with the found lines numbered over it
(tools/trailmap/line_tiles.py), in units of lines.UNIT px of the image. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per area, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a diamond.

Settled on the tiles, and by OpenStreetMap's runs (tools/trailmap/osm_check.py topo) and the resort's list (report.json):
- A line stops at its run's name and goes on after it: each is carried through its name. A run with no line but its name, which
  then lies down the run in the line's place (Big Link, Spookie, Lower Hardscrabble, Chute, ...), is the stretch along the name.
- The upper halves of Gremlin, Red Ball and Turnpike are blue and the lower ones green under one name each: the list's Upper and
  Lower. So are Fleitman Trail's green part in the Tuckerbrook area and its blue one 'To Mittersill'.
- The blue square below Baron's Run, with a line on either side and no name, is the list's Baron's Run, Lower (OpenStreetMap has the
  whole run as one).
- The blue arc from Taft Slalom down to Upper Ravine is Taft Slalom's, as in OpenStreetMap. The line past the hiking sign to The
  Saddle's symbol is The Saddle's.
- The line between Middle Ravine's symbol and Lower Ravine's name is both: cut where OpenStreetMap has Lower Ravine begin, below
  Turnpike's fork.
- The short blue line from the end of Rocket over Tram Cutback to the lift's foot is Rocket's, which ends there in OpenStreetMap.
- The black line past Ride Around's symbol is the end of DJ's Tramline. Ride Around has no line: a marker on its name.
- Vista Way has two branches, both drawn, and its first stretch from the lift behind the summit's buildings.
- Glades whose name stands in the trees: a marker at the symbol.
"""

# drawn lines too short, or too close to a lift, for lines.py
SHORT_LINES = [
    ('blue', [(500.3, 27.1), (492.3, 29.0)]),
    ('blue', [(430.1, 54.9), (427.6, 56.1)]),
    ('blue', [(418.6, 78.3), (421.1, 80.2)]),
    ('blue', [(416.9, 96.8), (415.5, 98.9), (416.5, 101.4)]),
    ('blue', [(534.7, 183.3), (535.4, 188.3)]),
    ('black', [(616.7, 90.5), (617.7, 92.6), (617.6, 95.1)]),
    ('black', [(391.1, 218.3), (387.4, 221.4)]),
    ('green', [(612.1, 325.0), (607.6, 325.7)]),
    ('green', [(613.8, 337.5), (608.8, 337.8)]),
    ('blue', [(734.2, 338.0), (734.2, 342.0)]),
    ('blue', [(735.0, 298.2), (732.5, 298.9)]),
]

READING = {
    'upper-mountain': {
        'Vista Way': ('blue', [[(493.1, 28.8)], [(471.3, 31.5), (429.9, 55.0), ((419.4, 62.1), (428.1, 56.4))], [(470.5, 35.8)], [((430.9, 60.0),
            (428.1, 56.4))]]),
        'Tramway': ('blue', [[(474.8, 38.5), (425.9, 69.6)]]),
        'Upper Cannon': ('blue', [[(489.3, 37.7), (433.6, 88.5)]]),
        "David's Detour": ('blue', [[(419.9, 79.2), (421.1, 88.0)]]),
        'Profile': ('black', [[(505.2, 42.9), (489.5, 102.2)]]),
        'Skylight': ('black', [[(522.3, 45.5), (557.1, 85.1)]]),
        'Taft Slalom': ('blue', [[(527.6, 35.6), (594.3, 66.9)], [(594.1, 73.4)]]),
        'Upper Ravine': ('blue', [[(535.2, 45.8), [(555.8, 61.7), (559.8, 64.4), (569.9, 68.7), (578.2, 73), (581.5, 75.1), (584.2, 77.2),
            (586.6, 79.7), (587.9, 82.4), (589.6, 85.9), (591.3, 88)], ((542.5, 105.2), (496.2, 114.7)), [(493.1, 116.9), (490.3, 118.2)]]]),
        'Upper Hardscrabble': ('black', [[(609.0, 76.4), (544.5, 108.3)]]),
        'Animal Glade': ('black', [[[(474.2, 91.1)]]]),
        'Lost Boys Glade': ('black', [[[(463.3, 82.9)]]]),
        'Go Green Glade': ('black', [[[(509.3, 100.4)]]]),
        'Global Warming Glade': ('black', [[[(537.1, 51.3)]]]),
        'Wicked Haahhd': ('black', [[(616.8, 90.7), (611.7, 98.9), (571.4, 150.2)]]),
        'Kinsman Glade': ('black', [[(400.5, 78.9), (349.6, 95.8), (246.8, 202.9)]]),
        "DJ's Tramline": ('black', [[(364.2, 123.0), (242.9, 228.4), (198.7, 264.7)]]),
    },
    'mid-mountain': {
        'Big Link': ('blue', [[[(428.9, 98.3), (432.4, 100.2), (440, 104.5), (448.5, 109)]]]),
        'Easy Link': ('blue', [[[(431.3, 103.8), (433.3, 107.2), (439.8, 111.9), (443, 113.3), (450, 115.3)]]]),
        'Missing Link': ('blue', [[[(456.1, 113.2), (458.5, 118.3), (462, 125), (464.5, 130)]]]),
        'Goat Path': ('blue', [[[(453, 121), (451.2, 122.4), (445.3, 127.6), (441.5, 128.4)]]]),
        'Spookie': ('blue', [[[(458.5, 138), (452.7, 142.9), (446, 146.3), (438.5, 150), (434.7, 152)]]]),
        'Middle Cannon': ('blue', [[(416.2, 97.8), (424.5, 148.5)]]),
        'Rock Garden': ('blue', [[(419.4, 161.7), [(419.3, 172), (417.5, 178.5), (415.3, 185.5), (413.8, 190)], (412.9, 201.2)]]),
        'Lower Cannon': ('green', [[(418.4, 218.9), (428.9, 292.1)]]),
        'Parkway': ('green', [[(440.7, 229.1), (438.2, 297.1)]]),
        'Bypass': ('black', [[(404.0, 97.4), (417.6, 130.8)]]),
        'Extension': ('black', [[(416.9, 143.0), (394.9, 190.2)]]),
        'Upper Gremlin': ('blue', [[(432.0, 162.2), [(433.7, 171.5), (434.8, 176.5), (436.2, 183.5), (438.3, 190.4), (440, 195.8)], (446.3, 204.1)]]),
        'Lower Gremlin': ('green', [[(453.4, 233.9), (449.9, 306.5)]]),
        'Middle Ravine': ('blue', [[[(466.6, 133), (466.5, 136), (466.3, 147.7), (466, 155.8), (465.3, 161.4), (464.6, 167), (462.7, 173.6),
            (460.9, 177.4)], ((456.7, 185.0), (455.5, 194.2))]]),
        'Lower Ravine': ('blue', [[((461.6, 208.4), (455.5, 194.2)), (477.7, 297.7)]]),
        'Chute': ('blue', [[[(467.9, 283.5), (468.6, 288.6), (469.6, 303.8)]]]),
        'Short Fuse': ('black', [[(515.1, 115.6)]]),
        'The Creek': ('black', [[(519.7, 136.9), (526.5, 175.9)]]),
        'Amazon Glade': ('black', [[(548.1, 117.0), (527.8, 170.7)]]),
        'Mushroom Glade': ('black', [[[(534.5, 167.1)]]]),
        'Middle Hardscrabble': ('black', [[(571.0, 116.5), [(576.9, 124.8), (576.1, 127), (574.1, 129.8), (571.3, 131.2), (568.2, 132.3),
            (565, 133.1), (561.9, 135.3), (559.7, 138.3), (559.3, 142), (559.3, 145.7), (558.6, 149.2), (556.3, 153.1), (552.1, 159.8),
            (547.2, 165.3), (541, 171.4), (537.6, 176.1)], (520.1, 184.3)]]),
        'Middle Hardscrabble Cut-Thru': ('blue', [[(535.0, 185.8), (531.6, 197.5)]]),
        'Lower Hardscrabble': ('blue', [[[(513.3, 128), (512.4, 131.1), (510.1, 138), (508.4, 143.2), (504.9, 150.7), (503.2, 154.1),
            (502.3, 161.6), (501.9, 171.3), (501, 181), (500.1, 191.5), (499.2, 196.2)]]]),
        'Upper Red Ball': ('blue', [[(514.1, 201.9), (539.9, 237.1)]]),
        'Lower Red Ball': ('green', [[(532.9, 248.0), (490.9, 286.9)]]),
        'Blue Ball': ('blue', [[[(501.2, 202.5), (503.8, 205.1), (508.2, 211.5), (509.9, 215.5), (511, 222.6)]]]),
        'Upper Turnpike': ('blue', [[(469.1, 187.1), (500.8, 222.6)]]),
        'Lower Turnpike': ('green', [[(511.0, 230.6), (488.7, 271.9)]]),
        'Stinky Street': ('blue', [[[(489.5, 218), (486.7, 221.6), (484.6, 224.5), (479.7, 229.6), (476.2, 233), (473.4, 235.3)]]]),
        'Turnpike Glade': ('blue', [[[(482.4, 234.8)]]]),
        'Time Zone': ('blue', [[(404.2, 277.2), (406.7, 335.3)]]),
        'Toss-Up Park': ('black', [[[(418.7, 273.1), (418.6, 278.3), (418.8, 281.5), (420, 292.6), (421.8, 301.7), (424.2, 312.5)]]]),
    },
    'front-five': {
        'Avalanche': ('black', [[(350.2, 210.0), (272.6, 267.7)]]),
        "Paulie's Folly": ('black', [[(374.4, 210.2), (340.9, 224.5), (285.4, 277.2)]]),
        'Zoomer': ('black', [[(385.8, 213.9), (363.5, 228.5), (320.5, 274.5)]]),
        'Zoomer Lift Line': ('black', [[(390.7, 218.6), (383.1, 226.0), (334.5, 268.5)]]),
        'Rocket': ('blue', [[(389.2, 236.6), (351.8, 281.1), (321.3, 299.4)]]),
        "Gary's": ('blue', [[(399.9, 257.2), (347.1, 301.3)]]),
        "Mickey's Margin": ('blue', [[[(402.9, 216.9), (402.9, 221), (405, 228), (406.8, 236)]]]),
        'Zoomalanche': ('blue', [[[(379, 217.4), (370, 217), (360, 216.5), (349.4, 216), (345.8, 215.5)]]]),
        'Banshee Cut-Thru': ('blue', [[[(316, 221.4), (306, 222.4), (294.2, 223.3), (277.7, 223.5), (274.1, 223.4)]]]),
        'Banshee': ('blue', [[(281.0, 234.3), (256.6, 272.1)]]),
        'Banshee Lift Line': ('blue', [[(272.2, 235.3), (230.0, 274.6)]]),
        "Jasper's Hideaway": ('blue', [[(266.5, 230.2), (219.4, 267.7)]]),
        'Banshee Glade': ('blue', [[[(224.2, 254.4)]]]),
        'Ride Around': ('blue', [[[(210.5, 262.7)]]]),
        'Tram Cutback': ('blue', [[(336.5, 289.9), (281.3, 288.4), [(275, 288.6), (269.6, 287.8)]]]),
        'Skateway': ('green', [[[(264.8, 285.9), (266, 289.1), (267, 291.6), (269.5, 295.7), (273.6, 300), (278.6, 303.6)]]]),
        'Lakeside': ('green', [[[(363.7, 331.4), (368.2, 332.5), (382.3, 333.2), (392, 333.6)]]]),
        'Whiskey Towne': ('black', [[[(271.2, 259.4)]]]),
        'Echo Woods Glade': ('black', [[[(310.4, 270.6)]]]),
        'Lakeview Glade': ('black', [[[(334.9, 279.6)]]]),
        "Snowmakers' Glade": ('blue', [[[(353.5, 324.4)]]]),
        "Lil' Bertha": ('blue', [[[(382.8, 315.8)]]]),
    },
    'tuckerbrook': {
        'Raven Ridge': ('green', [[(532.4, 287.7), (601.8, 286.2)]]),
        'Fox Tail': ('green', [[(566.5, 296.4), (523.9, 323.3)]]),
        'Bear Paw': ('green', [[(584.7, 296.4), (532.5, 321.3)]]),
        'Deer Run': ('green', [[[(606, 294.5), (604.1, 297), (597, 306.5), (589.7, 317), (586.8, 321.3)], (582.7, 329.2), [(581.2, 335.5),
            (581, 337.5)], (586.4, 353.0)]]),
        'Moose Alley': ('blue', [[(615.7, 297.3), (617.0, 357.2)]]),
        'Turkey Trot': ('blue', [[(635.6, 294.6), (648.2, 349.8)]]),
        'Rabbit Path': ('blue', [[(650.4, 293.2), [(662.1, 297.2), (667.2, 299.2), (671.1, 301.4), (677.6, 305.3), (681.7, 308.1), (685.9, 312.6),
            (687.9, 315.6), (689.2, 318.1), (689.8, 320.9)], (682.6, 327.6)]]),
        'Coyote Crossing': ('green', [[(663.3, 306.1), (647.4, 313.9), (627.1, 320.7), (609.9, 325.4), [(598, 327.7), (590, 328.9)]]]),
        'Huckerbrook': ('green', [[[(518.2, 291), (517.4, 294.1), (514.7, 299.9), (511.6, 308.5), (509.4, 314.7), (506.9, 322.1), (505.1, 331.6),
            (504.2, 336.1)]]]),
        'Brookside': ('green', [[(513.1, 340.9), (572.5, 366.3)]]),
        'Upper Fleitman Trail': ('green', [[(545.4, 334.7), (566.4, 334.9), [(574, 335.6), (580.9, 336.8), (591, 337.7), (598.8, 338),
            (606.9, 338.4)], (611.3, 337.6), (629.3, 337.2), (649.4, 338.4)]]),
        'Lower Fleitman Trail': ('blue', [[(670.2, 347.7), [(676.4, 349.9), (679.5, 351.3), (687.4, 356), (696, 361), (702.5, 363.7)],
            (722.6, 372.5)]]),
        'Bobcat Glade': ('blue', [[[(527.1, 309.8)]]]),
        "Robin's Nest Glade": ('blue', [[[(557.8, 346.5)]]]),
        'Peregrine Parkway Glade': ('blue', [[[(627.5, 297.5)]]]),
    },
    'mittersill': {
        'The Saddle': ('blue', [[(628.4, 72.9), (659.8, 74.2), (699.4, 107.7)]]),
        "Upper Baron's Run": ('black', [[(696.6, 149.6), (657.8, 271.7)]]),
        "Lower Baron's Run": ('blue', [[(701.4, 306.6), (725.3, 343.7)]]),
        'Mittersill Lift Line': ('black', [[(746.3, 181.6), (751.6, 309.6)]]),
        'Skyline': ('black', [[(768.8, 148.7), (818.3, 172.2), (831.8, 177.4), (842.3, 181.4)]]),
        'Track Track': ('blue', [[(781.0, 172.7)], [[(815.9, 174.9), (803, 175), (790.9, 174.5), (786.9, 173.4), (784.3, 171.8)]]]),
        'Cannonball': ('black', [[(753.6, 147.9), [(767.3, 159.2), (767.6, 162.3), (767.6, 165.1), (766.1, 168.2), (763.6, 171.2), (760.6, 174.3),
            (757.2, 176.5), (753.5, 178.6), (749.8, 180.3), (747, 183), (745.9, 188.5)]]]),
        'Ridge Run': ('black', [[(834.6, 193.2), (772.9, 212.7)]]),
        'Dragons Drop': ('black', [[(740.2, 206.3), (738.4, 295.7)]]),
        "Idiot's Delight": ('black', [[(856.8, 191.3), (874.7, 252.6)]]),
        'Candy Land': ('black', [[(853.7, 209.6), (852.0, 281.4)]]),
        'Taft Training Slope': ('black', [[(774.4, 242.1), (784.7, 349.3)]]),
        'North Slope': ('blue', [[(831.3, 305.0), (866.0, 366.5)]]),
        'Christiana Slope': ('blue', [[(723.5, 304.9), [(726.5, 311.5), (725.7, 315.7), (727.3, 320), (730, 324), (732.7, 330.3), (734, 335.6)],
            (734.2, 340.0)]]),
        'Access Trail': ('blue', [[(733.8, 298.5), [(731.6, 298.5), (720, 300), (708.4, 301), (703.5, 301.5)]]]),
        'Way Back': ('blue', [[(637.5, 265.2), [(630, 269.9), (628.3, 270.9), (620.4, 272.6), (611.1, 274.9), (607.3, 275.1)], (592.3, 275.4)]]),
        'Golden Birches Glade': ('black', [[[(686.8, 282.2)]]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
