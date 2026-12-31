"""Alyeska's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per part of the mountain, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a
diamond, expert two diamonds.

Settled on the tiles, and by OpenStreetMap (osm_check.py topo):
- Every line lies whole under its name. Where one line carries several names it is cut at the fork or the foot of another run beside the
  next name's symbol (lines.CUTS).
- Eagle Rock has no symbol. Three black lines leave South Face for the name, the lowest running into Alpine: they are its lines, black, as
  OpenStreetMap's run of that name from South Face to Alpine.
- Runway's line ends under its last letter and goes on as a dash; Jettway begins at the arrow below. The blue link from Hammel Highway to
  that dash has no name, on the map or in OpenStreetMap.
- Chair 3 Road's outline begins at the top of the beginners' runs, where Perseverance leaves it: its first bend is read by points, and so are
  Sourdough's two ends, where its outline tapers into the Von Imhofs'.
- Ski Back Trail's line is drawn green, but its symbol and letters are blue: blue.
- The names printed letter by letter have no spaces in the PDF: they are spaced as the letters stand (Spoon Line, Dogleg, Ski Back Trail).
- The terrain parks are orange pills with no difficulty: blue, as the other maps' parks (docs/trail-map-playbook.md), a marker on the name.
- No runs, for they have neither symbol nor line: Glacier Bowl, Tea Cup Bowl, Picnic Rock, Max's Southwest Face, Virgin Creek, Winner Creek; and
  Shadows and Last Chance Cliffs, in the hatching of the permanently closed areas. A fourth pill, below Bear Cub Quad's top, has no name.
"""

READING = {
    'north-face': {
        "Rueben's Shoulder": ('expert', [[[(119.9, 274.9)]]]),
        'Money 2': ('expert', [[(198.8, 239.8)]]),
        'Money 1': ('expert', [[(214.9, 249.8)]]),
        "Zug's Slide": ('expert', [[[(227.1, 267.6)]]]),
        "New Year's Chute": ('expert', [[(258.8, 327.5)]]),
        'Christmas Chute': ('expert', [[(329.3, 308.9)]]),
        'Chump Change': ('expert', [[[(155.8, 331.5)]]]),
        'Facet': ('expert', [[[(281.4, 369.8)]]]),
        'Knuckles': ('expert', [[[(336.5, 335.5)]]]),
        "Chuck's Traverse": ('expert', [[(395.1, 324.4)]]),
        'Ragdoll': ('expert', [[(401.4, 290.2)]]),
        "Wyatt's Burp": ('expert', [[(407.0, 354.6)]]),
        'Pandora': ('expert', [[(439.1, 336.2)]]),
        'Tram Pocket': ('expert', [[[(463.8, 326.4)]]]),
        'Banjo': ('expert', [[[(484.6, 378.4)]]]),
        "Lolo's": ('expert', [[[(502.6, 389.6)]]]),
        'Chili Dog': ('black', [[[(445.1, 385.5)]]]),
        'Ballroom': ('black', [[[(385.2, 411.0)]]]),
        'Big Doo Doo': ('expert', [[[(301.0, 428.4)]]]),
        'Blue Lagoon': ('black', [[[(171.8, 428.7)]]]),
        'Voluptuous Rolls': ('black', [[[(155.7, 478.5)]]]),
        'Barnyard': ('black', [[[(156.5, 511.1)]]]),
        'Tiger Trap': ('black', [[[(256.0, 512.0)]]]),
        'Big Dipper': ('black', [[[(371.2, 509.0)]]]),
        'Autobahn': ('black', [[(169.4, 551.5)]]),
        'Short Cut': ('black', [[(212.8, 569.5)]]),
        'Gun Barrel': ('black', [[(305.6, 513.7)]]),
        "Jay's Way": ('black', [[(345.8, 489.8)]]),
        "Jim's Branch": ('black', [[(311.6, 613.9)]]),
        'Little Dipper': ('black', [[(366.6, 564.9)]]),
        'Home Stretch': ('black', [[(351.2, 684.6)]]),
        'West Line': ('expert', [[(454.8, 478.0)]]),
        'Spider Bite': ('expert', [[(490.0, 472.7)]]),
        'North Star': ('expert', [[(462.2, 556.2)]]),
        'Northwest Passage': ('expert', [[[(457.2, 630.4)]]]),
    },
    'headwall': {
        'Alyeska Chute': ('expert', [[(523.9, 139.8)]]),
        'High Sun Spots': ('expert', [[[(555.5, 118.2)]]]),
        'Low Sun Spots': ('expert', [[[(582.2, 163.7)]]]),
        'Slow Boy 1': ('expert', [[(629.4, 159.5)]]),
        'Slow Boy 2': ('expert', [[(652.6, 154.4)]]),
        'Fast Boy': ('expert', [[(669.0, 159.5)]]),
        'Wedge': ('expert', [[[(683.5, 178.7)]]]),
        'Saddle': ('expert', [[(775.6, 200.2)]]),
        'High Silver': ('expert', [[[(529.3, 186.1)]]]),
        'Center Ridge': ('black', [[(532.2, 211.5)]]),
        'High Traverse': ('black', [[(742.1, 244.3)]]),
        'Low Shadows': ('expert', [[[(811.8, 273.5)]]]),
    },
    'upper-bowl': {
        'Trapline': ('blue', [[(455.4, 284.1)]]),
        'Mighty Mite': ('blue', [[(427.2, 281.1)]]),
        "Gail's Gully": ('black', [[(485.4, 272.6)]]),
        'Prospector': ('black', [[(518.6, 268.1)]]),
        'Chilkoot Knoll': ('black', [[[(473.9, 219.1)]]]),
        'Chilkoot Ridge': ('black', [[(555.4, 283.0)]]),
        'Silvertip': ('blue', [[(546.5, 252.0)]]),
        'Citation': ('black', [[(627.2, 268.9)]]),
        'Peel Off': ('black', [[(672.4, 264.3)]]),
        'Silvertip Face': ('blue', [[(726.7, 324.9)]]),
        'White Friday': ('black', [[(659.6, 311.9)]]),
        'Black Friday': ('black', [[(675.9, 311.9)]]),
        'Surprise Gully': ('black', [[[(707.9, 268.2)]]]),
        'Ptarmigan Gully': ('black', [[(793.1, 327.8)]]),
        "Wick's Knoll": ('blue', [[[(586.5, 305.7)]]]),
        'Main Street': ('blue', [[(548.9, 305.2)]]),
        'Champagne': ('blue', [[(629.9, 347.1)]]),
        'Weir': ('blue', [[(698.6, 355.9)]]),
        'Runway': ('blue', [[(727.7, 377.5), [(725.7, 403.1), (721.0, 407.0)]]]),
        'Ego Flats': ('blue', [[(774.4, 391.3)]]),
        'South Face': ('black', [[(590.2, 355.6)]]),
        'Eagle Rock': ('black', [[(567.9, 339.2)], [(582.3, 348.9)], [(616.1, 363.5)]]),
        'Alpine': ('blue', [[(659.1, 374.0)]]),
        'Hammel Highway': ('blue', [[(689.2, 405.1)]]),
        'Jettway': ('blue', [[(710.9, 436.7)]]),
        'South Edge': ('blue', [[(579.9, 363.1)]]),
        'Mambo': ('blue', [[(600.4, 390.6)]]),
        'Denali': ('blue', [[(685.4, 450.2)]]),
        'Dogleg': ('blue', [[(612.6, 439.1)]]),
        'Brown Shorts': ('expert', [[(593.1, 418.1)]]),
        'Spoon Line': ('blue', [[(535.0, 442.3)]]),
        'Bear Trap': ('expert', [[(620.4, 485.0)]]),
        'Gear Jammer': ('expert', [[(647.0, 485.7)]]),
    },
    'race-trail': {
        "Don's Run": ('black', [[(720.7, 496.8)]]),
        'Slot': ('black', [[(758.0, 508.2)]]),
        'Steilhang': ('black', [[(726.3, 540.3)]]),
        'Upper Von Imhof': ('blue', [[(672.2, 520.8)]]),
        'Lower Von Imhof': ('blue', [[(796.9, 595.1)]]),
        'Sourdough': ('blue', [[[(625.8, 551.8), (621.5, 554.2), (618.5, 557.2)], ((691.9, 588.2), (768.8, 605.8)),
                                [(767.3, 608.9), (764.2, 612.1), (759.6, 615.0), (754.5, 617.2)]]]),
        'Upper Race Trail': ('blue', [[(782.7, 553.8)]]),
        'Lower Race Trail': ('blue', [[(846.3, 663.3)]]),
        'Klondike Cut-Off': ('blue', [[(890.9, 645.3)]]),
    },
    'lower-bowl': {
        'Corkscrew': ('blue', [[(852.4, 409.1)]]),
        'Waterfall': ('black', [[(857.0, 474.2)]]),
        'Switchback': ('blue', [[(919.4, 486.5)]]),
        'Klondike': ('blue', [[(931.3, 605.7)]]),
        'Tanaka Cat Road': ('blue', [[(1161.1, 598.1)]]),
        'Cabbage Patch': ('blue', [[[(924.6, 579.9)]]]),
        'International': ('black', [[[(935.8, 492.8)]]]),
        "Marshall's Meadows": ('expert', [[[(912.6, 401.1)]]]),
        'Hourglass': ('expert', [[[(974.4, 442.5)]]]),
        "Max's Chute": ('expert', [[[(975.6, 255.7)]]]),
        "Max's Traverse": ('expert', [[(995.8, 348.8)]]),
        'The Fan': ('expert', [[[(958.0, 363.2)]]]),
        'Far Meadows': ('expert', [[[(1103.6, 455.7)]]]),
        "Pad's Pitch": ('expert', [[[(1122.8, 517.0)]]]),
        'Tanaka Express': ('expert', [[[(1088.2, 559.7)]]]),
        'Tanaka Hill': ('black', [[(1025.8, 665.5)]]),
    },
    'bear-cub': {
        'Blueberry Hill': ('green', [[(534.2, 674.0)]]),
        'Chair 3 Road': ('green', [[[(687.4, 633.1), (684.1, 637.0), (680.8, 642.2)], (773.7, 690.5)]]),
        'Perseverance': ('green', [[(681.8, 702.8)]]),
        'Christmas': ('green', [[(740.7, 721.3)]]),
        'Cheechako': ('blue', [[(707.6, 670.5)]]),
        'Confidence': ('blue', [[(732.3, 669.8)]]),
        'Lower Confidence': ('blue', [[(736.6, 708.2)]]),
        'Rollover': ('blue', [[(770.1, 671.1)]]),
        'Gummy Worm': ('green', [[(776.0, 680.3)]]),
        'Sitzmark Run': ('green', [[(789.7, 709.3)]]),
        'Ski Back Trail': ('blue', [[((615.6, 732.9), 'green')]]),
        'The Refinery Terrain Park': ('blue', [[[(432.7, 693.0)]]]),
        'North Slope Terrain Park': ('blue', [[[(481.5, 707.5)]]]),
        'Pump Station 3 Terrain Park': ('blue', [[[(656.5, 672.0)]]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
