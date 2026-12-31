"""Wolf Creek's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per side of the mountain, as the grooming report groups its runs, NAME: (rating, [line, ...]). A rating is the printed
symbol's: green a circle, blue a square, black a square or a diamond (turned with its line), expert the EX of two diamonds;
a run with a line and no symbol has its line's colour.
UNNAMED: the drawn lines that are no run of the list.

Settled on the tiles, by the resort's own 2019-20 and November 2023 maps (which name lines this one leaves bare), and by which
runs meet where in OpenStreetMap:
- Three lines have lost their names on this map and keep their symbols: Muskrat Ramble and Pitch's Gate, printed on the 2019-20
  map along the same lines, and Nova, the left half of the loop round the Nova Chair. The grooming report has all three.
- Strokes under two runs are cut in lines.py (CUTS): Pitch's Gate turns into Orion's Beltway where Bankshot comes in
  (OpenStreetMap); Park Avenue goes on past Pitch's Gate until it meets Navajo Trail (OpenStreetMap; the stroke is Navajo
  Trail's); Quick Silver ends on Powder Puff and Kaa goes on below (the 2019-20 map has Kaa on that line); Susan's and Nova part
  at the top of the Nova Chair.
- Legs begins at Turnpike's end: the dashed line and the solid one are one way down (OpenStreetMap).
- Silver Streak is printed twice, above and below Bonanza Crossover: the dashed blue link between its two black lines is its own.
- Laverty Lane is a line on both sides of its name, each with a blue square.
- Camino Del Monte Sol and Gun Barrel turn from black into blue, Powder Puff from blue into green, each under one name: the
  symbol beside the name gives the rating (the first has none: its name stands on the black line).
- Scrambler's line is blue; the black diamond beside it is Lower Windjammer's (the older maps have it on that line).
- The names above the ridge stand each over its own way in. Apollo Landing and Grizzly stand over a black line. The others have
  none: a marker at the name's foot. They have no symbol of their own: from Lettered Glades to The Notch the ones below them are
  all EX; Moon Hollow stands over Montezuma Bowl's side of the rope (EX); Rocky Ride to Little Lee's over bowls with a black
  diamond. "Keith's Glade" is the upper end of Keith's Glades, whose line the 2023 map draws from there: one run.
- Bonanza Cliffs and B-17 are named above the ridge: the EX below, at the painted cliffs, is theirs.
- The names in the Waterfall Area share its EX. Little Moka, Birdy Bird and Bamboo stand below its gates, on the Elma Lift's
  side, with no symbol: black, as OpenStreetMap has them; so has Spooner Hill. Sch look, across the slow zone below the Charity
  Jane Express, is green there.
- Glory Hole is printed twice: the bowl under the ridge (a black diamond) and the blue run below it. The app calls the first
  Glory Hole (Bowl).
"""

READING = {
    'ridge': {
        'Horseshoe Bowl': ('expert', [[[(788, 262.3)]]]),
        'Lettered Glades': ('expert', [[[(867.8, 243.1)]]]),
        'Coyote Chutes': ('expert', [[[(898.2, 245.2)]]]),
        'Haydukes': ('expert', [[[(932.3, 249.8)]]]),
        "Zia's": ('expert', [[[(949.8, 254.8)]]]),
        "Chi's": ('expert', [[[(966.9, 257.4)]]]),
        "Elliott's": ('expert', [[[(978.4, 260.8)]]]),
        'Dog Chutes': ('expert', [[[(1013.5, 287.6)]]]),
        "Jiri's": ('expert', [[[(998.1, 262.8)]]]),
        "Max's": ('expert', [[[(1018.3, 261.3)]]]),
        'Tres Amigos': ('expert', [[[(1034.2, 261.7)]]]),
        'Dos Ballenos': ('expert', [[[(1052.7, 255.5)]]]),
        'Lonesome Dove': ('expert', [[[(1086.3, 248.7)]]]),
        'Knife Ridge Gully #3': ('expert', [[[(1102.5, 252.0)]]]),
        'Knife Ridge Gully #2': ('expert', [[[(1119.4, 248.7)]]]),
        'Knife Ridge Gully #1': ('expert', [[[(1136.3, 246.4)]]]),
        'Knife Ridge Chutes': ('expert', [[[(1164.8, 258.9)]]]),
        'Big Cornice': ('expert', [[[(1152.6, 244.8)]]]),
        'Lone Tree': ('expert', [[[(1174.3, 242.8)]]]),
        'Tree Chute': ('expert', [[[(1192.7, 239.6)]]]),
        'King Pin': ('expert', [[[(1215.3, 237.0)]]]),
        'Center Pocket': ('expert', [[[(1231.7, 234.8)]]]),
        'Bristle Cone': ('expert', [[[(1250.0, 232.1)]]]),
        'Staircase Glades': ('expert', [[[(1266.1, 229.9)]]]),
        'The Notch': ('expert', [[[(1280.0, 224.2)]]]),
        'Step Bowl': ('black', [[[(1375.4, 243)]]]),
        'Alberta Peak': ('expert', [[[(1452.9, 203.5)]]]),
        'Peak Chutes': ('expert', [[[(1451.3, 259.5)]]]),
        'Montezuma Bowl': ('expert', [[[(1507.5, 221)]]]),
        'Moon Hollow': ('expert', [[[(1558.1, 199.4)]]]),
    },
    'alberta': {
        'Camino Del Monte Sol': ('black', [[(667.9, 383.8), ((839.5, 551.2), 'blue')]]),
        'Sleeping Beauty Glades': ('black', [[[(719, 275.5)]]]),
        'Voodoo Bowl': ('black', [[[(705.7, 310.1)]]]),
        'Sidewinder': ('black', [[[(709.1, 379.6)]]]),
        "Erika's Glades": ('black', [[[(772.4, 313.6)]]]),
        'Lower Sleeping Beauty': ('black', [[[(753.7, 397.2)]]]),
        'Spooner Hill': ('black', [[[(662.6, 485.2)]]]),
        'Laverty Lane': ('blue', [[(908.8, 509.2)], [(901.0, 490.9)]]),
        'Exit Strategy': ('blue', [[(850.4, 322.7)]]),
        "Keith's Glades": ('black', [[[(905, 397.9)]]]),
        'Feather Duster': ('black', [[(973.4, 346.7), (975.6, 486.4)]]),
        'Lower Feather Duster': ('blue', [[(1079.8, 613.1)]]),
        'Coyote Park Trail': ('black', [[(1178.9, 297.9)]]),
        'Park Avenue': ('blue', [[(1327.6, 309.5)], [(1508.1, 330.4)]]),
        'Abracadabra': ('black', [[[(1046.5, 341.2)]]]),
        'Area 54': ('black', [[[(1056.1, 450.6)]]]),
        'Numbered Chutes': ('expert', [[[(1110.7, 372)]]]),
        'Tsunami': ('black', [[[(1160.8, 365.6)]]]),
        'Shazam': ('black', [[[(1230.8, 336.5)]]]),
        'Posey': ('black', [[[(1274.8, 353.7)]]]),
        'Bankshot': ('black', [[(1338.0, 358.8)]]),
        'Little Bankshot': ('black', [[(1382.5, 338.5)]]),
        "Orion's Beltway": ('blue', [[(1126.7, 466.4)]]),
        'Venus Fly Trap': ('expert', [[[(1214.8, 459.6)]]]),
        'Constellations': ('black', [[[(1136.7, 510.3)]]]),
        'Gyro': ('black', [[[(1305.7, 477)]]]),
        "Pitch's Glade": ('blue', [[[(1328.2, 419.3)]]]),
        'Serendipity': ('black', [[[(1348.8, 449.3)]]]),
        'The Pitch': ('black', [[[(1410.9, 430)]]]),
        'Sasquatch': ('blue', [[(1202.8, 605.9)]]),
        'Schuss Boom!': ('green', [[(1190.5, 657.2)]]),
        'Whoopsie': ('green', [[(1236.0, 648.7)]]),
        'Tail Spin': ('green', [[(1272.5, 618.5)]]),
        'Sch look': ('green', [[[(1279.4, 522.5)]]]),
        'The Expanse': ('green', [[[(1268.6, 673.8)]]]),
        'C. Elliott Parkway': ('green', [[(1197.1, 741.0)]]),
        'Waterfall Area': ('expert', [[[(1495.8, 520.8)]]]),
        'Jaybird': ('expert', [[[(1444.2, 539.1)]]]),
        '52° Trees': ('expert', [[[(1470.9, 473.4)]]]),
        'Waterfall Gully': ('expert', [[[(1476.5, 510.3)]]]),
        'Snake Gully': ('expert', [[[(1492.8, 506.1)]]]),
        'Big Drop': ('expert', [[[(1511.0, 519.1)]]]),
        'ATM': ('expert', [[[(1555.7, 468.9)]]]),
        'Escape': ('expert', [[[(1535.3, 514.6)]]]),
        'Solarium': ('expert', [[[(1532.1, 530.2)]]]),
        'Squeeze Box': ('expert', [[[(1528.0, 541.5)]]]),
        'Funnel': ('expert', [[[(1552.9, 545.7)]]]),
        'SunShine': ('expert', [[[(1546.8, 557.3)]]]),
        'Little Moka': ('black', [[[(1517.4, 571.9)]]]),
        'Birdy Bird': ('black', [[[(1504.7, 581.6)]]]),
        'Bamboo': ('black', [[[(1489.4, 600.9)]]]),
        "S'Wonderful": ('blue', [[(1407.7, 649.6)]]),
        'Looky Loo': ('blue', [[(1500.5, 632.1)]]),
        'Flim Flam': ('blue', [[(1532.7, 625.2)]]),
        'Engelmann Glades': ('blue', [[[(1567.2, 621.8)]]]),
    },
    'bonanza': {
        'Navajo Trail': ('blue', [[(1690.7, 277.1), (1552.8, 329.5), (1587.8, 443.9)]]),
        'Lower Navajo Trail': ('blue', [[(1665.4, 626.3)]]),
        'Boundary Bowl': ('black', [[[(1568.1, 232.9)]]]),
        'Close Call': ('black', [[[(1510.1, 289.8)]]]),
        "Pitch's Gate": ('blue', [[(1451.1, 351.3)]]),
        'Rocky Ride': ('black', [[[(1627.9, 213.8)]]]),
        'Apollo Landing': ('black', [[(1606.3, 247.0)]]),
        'Grizzly': ('black', [[(1634.3, 241.0)]]),
        "Lee's Slip": ('black', [[[(1672.1, 218.5)]]]),
        "Little Lee's": ('black', [[[(1685.4, 221.0)]]]),
        'Glory Hole (Bowl)': ('black', [[[(1659.7, 233.1)]]]),
        'Glory Hole': ('blue', [[(1576.1, 374.6)]]),
        'Prospector': ('black', [[[(1694, 231.8)]]]),
        'Scat': ('black', [[[(1685.1, 257.5)]]]),
        "Snuffy's Hollow": ('black', [[[(1665.6, 291.5)]]]),
        'Summer Day': ('blue', [[(1638.0, 383.1)]]),
        'Tranquility': ('blue', [[(1639.4, 490.3)]]),
        'Patina': ('blue', [[[(1712, 396.2)]]]),
        'Silver Streak': ('black', [[(1726.9, 311.1), ((1771.1, 378.1), 'blue'), ((1744.2, 422.8), 'blue'), (1699.0, 533.7)]]),
        'Alberta Face': ('black', [[(1760.2, 292.9)]]),
        'Muskrat Ramble': ('blue', [[(1779.9, 406.6)]]),
        'Alberta Flats': ('blue', [[[(1798.9, 396.6)]]]),
        "Rock'n Robin": ('black', [[(1782.0, 550.7)]]),
        'Legs': ('blue', [[(1829.6, 464.5), (1741.0, 493.9), (1751.0, 570.1)]]),
        'Upper Holy Moses': ('black', [[[(1830.4, 286.7)]]]),
        'Lower Holy Moses': ('black', [[[(1820.8, 500)]]]),
        'Criss Cross': ('blue', [[(1841.7, 414.2)]]),
        'Treasure Falls': ('black', [[(1874.1, 297.2)], [(1904.6, 339.8)]]),
        'Lower Treasure': ('blue', [[(1881.8, 487.9)]]),
        'Exhibition': ('black', [[[(1850.7, 266.2)]]]),
        'Bonanza Bowl': ('black', [[[(1930.9, 276.6)]]]),
        'Bonanza Cliffs': ('expert', [[[(1976.1, 298.3)]]]),
        'B-17': ('expert', [[[(1994.6, 264.3)]]]),
        "Crow's Nest": ('black', [[[(1912.3, 321.9)]]]),
        'Bonanza Trail': ('blue', [[(1904.8, 297.8)]]),
        'Bonanza Crossover': ('blue', [[(2028.3, 331.5), (1944.1, 352.2), (1749.9, 410.5)]]),
        'Windjammer': ('blue', [[(1889.0, 424.3)]]),
        'Lower Windjammer': ('black', [[(1868.0, 545.1)]]),
        'Scrambler': ('blue', [[(1815.8, 567.7)]]),
        'Powder Puff': ('blue', [[(1964.4, 392.4), ((1949.2, 538.5), 'green')]]),
        'Quick Silver': ('blue', [[(1949.6, 446.6)]]),
        'Kaa': ('blue', [[(1916.7, 521.0)]]),
        'Caterpillar': ('blue', [[(1928.2, 529.9)]]),
        'Star Wars': ('black', [[(2000.6, 431.9)]]),
        'Blueberry Hill': ('black', [[[(2058.5, 364.2)]]]),
        'Charisma Crossover': ('blue', [[(2013.8, 359.0)]]),
        'Divide Trail': ('green', [[(2108.1, 373.6)]]),
    },
    'raven': {
        'Turnpike': ('green', [[(1982.8, 420.4)]]),
        'Charisma': ('blue', [[(2052.9, 496.1), [(2020.4, 559.2), (2007.2, 570.7), (1996.3, 581.9)], (1935.0, 621.1)]]),
        'Gun Barrel': ('black', [[(2110.8, 475.7), ((1975.3, 570.3), 'blue')]]),
        'Thumper': ('blue', [[(2164.3, 509.7), [(2116.7, 544.6), (2098.9, 552.9), (2083.7, 561.4)], (2035.1, 600.9)]]),
        'Bunny Hop': ('green', [[(2179.9, 467.8), [(2205.0, 489.3), (2210.3, 507.4), (2213.8, 528.5), (2215.6, 544.5)]]]),
        'Snow Shoe': ('blue', [[(2139.9, 582.1)]]),
        'Caution Corner': ('blue', [[(2192.5, 590.3)]]),
        'Easy Out': ('green', [[(2114.8, 601.1)]]),
        'Kelly Boyce Trail': ('green', [[(2198.7, 473.2), [(2222.0, 499.3), (2232.1, 506.3), (2243.2, 513.6)], (2091.8, 633.2)],
            [(1939.5, 638.3)]]),
        '4x4': ('blue', [[[(2023.9, 653.4), (2028.3, 663.9), (2038.1, 675.6)], (2040.9, 687.7)]]),
    },
    'nova': {
        'Nova': ('green', [[(1791.1, 611.8)]]),
        "Susan's": ('green', [[(1863.3, 593.7)]]),
        'Lunch Run': ('green', [[(1714.0, 644.6)]]),
        'Foxy': ('green', [[(1708.2, 680.3)]]),
        "Spencer's Run": ('green', [[(1599.1, 628.0)]]),
        'Flora': ('green', [[(1583.8, 657.3)]]),
        'Okey Dokey': ('green', [[(1660.0, 661.4)]]),
        'Ditto': ('green', [[(1636.5, 684.9)]]),
        'Sparkle': ('blue', [[(1639.1, 700.0)]]),
        'A-Way': ('blue', [[(1586.3, 737.6)]]),
    },
}

UNNAMED = [
    ((1573.0, 777.5), 'Nordic Access: the way to the cross country ski trails'),
]


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
