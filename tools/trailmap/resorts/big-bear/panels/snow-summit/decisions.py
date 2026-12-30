"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/big-bear/snow-summit/map.png).

The crops: zoomed grid crops of the print with the pieces and the interactive map's symbols drawn on (grid_crop.py
--pieces --names --symbols), and the interactive map's lines over the print (its groups name each run's line, drawn
up to 40 px off the print's). The crops are of the 2025-26 image, the points moved onto the 2026 one (2400x1790) by
tools/trailmap/editions_diff.py's affine.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # audit: Miracle Mile's lower line above Lower's first square (where Upper's line ends after the gap under its diamond) is Upper's
    ((1017, 998), 'Miracle Mile (Upper)'),
    # the west side (crops c1.png, c7down.png, cc/crop_50_780.png, cc/crop_50_1200.png): Timber Ridge's blue line
    # in two parts either side of its upper label (the interactive map's Upper and Lower: one line, one square, the
    # name printed twice); 7 Down's line is the green one from its upper label to its lower one (its squares blue);
    # Perfect Pitches' blue line from the top square past its three squares, and its foot below its lower label;
    # Pipe Dream's under its label; Jo's from its label to lift 10's foot; Log Chute (Upper)'s end below its second
    # square (Lower's diamond is just below it)
    ((544, 497), 'Timber Ridge'),
    ((222, 933), 'Timber Ridge'),
    ((325, 854), '7 Down'),
    ((355, 1013), 'Perfect Pitches'),
    ((231, 1489), 'Perfect Pitches'),
    ((372, 1307), 'Pipe Dream'),
    ((393, 1411), "Jo's"),
    ((493, 745), 'Log Chute (Upper)'),
    # the chutes (cc/crop_480_850.png): Tommi's line below its label (the interactive map's), Log Chute (Lower)'s
    # the long one beside it
    ((525, 1245), "Tommi's"),
    # the middle (cc/crop_750_330.png, cc/crop_850_800.png, cc4): Dicky's line below its label; Miracle Mile (Lower)
    # from its first square down; Summit Run (Upper)'s line round east past its third circle and back to the
    # junction where Summit Run (Lower) and Summit Connection start; Summit Run (Lower) down to the base
    ((845, 691), "Dicky's"),
    ((947, 1208), 'Miracle Mile (Lower)'),
    ((1295, 851), 'Summit Run (Upper)'),
    ((1027, 1109), 'Summit Run (Lower)'),
    ((1094, 1433), 'Summit Run (Lower)'),
    ((1314, 669), 'Ego Trip'),
    # the east side (cc/crop_1250_300.png, cc2, cc3, cc5): Westridge Park's line from the summit (below East Why's
    # first square, where East Why's own line leaves it) round to the Westridge Park label and on down to the
    # Summit lift's foot; ZZYZX Park's under its label; Mainstream's below its label; Cruiser's from its circle under
    # its label and on to lift 9's foot; Skyline Creek's two parts; Sundown's; Last Chance's lower part
    ((1532, 486), 'Westridge Park'),
    ((1734, 1026), 'Westridge Park'),
    ((1593, 718), 'ZZYZX Park'),
    ((1952, 732), 'Mainstream'),
    ((1837, 512), 'Cruiser'),
    ((1962, 682), 'Cruiser'),
    ((2012, 786), 'Cruiser'),
    ((2127, 584), 'Skyline Creek'),
    ((2216, 803), 'Skyline Creek'),
    ((2142, 778), 'Sundown'),
    ((2062, 871), 'Last Chance'),
    # the 2026 image: Side Chute's line below the lift that crosses it (sc.png)
    ((665, 1147), 'Side Chute'),
]
UNNAMED = [
    # the black mask's leftovers (cc/crop_480_850.png, pieces_view_c.png): a column of trees in the strip east of
    # Side Chute, one beside Tommi's label, and the lift 6 hut's icon
    # (the 2026 image, sc.png) streaks in the triangle of trees west of Tommi's
    ((442, 1072), "trees west of Tommi's"),
    ((449, 1030), "trees west of Tommi's"),
    ((455, 1062), "trees west of Tommi's"),
    ((527, 1015), "trees beside Tommi's label"),
    ((778, 653), "lift 6's hut icon"),
    ((772, 653), "lift 6's hut icon"),
]
CUTS = [
    # the line from East Why's first square: East Why's own line leaves it at its second square, Westridge Park
    # goes on east (cc5/crop_1300_290.png)
    ((1487, 466), (1442, 438)),
    # Miracle Mile's lower line: Upper's to Lower's first square, Lower's from it
    ((947, 1208), (979, 1077)),
]
TRACED = [
    # Side Chute's line above the lift that crosses it, too short a piece for the mask (sc.png)
    ('Side Chute', [(656, 1047), (657, 1070), (660, 1097), (661, 1104)]),
    # Comeback Trail: its square, the short blue line and on along its name to the square by the junction (b1.png)
    ('Comeback Trail', [(754, 396), (767, 393), (787, 395), (817, 400), (853, 408), (889, 416)]),
    # Log Road from its square along its name to its line, and Six Road along its name to its line (b1.png, b2.png)
    ('Log Road', [(906, 424), (877, 437), (840, 456), (802, 474), (796, 476)]),
    ('Six Road', [(836, 856), (859, 870), (880, 884), (886, 889)]),
    # Cruiser's foot, which comes out from behind lift 9's circle (stub.png)
    ('Cruiser', [(2080, 835), (2100, 847), (2121, 859), (2135, 866)]),
    # Off Chute's foot: the short black line at its label's end, under the mask's 60 px (c1.png)
    ('Off Chute', [(681, 758), (697, 763), (713, 770), (722, 775)]),
]
