"""Sunlight Mountain Resort's runs as its map prints them, read on zoomed tiles of the map with the found lines numbered over it
(tools/trailmap/line_tiles.py), in units of lines.UNIT px of the image. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per side of the mountain (the three chairs, and the East Ridge of the map's own sign), NAME: (rating, [line, ...]). A rating is
the printed symbol's: green a circle, blue a square, black a diamond, expert two diamonds, park the orange pill.

Settled on the tiles, by OpenStreetMap's runs (work/sunlight/osm.json, from tools/trailmap/osm_check.py fetch) and by the older map the
resort's uphill routes are drawn on:
- A line stops at its run's name or symbol and goes on after it: each is carried through them.
- No symbol of their own: Midland Traverse, Que Pasa, Rapid Transit, The Heathen, Teeds Run, Banzai, Tod's Ride, Devil's Dare, Gnarly
  Knob and Tom J's Glades. Theirs is the level of the resort's own list (report.json). A1, A2 and A3 have the two diamonds of
  "Aligator Alleys", the name of the three together; both Wishbones and Sherman Forest the one diamond they leave from.
- Defiance is printed above and below Grizzly Road, each with one diamond: one run of two lines (the list has the lower one as expert).
- Columbine is printed twice, with a circle down to where its line turns blue and with a square from there: two runs of one name (the list
  calls the first Upper Columbine).
- Grizzly runs to the fork; its line goes straight on as The Parks, the other branch is Grizzly Road (once printed "Grizzy Road"), down to
  the Primo chair, where Midway begins.
- The traverse from Grizzly Road behind "Gilberto Glades" goes on into A1, and is A1's in OpenStreetMap; Gnarly Knob, its other branch,
  has its own start there.
- The loop's line goes on through Tercero's circle to Midway; Tercero's goes on under its chair, a short way before the chair's name.
- Columbine and Sunburst cross at a narrow angle and share a few px there, each its own.
- Dotsero's line leaves its square beside its name; Lower Beaujolais ends at that square.
- The dashed lines are the glades'. Gilberto Glades is a name and two diamonds in the trees: a marker. Cassanova Glades and Blue Tango
  have a name and a symbol down their slope, with no line: the stretch along them.
- "Hike-out only" (brown) is the way back from the East Ridge, not a run; the uphill routes (dashes) are not runs either.
"""

# drawn lines too short, or too close to a symbol, for lines.py; and the way along a curved name whose letters lead it astray
SHORT_LINES = [
    ('blue', [(478, 46), (479.2, 50.8), (481.5, 54.6)]),
    ('blue', [(553.3, 90), (558.2, 91.3), (564.3, 96.6), (571.8, 103.9), (579.6, 114.3), (586.4, 122.1), (591, 126), (595, 127)]),
    ('blue', [(525.5, 49.4), (529, 55), (533.6, 60.2), (538.7, 65.4), (546.2, 71.8), (554, 77.6), (561.6, 82.8)]),
    ('blue', [(571, 90.4), (576, 90.5), (580.2, 90.7), (585.2, 91.1), (588.8, 91.8), (593.2, 94.8), (600.7, 99.8), (607.9, 105.6), (615.7, 112.4), (624.6, 118.8), (629.3, 121.7), (634.3, 124.6), (636.6, 125.9)]),
    ('blue', [(535, 84.2), (530.8, 87), (527.4, 91)]),
    ('green', [(638.2, 131.1), (644.2, 135.6), (650.4, 140.4), (658.3, 145.6), (662.9, 148.2), (667.9, 150.1), (673.8, 151.8), (682.9, 154), (692.6, 155.8)]),
    ('green', [(654.8, 147), (660, 153.5), (666.2, 161)]),
    ('green', [(677.5, 345.5), (682, 347), (687.5, 348.3)]),
    ('blue', [(574.2, 224.7), (567.3, 228.8)]),
    ('blue', [(647.5, 162), (654, 162.3)]),
    ('blue', [(728.8, 185), (738.5, 186.3)]),
    ('blue', [(684.2, 212.2), (688, 215.8), (692, 219.5)]),
    ('black', [(574.4, 328.6), (569.2, 334.4), (562.5, 342.5), (557.3, 349.6), (550.2, 358.5), (543.8, 364.8), (539.6, 368.6)]),
    ('black', [(545.8, 384.5), (543.6, 388), (541, 392.6)]),
    ('black', [(611.6, 344.4), (609, 346.3), (605.3, 347.9)]),
    ('black', [(562.5, 393.6), (561, 396.8)]),
    ('black', [(611.2, 347.4), (607.8, 350.4)]),
    ('black', [(578.5, 396), (577.5, 398.8)]),
    ('black', [(614.3, 348.5), (614.1, 353.8)]),
    ('black', [(595, 398), (592.4, 402)]),
    ('green', [(431, 224), (427.8, 231)]),
    ('green', [(434.2, 235), (435.8, 243)]),
    ('blue', [(474.5, 279.7), (478.5, 282.3), (480.8, 286.5)]),
    ('blue', [(363.5, 274.2), (368.3, 275), (374, 276)]),
    ('blue', [(407.8, 282), (409.2, 287), (411.2, 294), (413, 299)]),
    ('blue', [(418, 338), (417.6, 344.3)]),
    ('blue', [(449.3, 350), (449.2, 357)]),
    ('blue', [(459.2, 387.7), (466.2, 389.7), (476.2, 390.8)]),
    ('black', [(159.6, 239.3), (158, 245.7)]),
    ('black', [(304.6, 212.2), (301.9, 215.2)]),
    ('black', [(281, 244.8), (279.2, 248.3)]),
    ('black', [(309.2, 227), (305.4, 228.8)]),
    ('black', [(313.3, 240.1), (311.8, 242.4)]),
    ('black', [(319.3, 251.1), (314.6, 255.8)]),
    ('black', [(322.8, 258.6), (322.6, 261.8)]),
    ('black', [(318.8, 305.4), (318.3, 309.4)]),
    ('black', [(149.4, 377.8), (149.8, 382.6)]),
    ('black', [(192.4, 373.9), (189.6, 378)]),
    ('black', [(243.9, 377.8), (241.6, 384.2)]),
    ('black', [(290.6, 303.6), (288.4, 309.6)]),
    ('black', [(281, 337.5), (281.6, 342.5)]),
]
# where one drawn line is two runs', or runs into a letter (prepare.py cuts it there)
SPLITS = [('black', (224.2, 287.4)), ('black', (218.0, 303.5)), ('black', (296.0, 288.0))]
READING = {
    'primo': {
        'Grizzly': ('green', [[(468.1, 38.0), ((412.4, 54.0), (405.9, 55.9))]]),
        'The Parks': ('green', [[((380.0, 58.5), (405.9, 55.9)), (298.0, 82.0)]]),
        'Grizzly Road': ('green', [[(352.6, 79.9), (189.5, 120.3), (278.8, 183.3), (379.1, 179.0), (462.0, 193.7)]]),
        'Ute': ('green', [[(527.3, 47.9), (682.6, 130.5), (843.8, 275.7), (802.9, 339.4), (632.4, 410.9), (488.6, 404.1)]]),
        'Midway': ('green', [[(486.0, 207.0), (487.6, 227.8), (482.2, 291.8), ((485.2, 340.0), (477.3, 306.0))]]),
        'Little Max': ('blue', [[[(467.2, 42.8), (464.2, 44.6), (461.2, 48.4), (458.6, 52.6), (456.4, 57.4), (455, 63), (454.7, 69.8), (456, 74.8), (457.6, 79.4), (458.1, 80.9)]]]),
        'Sun King': ('blue', [[(509.7, 54.7), (492.3, 66.3), (470.5, 74.5), (444.2, 92.1), (469.4, 158.9)]]),
        'Blue Catwalk': ('blue', [[(478.3, 47.2), (516.2, 66.4), (581.3, 116.25)]]),
        'Sundance': ('blue', [[(528.12, 53.6), (572.6, 96.5)]]),
        "Ferret's Hollow": ('blue', [[(630.55, 122.43)]]),
        'Joslin': ('blue', [[(531.85, 86.3), (520.8, 102.2), (517.0, 190.8)]]),
        'Blue Tango': ('blue', [[[(517.5, 160), (505, 172.6), (490.6, 183)]]]),
        'Beaujolais': ('blue', [[(284.4, 106.4), (346.9, 212.6)]]),
        'Rebel': ('blue', [[(321.3, 110.1), (419.8, 162.7)]]),
        'Grizzly Face': ('blue', [[[(235.2, 112.2), (231, 114), (225.7, 117), (220.8, 122.8), (217.4, 126.8), (214.6, 131), (212.4, 136), (211.2, 141), (210.9, 146), (211.7, 150.4), (214, 156)]]]),
        'Primo': ('black', [[(484.7, 57.4), (484.7, 129.0), (476.5, 158.7)]]),
        'Blue Finger': ('black', [[[(513, 67), (515, 74), (516.8, 83), (518.6, 92), (519.8, 97.5)]]]),
        'Zephyr': ('black', [[(371.3, 95.2), ((378.2, 118.2), (375.5, 116.1)), (421.2, 155.4)], [((359.8, 103.3), (375.5, 116.1))]]),
        "Tom J's Glades": ('expert', [[[(414.3, 60.8), (414.8, 66), (416, 74.6), (419.3, 82.3), (421, 86), (427, 93)]]]),
        'Zephyr Glades': ('expert', [[[(391.3, 73), (391.6, 78), (393.2, 85.8), (398, 98.5), (401, 105.7), (409.6, 115.4), (424.2, 123.4), (432.7, 129.5), (439.6, 136), (445.8, 144.6), (450.4, 153.8), (454.6, 163.8), (458.2, 176)]]]),
        'Joslin Glades': ('expert', [[[(557.2, 95.6), (558, 101), (555.8, 111.5), (557.4, 117.7), (554.6, 126), (547.7, 137), (540, 143.8), (531.5, 150), (522.6, 157.2)]]]),
        'Gibson Glades': ('expert', [[[(243.7, 116.7), (240.7, 119.8), (233.8, 128.5), (233.8, 135.5), (233.3, 144), (234.4, 154.5), (235.8, 159)]]]),
    },
    'segundo': {
        'Segundo Road': ('green', [[(615.7, 126.1), (654.35, 143.0)]]),
        'Columbine': ('green', [[(656.1, 148.62), (676.0, 176.2), (740.1, 218.1)]]),
        "Ivy's Run": ('green', [[(734.2, 260.8), (810.0, 301.9)]]),
        'Buckmaster': ('green', [[(678.62, 345.88), (736.3, 376.7)]]),
        'Peace Pipe': ('blue', [[(583.0, 140.4), (503.1, 213.1)]]),
        'Dawson': ('blue', [[(628.6, 180.2), (536.4, 225.7)]]),
        'Crystal': ('blue', [[(624.4, 202.7), (570.75, 226.75), (518.8, 258.5)]]),
        'Cornice': ('blue', [[(641.8, 209.0), (623.2, 317.9)]]),
        'Ute Cutoff': ('blue', [[(652.38, 162.23), (675.4, 164.1), (731.22, 185.32)]]),
        'White River': ('blue', [[(679.9, 204.7), (656.6, 354.6)]]),
        'Sunburst': ('blue', [[(691.0, 218.57), (720.4, 273.1), (730.4, 346.9)]]),
        'Columbine (blue)': ('blue', [[(736.4, 248.5), (710.3, 286.7), (667.7, 353.0)]]),
        'Fliprock': ('blue', [[(751.1, 224.2), (817.3, 272.7)]]),
        'Segundo': ('black', [[(568.7, 217.1), (514.8, 362.0)]]),
        'Showdown': ('black', [[(571.6, 320.9), (510.7, 390.3)]]),
        'Holiday Hill': ('black', [[(581.6, 319.0), (553.75, 354.05), (530.5, 382.2)]]),
        'Frying Pan Alley': ('black', [[(597.4, 321.8), (544.15, 387.12)]]),
        'E. Wishbone Alley': ('black', [[(606.22, 347.5), (561.38, 396.0)]]),
        'Sherman Forest': ('black', [[(608.65, 349.65), (577.75, 398.1)]]),
        'W. Wishbone': ('black', [[(615.2, 327.2), (614.15, 352.48), (594.35, 399.0)]]),
        'Cassanova Glades': ('expert', [[[(576, 163.5), (565, 180), (551.2, 200.6)]]]),
        "Charlie's Glades": ('expert', [[[(674.2, 206.2), (672, 218), (667.6, 227.5), (661.2, 236), (654, 243.8), (647.3, 252), (642, 261.7), (637.6, 274.5), (637, 282), (636.8, 291.4), (636.9, 303.2), (639, 313.5), (642.3, 325)]]]),
    },
    'tercero': {
        'Loop': ('green', [[(430.2, 225.75), (432.9, 272.0), ((461.1, 292.9), (477.3, 306.0))]]),
        'Tercero': ('green', [[(434.6, 237.0), (445.4, 292.5)]]),
        'Enchanted Forest': ('blue', [[[(441.5, 244.3), (449, 244.2), (457, 243.9), (464, 244), (468.8, 246), (470.6, 249.5), (469, 253.3), (464.5, 256.5)], (454.7, 261.1), (475.5, 280.35)]]),
        'Lower Beaujolais': ('blue', [[(372.57, 275.75), (436.1, 320.4)]]),
        'Sundown': ('blue', [[(408.15, 283.25), (417.7, 342.73)]]),
        'Dotsero': ('blue', [[(449.28, 351.75), (445.6, 372.9), (473.7, 390.53)]]),
        'Sherick Park': ('park', [[[(496.3, 284), (495.4, 294.3), (493.2, 304), (492, 330), (492.3, 349), (493.4, 357.5)]]]),
    },
    'east-ridge': {
        'Defiance': ('black', [[[(262.3, 107.2), (256, 114.8), (251, 121), (249, 126.5)], (259.0, 170.1)], [[(253.5, 178.8), (250, 181.5), (240, 188), (231, 194.5), (228.5, 199)], (241.8, 236.9)]]),
        'Inspiration': ('black', [[(249.9, 211.4), (260.2, 287.0)]]),
        'Midland Traverse': ('black', [[(197.1, 304.7), (378.0, 335.2)]]),
        "Perry's Plunge": ('expert', [[(171.2, 167.8), (134.9, 234.9), (137.6, 270.8)]]),
        'Deception': ('expert', [[(196.5, 185.2), (159.2, 240.9), ((157.6, 268.0), (159.6, 287.5))]]),
        'A1': ('expert', [[[(290, 185.5), (282, 190.3), (272, 196), (262.5, 199.8)], ((235.0, 207.5), (258.4, 201.6)), (179.4, 232.4), (176.5, 286.0)]]),
        'A2': ('expert', [[[(204.5, 213.5), (203, 219), (200.5, 226), (198.8, 235)], ((195.5, 255.0), (198.3, 241.5)), (189.4, 289.1)]]),
        'A3': ('expert', [[(219.3, 219.3), ((209.8, 255.0), (212.9, 242.4)), (204.2, 290.2)]]),
        'Que Pasa': ('expert', [[(237.2, 253.1), (221.8, 293.6)]]),
        'The Alamo': ('expert', [[((259.0, 204.5), (258.4, 201.6)), (282.0, 254.7), (292.6, 277.5), (295.6, 293.0)]]),
        'Rapid Transit': ('expert', [[[(295, 202), (289.3, 206.1), (283.3, 211.4), (277.6, 216.8), (270.8, 223.3), (266, 228.4)]]]),
        'The Heathen': ('expert', [[(302.57, 214.45), (280.55, 245.68)]]),
        'Teeds Run': ('expert', [[(306.35, 228.35), (281.3, 273.4)]]),
        'Banzai': ('expert', [[(312.18, 241.83), (294.1, 264.6)]]),
        "Tod's Ride": ('expert', [[(318.12, 252.27), (298.5, 284.6)]]),
        "Devil's Dare": ('expert', [[(322.75, 259.4), (318.68, 306.4)]]),
        'Gnarly Knob': ('expert', [[[(290, 185.5), (288.6, 190), (289.6, 195.5)], (300.0, 206.0), (345.7, 269.8)]]),
        'Lower Deception': ('expert', [[((164.5, 301.0), (159.6, 287.5)), (149.5, 379.0), (162.9, 406.3)]]),
        'Lower Que Pasa': ('expert', [[(215.2, 312.1), (191.7, 374.92), (182.7, 399.4)]]),
        'Lower Defiance': ('expert', [[(251.7, 310.6), (243.33, 379.4), (236.6, 397.3)]]),
        'Vortex': ('expert', [[(288.95, 308.1), (281.15, 338.75), (276.0, 377.2)]]),
        'Cedar Glades': ('expert', [[[(150.4, 283.3), (153, 294.3), (154.5, 304.6), (154.6, 315), (151.2, 324.8), (145, 333.5), (133.8, 344), (128, 356.5), (132.8, 366.6), (140.8, 373.5), (143, 375.3)]]]),
        'Sundown Glades': ('expert', [[[(361.3, 278.8), (361.5, 283.5), (363.5, 292), (365.8, 299.4), (367.3, 306.6), (372.6, 319.6), (373.1, 325.6), (374.6, 329.1), (376.4, 330.9)]]]),
        'Gilberto Glades': ('expert', [[[(305.9, 194)]]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
