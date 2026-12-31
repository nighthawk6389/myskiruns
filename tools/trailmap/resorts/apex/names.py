"""Apex's runs as its map prints them, read on zoomed tiles of the map with the 2022 PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of that PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per area (the lift a run is skied from, and the Wildside), NAME: (rating, [line, ...]). A rating is the printed
symbol's: green a circle, blue a square, black a diamond, expert two diamonds.
UNNAMED: the drawn lines with no name on the map.

Settled on the tiles and by which runs meet where in OpenStreetMap (osm_check.py topo):
- Grandfather's Trail comes down to Rookie's Trail, and the one stroke goes on below under Grandfather's name: cut there.
- 97 and 97C are one stroke, 97C printed on it below the place where Juniper's short branch comes in: cut there.
- Two names are printed twice, each on a line of its own that ends on the other: Juniper and Chute. Both lines are the run's.
- Gambit, Motherlode and Old Mill go on below the traverse they cross, with no name there: OpenStreetMap has each down to
  Stock's Traverse.
- The Cut and Grandmother's Trail are on both paintings, the main one and the Wildside inset: one run each, with lines on both.
- The line under Granny's Glades' name is Grandmother's Trail, blue: Granny's ends on it.
- Little Nuggets, Okanagan Park, Claim Jumper and Prospector are the terrain parks, an orange bar each on a black line; the last
  two have a diamond too. The other two have no rating: blue, as every map's parks.
- Hidden Gold's name has an arrow to its glade (the purple patch between Maverick and Finger), Any Which Way Glades is another:
  no line, so a marker at the symbol.
- Window's name is printed level across its line: the line goes on straight through it.
"""

READING = {
    'quickdraw': {
        "Grandfather's Trail": ('green', [[(644.4, 206.5), (728.8, 232.9), (764.1, 233.3), (993.3, 275.8), (785.1, 431.3),
            ((709.9, 507.2), (753.6, 476.6)), (581.5, 543.6)]]),
        '97': ('blue', [[(636.8, 215.7), ((675.7, 260.1), (672.8, 300.2))]]),
        '97C': ('blue', [[((663.5, 329.2), (672.8, 300.2))]]),
        'Juniper': ('blue', [[(643.0, 240.2), (674.6, 290.9)], [(645.4, 261.0), (655.0, 355.9)]]),
        'Ridge Run': ('blue', [[(559.9, 250.6), (401.8, 349.9)]]),
        'Golden Eagle': ('black', [[(555.7, 230.9), (457.9, 302.6)]]),
        'The Great Wall': ('black', [[(567.5, 231.3), (464.5, 301.3)]]),
        'Sunbowl': ('black', [[(497.0, 283.7), (444.0, 318.0)]]),
        'Crusher': ('black', [[(476.9, 268.0), (442.0, 304.1)]]),
        'Toilet Bowl': ('black', [[(466.6, 262.0), (431.5, 307.9)]]),
        'Essendale': ('black', [[(436.4, 257.0), (407.3, 304.4)]]),
        'Tooth/Tusk': ('expert', [[(417.6, 255.2), (396.3, 302.1)]]),
        'Sweet Sue': ('expert', [[(403.7, 260.8), (379.9, 301.7)]]),
        'Mini-Colorado': ('expert', [[(484.8, 339.5)]]),
        'The Pit': ('black', [[(533.9, 292.2), (494.8, 360.8)]]),
        'Westbank': ('black', [[(555.8, 276.7), (504.2, 377.4)]]),
        'Grouse Gulch': ('black', [[(568.6, 284.8), (535.8, 386.1)]]),
        'Tongue': ('black', [[(596.4, 272.1), (577.7, 370.4)]]),
        'Hanks': ('black', [[(615.5, 277.9), (604.7, 366.3)]]),
        'Showboat': ('black', [[(642.2, 314.9), (617.6, 354.0)]]),
        'Window': ('black', [[(437.9, 378.9), [(438.3, 385), (438.9, 389), (440, 393.5)], (446.5, 408.2)]]),
        'Chute': ('black', [[(669.9, 230.5), (725.6, 339.1)], [(691.2, 290.8), (715.9, 322.7)]]),
        'Poma': ('black', [[(685.7, 307.2), (732.8, 383.2)]]),
        'Face': ('black', [[(689.6, 338.1), (734.0, 405.3)]]),
        'K': ('black', [[(738.1, 302.0), (761.3, 375.8)]]),
        'K2': ('black', [[(753.9, 340.9), (765.2, 367.3)]]),
        'Magnum': ('black', [[(758.7, 316.5), (791.2, 377.8)]]),
        'Gromit': ('expert', [[(768.5, 275.4), (803.0, 352.1)]]),
        'Gunbarrel': ('expert', [[(796.9, 278.3), (830.9, 350.6)]]),
        'Twenty Two': ('expert', [[(826.8, 272.5), (859.0, 344.6)]]),
        'Peashooter': ('expert', [[(838.1, 267.0), (877.1, 336.9)]]),
        'Make My Day': ('expert', [[(851.6, 256.0), (904.8, 330.1)]]),
        'Dirty Harry': ('expert', [[(894.0, 275.0), (933.5, 326.5)]]),
        'Buckshot': ('black', [[(920.5, 274.1), (956.2, 316.6)], [(927.3, 275.9)]]),
        'Winchester': ('black', [[(952.1, 279.1), (978.2, 312.5)]]),
        "Ben's Run": ('blue', [[[(975.6, 277.8), (980.9, 282.5), (984.7, 287.5), (988.3, 292.5), (992.2, 296.5), (995.5,
            301.5)], (999.2, 306.4)]]),
        '"Dude"ney Trail': ('green', [[(402.4, 350.7), (483.4, 408.8)]]),
        'Wild Bill': ('blue', [[(403.5, 473.4)]]),
        'Dawdler 1': ('blue', [[(407.8, 451.9), (402.0, 515.2)]]),
        'Dawdler 2': ('blue', [[(426.9, 465.6), [(422.1, 475.2), (420.9, 482.4), (419.2, 489), (418.3, 495.2), (416.7, 499),
            (415.5, 506.2)]]]),
        'Little Joe': ('blue', [[(395.4, 416.6), (382.3, 480.1)]]),
        'Motherlode': ('blue', [[(383.6, 393.1), (303.5, 507.4)]]),
        'Village Traverse': ('green', [[(432.1, 441.5), (509.2, 538.4)]]),
    },
    'stocks': {
        'Sluice Box': ('blue', [[(367.6, 353.1), (230.0, 468.5)]]),
        'Gambit': ('blue', [[(364.2, 385.5), (333.8, 443.5), (259.9, 501.4)]]),
        'Fools Gold': ('blue', [[(273.5, 462.6), (223.3, 503.0)]]),
        'Lucky Strike': ('blue', [[(279.4, 396.5), (184.5, 474.1)]]),
        'Stagecoach': ('blue', [[(223.5, 400.6), (161.6, 464.1)]]),
        'Whipsaw': ('green', [[(299.6, 355.9), (131.3, 470.0)]]),
        'Finger': ('green', [[(371.7, 339.3), (327.5, 345.2)]]),
        'Hidden Gold': ('black', [[[(308.7, 324.3)]]]),
        'Sweet Louise': ('blue', [[(363.4, 351.4), (291.9, 369.7)], [(288.2, 379.1)]]),
        'Maverick': ('blue', [[(360.1, 330.3), (254.3, 357.6), (200.2, 368.6), (133.1, 397.3)]]),
        'Mine Shaft': ('green', [[(213.2, 377.8), (140.0, 410.8)]]),
        "Greenhorn's Traverse": ('green', [[(258.1, 408.4), (403.0, 523.7)]]),
        "Stock's Traverse": ('green', [[(202.7, 548.3), (399.0, 564.3)]]),
    },
    'tbar': {
        'Spruce Hollow': ('blue', [[(456.5, 467.7)]]),
        'Old Mill': ('blue', [[(534.5, 434.6), (492.4, 488.0), (448.6, 533.2)]]),
        "Adrian's Alley": ('blue', [[(565.7, 419.9), (515.8, 490.3)]]),
        "Kristi's": ('black', [[(582.8, 423.9), (537.0, 481.2)]]),
        'Okanagan Run': ('blue', [[(604.3, 432.1), (555.7, 523.6)]]),
        'Okanagan Park': ('blue', [[((567.1, 489.3), 'black'), ((534.5, 537.2), 'black')]]),
        "Rookie's Trail": ('green', [[(639.6, 413.6), ((739.4, 435.4), (753.6, 476.6))]]),
        'Claim Jumper Terrain Park': ('black', [[(668.7, 434.7), (617.2, 517.0)]]),
        'Prospector Park': ('black', [[(689.2, 441.4), (648.5, 501.1)]]),
        'Wishbone': ('blue', [[(702.4, 456.1), (656.7, 514.0)]]),
        'Chicken Finger': ('green', [[(725.1, 443.9), (714.9, 498.0)]]),
    },
    'carpet': {
        'Easy Rider': ('green', [[(425.2, 591.9), (481.7, 586.2)]]),
        'Little Nuggets': ('blue', [[((441.9, 580.5), 'black')], [((472.4, 577.8), 'black')]]),
    },
    'wildside': {
        'The Cut': ('green', [[(215.2, 341.8), (236.9, 377.9)], [((342.8, 708.8), (346.3, 707.6)), (297.8, 716.9)]]),
        "Grandmother's Trail": ('blue', [[(132.6, 365.3), (114.3, 427.3)], [[(104, 637.9), (106, 642), (107, 648), (111,
            653.5), (115.5, 659), (119, 664.5), (120.8, 670), (120.5, 675.5), (117, 680), (113.5, 683)], (109.6, 693.4)],
            [(164.6, 712.4), ((300.2, 717.8), (346.3, 726.9))]]),
        "Granny's Glades": ('black', [[(100.0, 637.3), [(94.4, 647), (94, 653), (93.3, 660), (93, 667), (93.8, 674), (95,
            681), (97.5, 686), (101, 690)]]]),
        "Hang'em High": ('black', [[(161.7, 622.2), (240.9, 661.2), (323.3, 703.6)]]),
        'Any Which Way Glades': ('black', [[[(144.8, 632.3)]]]),
        'Jackpot': ('black', [[[(166.8, 638.5), (163.4, 644.3), (159.3, 649.4), (156, 654.6), (154.1, 656.7)], (149.2,
            664.2)]]),
        'Wildly Easy': ('blue', [[(172.4, 655.4), (137.2, 689.3)]]),
        'Gun Slinger': ('black', [[(188.4, 655.2), (168.8, 704.8)]]),
        'Shootout': ('black', [[(200.8, 661.2), (203.6, 708.8)]]),
        'Showdown': ('black', [[(242.6, 665.6), (222.8, 709.6)]]),
        "Bob's Run": ('black', [[(258.8, 667.7), (297.7, 710.3)]]),
    },
}

UNNAMED = [
    ((260.5, 368), 'a link from Maverick to Whipsaw, with no name on the map (OpenStreetMap has no run there)'),
]


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
