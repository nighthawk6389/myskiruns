"""Donner Ski Ranch's runs by their numbers in its map's key, read on zoomed tiles with the PDF's lines numbered over them
(tools/trailmap/line_tiles.py), in points of the page. prepare.py makes each run's line from them (tools/trailmap/join_names.py has a line's
parts) and checks them against the page: the key's names, the numbers on the lines and the numbers' colours.

READING: number -> (name, rating, [line, ...]). A name is the key's, but for its "Santuary", a plain misprint. A rating is the printed
symbol's on the map: a green circle, a blue square or a black diamond. The key's text has another colour for three runs (KEY_COLOUR).

Settled on the tiles, by OpenStreetMap's network (tools/trailmap/osm_check.py topo), which has every run but Palisades, Sand Pit Road and Boomerang:
- One line carries two numbers, cut where the second begins: Lakeview and Crossunder at Starliner's foot, Starliner and Starr's Route where
  Starliner leaves for Lakeview, Powder Puff and Carter's Corner at Sand Pit Road, Baron's Run and Sand Pit Road at North Trail's foot, Lower
  Sand Pit Road and Sanctuary at Lift Off's foot, by the way to Skyline.
- Castle Peak is a black diamond down to Primrose Lane and a blue square from there to Chair 3: one number in the key, black there: black.
- Hut Run goes on where Mertyl's Cutoff joins it. Split Rock leaves Spring Board, Cat Tracks leaves Split Rock.
- Left out: the short green line from Powder Puff across to Baron's Run has no number, nor a name in OpenStreetMap.
"""

MISPRINT = {29: 'Santuary'}  # as the key has it
KEY_COLOUR = {25: 'blue', 36: 'black', 40: 'black'}  # Snow Catch is a green circle on the map, Hut Run and Trail Blazer blue squares

READING = {
    1: ('Turn Roger', 'blue', [[(359.9, 121.7)]]),
    2: ('St. Pauli', 'blue', [[(364.2, 127.1)]]),
    3: ("Duck's Quack", 'blue', [[(365.8, 131.4)]]),
    4: ('South Bowl', 'blue', [[(374.9, 137.7)]]),
    5: ('South Bowl Road', 'green', [[(262.0, 189.3)]]),
    6: ('Palisades', 'black', [[(310.8, 174.4)]]),
    7: ('Easyrider', 'green', [[(195.4, 253.7)]]),
    8: ('Corral', 'green', [[(214.8, 256.1)]]),
    9: ('The Face', 'black', [[(307.5, 213.2)]]),
    10: ("Phil's Run", 'black', [[(338.3, 244.2)]]),
    11: ('Levi Run', 'blue', [[(253.7, 276.9)]]),
    12: ('Side Saddle', 'blue', [[(255.6, 306.9)]]),
    13: ("Buck's Cutoff", 'black', [[(342.4, 255.4)]]),
    14: ('Wooly Noses', 'black', [[(349.1, 269.2)]]),
    15: ('North Trail', 'blue', [[(358.9, 314.3)]]),
    16: ('Molly Hogan', 'black', [[(350.4, 283.3)]]),
    17: ('Sand Pit Road', 'green', [[((230.7, 367.0), (265.9, 364.8))]]),
    18: ('Not So Private Road', 'green', [[(171.9, 353.3)]]),
    19: ('Easy Street', 'green', [[(202.6, 231.2)]]),
    20: ('Cowboy', 'green', [[(190.5, 242.3)]]),
    21: ("Carter's Corner", 'green', [[((196.8, 323.8), (210.6, 339.0))]]),
    22: ('Lower Sand Pit Road', 'green', [[((256.7, 408.7), (390.7, 428.2))]]),
    23: ('Powder Puff', 'green', [[((279.6, 328.7), (210.6, 339.0))]]),
    24: ("Baron's Run", 'green', [[(330.3, 268.0), ((316.8, 328.3), (265.9, 364.8))]]),
    25: ('Snow Catch', 'green', [[(382.4, 139.2)]]),
    26: ('Cross Over', 'blue', [[(215.6, 260.8)]]),
    27: ('Lytton', 'blue', [[(532.1, 434.9)]]),
    28: ('Sun Slide', 'blue', [[(524.0, 449.0)]]),
    29: ('Sanctuary', 'green', [[((436.6, 404.7), (390.7, 428.2))]]),
    30: ('Split Rock', 'blue', [[(417.8, 390.4)]]),
    31: ('Spring Board', 'blue', [[(396.8, 318.0)]]),
    32: ('Vanishing Point', 'black', [[(415.6, 287.8)]]),
    33: ('Half Pipe', 'black', [[(461.2, 307.7)]]),
    34: ('Side Winder', 'black', [[(454.9, 251.6)]]),
    35: ('Primrose Lane', 'green', [[(464.0, 208.3), ((507.9, 346.7), (500.7, 302.5))]]),
    36: ('Hut Run', 'blue', [[(447.6, 177.1), (564.9, 207.2)]]),
    37: ('Lift Off', 'black', [[(367.5, 392.8)]]),
    38: ('Castle Peak', 'black', [[(423.6, 190.1), ((546.5, 230.9), 'blue')]]),
    39: ("Mertyl's Cutoff", 'black', [[(457.7, 159.3)]]),
    40: ('Trail Blazer', 'blue', [[(545.6, 189.0)]]),
    41: ("Lyla's Run", 'blue', [[(530.3, 169.9)]]),
    42: ('Lakeview', 'green', [[((449.0, 132.5), (501.9, 148.7))]]),
    43: ('Crossunder', 'green', [[((558.1, 170.5), (501.9, 148.7))]]),
    44: ('Race Course', 'blue', [[(489.1, 151.5)]]),
    45: ('Skyline', 'green', [[(446.8, 475.7)]]),
    46: ('German Ridge', 'blue', [[(516.1, 107.7)]]),
    47: ('The Gully', 'black', [[(448.8, 122.6)]]),
    48: ('Powder & Bumps', 'black', [[(474.2, 119.2)]]),
    49: ('Cat Tracks', 'blue', [[(403.9, 400.5)]]),
    50: ('Starliner', 'black', [[((483.4, 107.3), (501.1, 115.6)), (502.7, 132.0)]]),
    51: ("Starr's Route", 'black', [[((558.4, 151.7), (501.1, 115.6))]]),
    52: ('Boomerang', 'blue', [[(465.2, 443.6)]]),
}
FRONT = range(1, 27)  # the key's FRONT SIDE; the rest is its BACK SIDE


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
