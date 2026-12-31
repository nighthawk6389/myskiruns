"""Granite Peak's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per lift, as the mountain report groups its trails (those of Santa and the two carpets with Blitzen's), NAME: (rating,
[line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a diamond, expert two diamonds.

Settled on the tiles, by the resort's own 2021, 2023 and 2024 maps on skimap.org and by its interactive map:
- Wedge Woods turns green where it crosses Whitetail and has a green circle there with no name. The 2021 map draws it as one
  stroke that changes its colour: one run, rated by the square at its name, as the mountain report has it.
- The terrain parks have a pill (S, M/L) and no difficulty, in the report and on the interactive map too: The Grom Park, Sky High
  and Aspen, blue as the other maps' parks (docs/trail-map-playbook.md). Upper Dusky is a black diamond here, a park in the report.
- The three runs with the Fun Slope's shield have no difficulty either: Timber Pass is blue in the report; Gem Stone and Red
  Quartz, terrain parks there, are blue in OpenStreetMap.
- Upper Dusky's and Enchanted Forest's lines are drawn on under their names.
- The glades have brown names and a sign: a marker at the diamond beside each name.
"""

READING = {
    'cupid': {
        'Overlook': ('black', [[(826.1, 353.4), (689.4, 319.0)]]),
        'Shadowridge': ('black', [[(628.7, 339.4), (463.8, 472.1)]]),
        'Idle Wild': ('black', [[(686.5, 348.4), (595.9, 498.1)]]),
        'Mission Ridge': ('black', [[(807.1, 375.9), (664.5, 515.3), (409.4, 667.0)]]),
        'White Wolf': ('black', [[(883.5, 379.8), (736.2, 537.0), (595.9, 601.8), (390.4, 726.6)]]),
        'Rendezvous': ('black', [[(964.3, 345.0), (1077.5, 408.2)]]),
        'Sidewinder': ('blue', [[(447.8, 553.4), (223.1, 709.2)]]),
        'Wildwood': ('blue', [[(468.4, 569.9), (307.5, 660.6)]]),
        'Wedge Woods': ('blue', [[(644.1, 563.9), (673.9, 712.9), ((714.5, 822.0), 'green')]]),
        'Stonebridge': ('blue', [[(610.4, 695.1), (367.5, 777.6)]]),
        'Eastern Escape': ('green', [[(298.4, 884.5), (518.1, 925.6)]]),
        "Berg's Boundary": ('black', [[[(519.5, 382.3)]]]),
        "Prange's Glade": ('black', [[[(726.1, 384.4)]]]),
        'Robin Hood': ('black', [[[(564.3, 539.7)]]]),
        'Sherwood': ('black', [[[(582.8, 577.1)]]]),
    },
    'blitzen': {
        "Charlotte's Chute": ('expert', [[[(1049.9, 334.4)]]]),
        "Caroline's Couloir": ('expert', [[[(1081.7, 354.3)]]]),
        'Mamma Mie': ('expert', [[[(1117.5, 371.3)]]]),
        'Carver': ('expert', [[(946.5, 419.8), (821.7, 568.5)]]),
        'Superstition': ('expert', [[(1018.5, 418.5), (964.1, 539.4)]]),
        'High Traverse': ('black', [[(1086.3, 447.9), (984.8, 539.3)]]),
        'Woodspur': ('black', [[(1102.4, 456.7), (1041.8, 581.0)]]),
        "Carmie's Couloir": ('black', [[(1166.8, 431.5), (1074.2, 619.3)]]),
        'Sundance': ('black', [[(1275.8, 420.3), (1164.1, 606.2)]]),
        'Slalom': ('black', [[(1321.3, 425.1), (1256.1, 593.9)]]),
        'Cottonwood': ('blue', [[(894.3, 599.9), (736.6, 622.8)]]),
        'Meadow Ridge': ('blue', [[(837.5, 659.8), (697.9, 686.5)]]),
        'Whitetail': ('green', [[(798.1, 705.8), (614.5, 874.7)]]),
        'Adios': ('green', [[(616.9, 912.7), (691.4, 959.8)]]),
        'Snowflake': ('green', [[(859.0, 706.1), (750.4, 869.3)]]),
        'Mystery': ('green', [[(957.3, 707.3), (796.0, 941.0)]]),
        'The Grom Park': ('blue', [[((1004.8, 675.4), 'orange'), ((977.3, 725.5), 'orange'), ((854.3, 917.6), 'orange')]]),
        'Enchanted Forest': ('green', [[(944.4, 875.8)]]),
        'Meadows': ('green', [[(1086.6, 701.2), (964.3, 946.0)]]),
        'Hot Cocoa': ('green', [[(1135.7, 723.1), (1031.6, 955.7)]]),
    },
    'comet': {
        'Summit Trail': ('black', [[(1662.5, 294.8), (1333.8, 334.1)]]),
        'Rock Pile Woods': ('expert', [[[(1385.8, 409.1)]]]),
        'Elk Run': ('black', [[(1563.0, 336.8), (1338.1, 591.4)]]),
        'Exhibition': ('black', [[(1632.7, 365.6), (1367.3, 678.2)]]),
        'Sky High': ('blue', [[((1660.4, 431.9), 'orange'), ((1535.3, 610.7), 'orange')]]),
        'Aspen': ('blue', [[((1438.0, 699.1), 'orange'), ((1354.8, 783.1), 'orange'), ((1193.6, 926.3), 'orange')]]),
        'Upper Dusky': ('black', [[(1630.3, 530.2)]]),
        'Lower Dusky': ('green', [[(1480.9, 752.9), (1245.6, 962.4)]]),
        'Black Bear': ('black', [[(1725.7, 402.0), (1629.2, 615.6)]]),
        'Birch': ('blue', [[(1800.4, 362.6), (1733.4, 587.5)]]),
        'Miracle': ('blue', [[(1842.7, 328.3), (1776.7, 635.0)]]),
        "Hawk's Ridge": ('blue', [[(1919.3, 362.2)]]),
    },
    'dasher': {
        'Top Notch': ('blue', [[(2159.7, 269.7), (1959.6, 403.3)]]),
        'White Lightning': ('blue', [[(1934.4, 451.3), (1959.4, 566.8)]]),
        'Timber Wolf': ('blue', [[(2022.7, 410.3), (2055.0, 515.5), (2120.4, 629.0)]]),
        'Sweet Return': ('blue', [[(2111.6, 512.5), (1917.1, 615.0)]]),
        'Snowshoe': ('blue', [[(1908.6, 554.8)]]),
        'Sunset': ('blue', [[(1999.0, 632.4), (2226.0, 805.5), (2405.0, 979.9)]]),
        'Panorama': ('black', [[(2087.0, 354.4), (2152.5, 439.3)]]),
        'Legends': ('black', [[(2211.1, 294.2), (2199.6, 428.5)]]),
        'Coyote Gulch': ('black', [[(2248.4, 436.7)]]),
        'Main Event': ('black', [[(2277.4, 292.2), (2316.8, 557.1), (2403.4, 880.1)]]),
        'Infinity': ('black', [[(2348.3, 351.4), (2431.2, 587.4)]]),
        'Bobcat': ('black', [[(2364.7, 322.0)]]),
        'Western Frontier': ('black', [[(2425.2, 326.2), (2541.4, 663.4)]]),
        'Silver Birch': ('blue', [[(2406.5, 774.8), (2523.0, 937.9)]]),
        'Gem Stone': ('blue', [[((2202.4, 512.6), 'teal'), ((2265.4, 686.0), 'teal')]]),
        'Red Quartz': ('blue', [[((2253.5, 580.9), 'teal'), ((2313.1, 724.3), 'teal')]]),
        'Timber Pass': ('blue', [[((2301.4, 793.5), 'teal'), ((2332.3, 899.0), 'teal')]]),
        'Kingdom': ('black', [[[(2300.9, 608.4)]]]),
        'Beyond': ('black', [[[(2387.4, 588.4)]]]),
        'Westwood': ('black', [[[(2500.8, 587.4)]]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list)
