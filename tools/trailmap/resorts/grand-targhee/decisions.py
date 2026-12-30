"""Naming decisions settled on crops, keyed by points in map px (work/grand-targhee/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py grand-targhee add` records new ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # crop_3000_1400.png: Rendezvous' and Jack Straw's lines break for Goat Path's, which crosses over them, and go on
    # down to Ermine
    ((3419, 1778), 'Rendezvous'),
    ((3475, 1725), 'Jack Straw'),
    # crop_1000_1550.png: the green line with a circle from the Shoshone lift's top to the North Pole park's orange
    # band (the 2025 edition draws it, circle and all, into the band)
    ((1282, 1633), 'North Pole Terrain Park'),
    ((1260, 1832), 'Alley Oop Alley'),
    ((1072, 1954), 'Little Beaver Traverse'),
    # v2.png: the line on past the end of its name (Happy Hunting Grounds, Chief Joseph Traverse), the one through
    # Powwow's square
    ((2500, 910), 'Happy Hunting Grounds'),
    ((1485, 1048), 'Chief Joseph Traverse'),
    ((3002, 1632), 'Powwow'),
    # crop_2550_700.png: the black line below Bobcat's name, passing Middle Earth's (a name with no line)
    ((3040, 1080), 'Bobcat'),
    # v2.png: the dashed traverses, drawn in several strokes, either side of their names
    ((1964, 1811), 'Powder Reserve Traverse'),
    ((1866, 1910), 'Powder Reserve Traverse'),
    ((1764, 1979), 'Powder Reserve Traverse'),
    ((2770, 1594), 'Powder Reserve Traverse'),
    ((2741, 1597), 'Powder Reserve Traverse'),
    ((2501, 1610), 'Powder Reserve Traverse'),
    ((2025, 1693), 'Teton Vista Traverse'),
    ((1869, 1821), 'Teton Vista Traverse'),
    ((1755, 1965), 'Teton Vista Traverse'),
    ((2677, 826), 'Teton Vista Traverse'),
    ((2892, 1147), 'Teton Vista Traverse'),
    ((2205, 702), 'Teton Vista Traverse'),
    ((2234, 706), 'Teton Vista Traverse'),
    ((2301, 750), 'Teton Vista Traverse'),
]
UNNAMED = []
CUTS = []
TRACED = [
    # crop_1000_1550.png: the North Pole park's orange band, down its middle, from the green line that enters it
    ('North Pole Terrain Park', [(1186, 1664), (1160, 1674), (1123, 1700), (1085, 1746), (1062, 1790), (1045, 1840),
                                 (1032, 1883)]),
    # the gaps of the lines whose names are set on two lines, from the symbol to where the line goes on
    ('Happy Hunting Grounds', [(2366, 788), (2425, 840), (2491, 901)]),
    ('Chief Joseph Traverse', [(1369, 946), (1420, 985), (1477, 1040)]),
    ('Alley Oop Alley', [(1204, 1706), (1226, 1755), (1249, 1814)]),
    ('Little Big Horn', [(1317, 1650), (1343, 1700), (1369, 1752)]),
    ("Fred's Chute", [(1240, 1913), (1258, 1950), (1270, 1987)]),
]
