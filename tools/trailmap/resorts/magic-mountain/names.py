"""Magic Mountain's runs, read on zoomed tiles of its map with the found lines and name tags (lines.py) numbered over it (line_tiles.py),
in units of 3 px of the picture. prepare.py makes each run's line from them (tools/trailmap/join_names.py has a line's parts): a tag is a part too, by
its middle line, so a run is line, tag, line.

READING: area -> {name: (rating, [line, ...])}, the areas being the lifts the runs are reached from. 'expert' is two black diamonds.

Settled on the tiles, by OpenStreetMap's runs (every name of the map is there) and by the older maps on skimap.org:
- A tag with no line lies in the trees: a glade, its line along the tag. With Twilight Zone and Goniff Glade, which have lines, they are the 11 glades
  the resort counts "on map". Magician's, Potter's, Rabbit Run's, Thorner's Corner's and Enchanted Forest's tags point at the line beside them.
- "Lower Magic Carpet" is tagged twice, above and below the turn at the green dot: one run. It begins where the Wand leaves Upper Magic Carpet.
- Black Magic ends and Black Line begins where the Witch comes in. The green line from Hocus Pocus' top to Heart of Magician is the Wand's end: the
  2018 and 2021 maps draw it whole.
- Trick's top and Upper Wizard's end are drawn black, and both tags have a black diamond in a blue square: blue runs, as the snow report has Upper
  Wizard. Green Line's end, below 33rd & 3rd, is drawn blue: one run, by its tag.
- Hocus Pocus has two lines below its tag: the second runs over to Lower Redline.
- Left out: the thin blue line from Heart of Magician across Black Line and Red Line to the Wand. It is new on this map, with no tag, and
  OpenStreetMap's run there has no name.
"""

READING = {
    'summit': {
        'White Out': ('blue', [[(330.1, 150.5), (249.2, 180.2), (206.7, 194.5)]]),
        'Up Your Sleeve': ('blue', [[(121.2, 218.0), (66.8, 266.2), (51.2, 318.7)]]),
        'Medium': ('blue', [[(172.5, 218.5), (147.8, 231.9), (121.6, 266.9)]]),
        'Pixie Dust': ('blue', [[(282.8, 184.4)]]),
        'Trick': ('blue', [[((265.5, 218.1), 'black'), (253.1, 249.3), (256.8, 307.4)]]),
        'Betwixt': ('green', [[[(339, 151.4), (333, 163), (328.4, 173.6), (321, 181.5), (313.2, 190.2)]]]),
        'Upper Magic Carpet': ('green', [[(399.0, 134.1), (396.0, 150.4), (355.1, 171.6), ((192.2, 220.0), (143.5, 282.5))]]),
        'Enchanted Forest': ('green', [[(390.5, 146.5)]]),
        'Séance': ('black', [[(162.8, 246.3)]]),
        'Twilight Zone': ('expert', [[(312.5, 212.2), (321.0, 256.1), (330.8, 296.7)]]),
        'Goniff Glade': ('expert', [[(400.0, 234.6), (371.0, 269.5), (333.4, 322.2)]]),
        'Witch': ('expert', [[(402.8, 186.9), (435.0, 222.8), (471.9, 232.6)]]),
        'Voodoo': ('expert', [[(454.8, 278.6)]]),
        'Red Line': ('expert', [[(474.5, 263.9), (505.8, 318.0), (533.9, 380.2)]]),
        'Pitch Black': ('expert', [[[(428.4, 146.4), (429.8, 149)], (444.9, 173.9), (471.5, 216.1)]]),
        'Black Magic': ('expert', [[(445.4, 155.1), (468.9, 191.0), ((484.4, 223.0), (489, 237))]]),
        'Black Line': ('expert', [[((511.3, 271.1), (489, 237)), (558.0, 320.5), (589.5, 384.4)]]),
        'Upper Wizard': ('blue', [[(437.8, 141.5), (501.8, 163.6), (653.5, 196.8), ((780.7, 256.9), 'black')]]),
        'Magician': ('expert', [[(577.8, 214.7)]]),
        'Broomstick': ('black', [[(629.8, 207.6), (593.5, 225.9), (534.7, 245.2)]]),
        'Heart of Magician': ('black', [[(572.5, 275.1), (622.8, 322.8), (673.8, 373.9)]]),
        'Link': ('blue', [[(586.2, 338.5), (609.9, 339.5), (634.8, 341.5)]]),
        'Bailout': ('blue', [[[(710, 327), (705, 329.5)], (687.0, 340.0), [(669.5, 350.8), (667.4, 352.6)]]]),
        'Lower Magician': ('green', [[(683.6, 431.7), (706.4, 477.5), (719.7, 511.8)]]),
        'The Hallows': ('black', [[(711.1, 408.4)]]),
        'Talisman': ('black', [[(742.9, 277.4), (729.3, 302.9), (763.8, 407.6)]]),
        'The Wardrobe': ('expert', [[(788.0, 359.0)]]),
        'Sorcerer': ('black', [[(821.5, 325.2), (869.4, 391.3), (871.6, 441.2)]]),
        'Slide of Hans': ('expert', [[(817.2, 240.7), (850.7, 279.4), [(857, 310), (858, 312)]]]),
        'Potter': ('black', [[(952.9, 379.1)]]),
        'Lower Wizard': ('blue', [[(895.8, 320.8), (909.6, 426.6), (790.3, 492.5)]]),
    },
    'green': {
        'Lower Magic Carpet': ('green', [[((134.1, 287.9), (143.5, 282.5)), (105.2, 314.5), (76.1, 344.0), [(74, 351.5), (74.5, 354.5)],
            (238.9, 389.9), (337.8, 537.9), (453.8, 566.8)]]),
        'White Kitten': ('blue', [[(108.5, 339.0)]]),
        'White Tiger': ('expert', [[(183.5, 345.7)]]),
        'Green Line': ('expert', [[(186.5, 322.3), (216.8, 341.8), (244.2, 366.8), ((279.7, 401.9), 'blue')]]),
        'Warlock': ('expert', [[(240.2, 343.4)]]),
        '33rd & 3rd': ('green', [[[(226, 377.6), (229, 377.8)], (255.0, 381.8), (283.8, 388.4)]]),
        'Vertigo': ('blue', [[(174.0, 397.4), (209.4, 447.6), (230.2, 462.8)]]),
        'Disappearing Act': ('black', [[(276.2, 463.8)]]),
        'Mystery': ('blue', [[(286.2, 377.4), (312.7, 419.8), (351.8, 490.8)]]),
        "Thorner's Corner": ('blue', [[(367.8, 490.2)]]),
        'Phoenix': ('blue', [[(381.8, 488.9), (410.3, 505.4), (445.4, 521.5), (476.2, 533.8)]]),
        'Wand': ('green', [[(141.0, 293.0), [(145.5, 297), (152, 297.7)], (230.9, 326.4), (322.0, 353.1), (471.2, 409.4), (644.7, 420.9)]]),
        'Kinderspiel': ('green', [[(383.9, 386.6), (388.2, 418.6), (402.0, 510.1)]]),
        'Show-Off': ('blue', [[(432.6, 433.9), (455.6, 487.9), (501.3, 532.6)]]),
        'Carumba': ('blue', [[(507.9, 438.6), (541.2, 469.0), (568.3, 484.7)]]),
        "Trudy's Run": ('green', [[(582.4, 434.1), (597.0, 462.5), (611.2, 491.3)]]),
        'Lower Redline': ('green', [[(573.2, 456.7), (600.5, 502.1), (633.3, 555.4)]]),
        'Hocus Pocus': ('green', [[[(621, 430), (623.5, 433)], (637.9, 455.7), (687.5, 542.9)], [(636.8, 499.5)]]),
    },
    'learning': {
        'Abracadabra': ('green', [[(661.2, 507.9), (679.5, 544.9), [(690, 565), (691.6, 567.6)]]]),
        'Little Dipper': ('green', [[[(810.6, 517), (808, 520)], (792.3, 541.0), [(776.5, 562), (774.4, 564.6)]]]),
        'Rabbit Run': ('green', [[(823.8, 548.6)]]),
    },
}
GLADES = {'Pixie Dust', 'Séance', 'Twilight Zone', 'Goniff Glade', 'Voodoo', 'The Hallows', 'The Wardrobe', 'White Kitten', 'White Tiger', 'Warlock',
          'Disappearing Act'}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
