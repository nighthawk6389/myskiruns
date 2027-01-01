"""Sunrise Park's runs as its map prints them, read on zoomed tiles of the map with the drawn lines numbered over it
(tools/trailmap/line_tiles.py), in units of lines.UNIT px of the picture. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per mountain: (NAME, rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a diamond, expert
two diamonds.

Settled on the tiles, by the resort's own list of trails (its snow report: a name and a rating each, per mountain), by its 2021 map
(skimap.org's 21260, the same drawing) and by OpenStreetMap's runs (work/sunrise-park/osm.json, from tools/trailmap/osm_check.py fetch):
- A line stops at its run's symbol or name and goes on after it: each is carried through them.
- Three runs go on under a second symbol of another rating, and the resort's list has the lower part by a name of its own: Lower Spruce
  Ridge (green; the map prints Spruce Ridge again), Lower Lupe's Rainbow (black) and Lower Quakie (blue; no name printed at either).
- Spruce Ridge goes on below its name to the clearing where the line breaks; Power Line begins there and ends with its name, above the
  stretch hatched as closed.
- Eagle Feather is the line down to its symbol and straight on under its name; Young Girl takes the line that curves away beside it (2021's map
  draws both whole).
- Lonestar goes down the short blue stretch below Phoenician; Easy Out is the green loop around it.
- Eclipse has the line it shares with Ronnie's Dream, Suicide and Twilight, which end where they meet it, as OpenStreetMap's three end above
  it; Twister ends on Cyclone Alley. Apache Pass crosses Loafer to Lower Spruce Ridge and leaves it again lower down: two lines.
- Lower Lupe passes under the lift's printed name to the short black line by the base.
- In the resort's list and not on the map: Bunny Hill, Wildman's Way.
"""

READING = {
    'sunrise-peak': [
        ('Apache Pass', 'green', [[(379.3, 281.5), (404, 291.9), (414.26, 298.18)], [(424.6, 337.84), (503.4, 361.03)]]),
        ('Arrowhead', 'black', [[(499.88, 208.94), ((544.98, 265.83), (527, 249.7)), (570.64, 303)]]),
        ('Aspen Trail', 'green', [[(471.8, 263.32), (421.81, 270.3), (392.99, 268.3)]]),
        ('Bonito', 'green', [[(366.21, 227.83), (319.82, 254.26)]]),
        ('Bootleg', 'green', [[(371.82, 202.19), (383.1, 232.57)]]),
        ('Clear Cut', 'blue', [[(382.3, 237.1), (345, 253.4)]]),
        ('Crown Dancer', 'blue', [[(420.23, 140.65), (371.42, 192.21)]]),
        ("Dez's", 'green', [[(468.2, 135.8), ((490.27, 136.38), (495.3, 132.4))]]),
        ('Evergreen', 'green', [[(476.99, 128.69), ((507.39, 129.85), (495.3, 132.4)), (559.76, 146.28)]]),
        ('Fairway', 'green', [[(390.15, 254.53), (372.7, 283.43), (354.52, 349.73)]]),
        ('Going Home', 'green', [[(571.08, 206.97)]]),
        ("Jackson's Alley", 'blue', [[(361.73, 262.92), (314.61, 282.29), (205.71, 360.92)]]),
        ('Loafer', 'green', [[(469.39, 272.18), (399.84, 296.7)]]),
        ('Lodgeview', 'green', [[(349.73, 298.52), (278.99, 380.99)]]),
        ('Lower Crown Dancer', 'green', [[(362.23, 202.27), (296.33, 252.19)]]),
        ('Lower Lupe', 'black', [[(322.62, 284.23), (258.53, 347.34), (199.4, 393.4)]]),
        ('Lower Spruce Ridge', 'green', [[(477.02, 277.83), (373.01, 392.63)]]),
        ('Lupe', 'black', [[(438.71, 147.04), (415.11, 195.86)]]),
        ('Maverick', 'blue', [[(428.14, 141.34), (390.73, 196.26)]]),
        ('Nastar', 'blue', [[(476.8, 192.2), (448.19, 211.39), (433.34, 221.73), (410.24, 236.33)]]),
        ('No Name', 'blue', [[(480.6, 206.2), (438.98, 234.57), (423.37, 247.37), (409.77, 261.37)]]),
        ('Pinedale', 'green', [[(362.2, 374.19), (284.23, 405.5)]]),
        ('Power Line', 'blue', [[(488.5, 272.6), [(488.6, 277.5), (488.8, 290), (489.2, 300), (489.6, 309.5)]]]),
        ('Quakie', 'black', [[((500.57, 185.1), (512.3, 194)), (553.77, 225.84)]]),
        ("Reggie's Run", 'green', [[(348.57, 330.98), (344.62, 349.81), (276.14, 398.94)]]),
        ('Rooster Pass', 'green', [[(368.99, 354.21)]]),
        ('Rustler', 'blue', [[(462.29, 151.03), (452.97, 161.37), (421.09, 207.45), (395.74, 230.96)]]),
        ('Sidewinder', 'green', [[(597.53, 217.86), (562.52, 272.12), (496.24, 309.48)]]),
        ('Sidewinder Glade', 'black', [[(503.36, 141.05), (582.19, 179.42)]]),
        ('Spruce Ridge', 'blue', [[(465.48, 137.76), (485.87, 229.39)]]),
        ('Sugar', 'green', [[(381.46, 251.38), (347.41, 255.5), (222.14, 285.74), (159.45, 398.99)]]),
        ('Sunshine', 'blue', [[(403.6, 332.6), (377, 363.8)]]),
        ('Superstition', 'black', [[(482.7, 165.4), (452, 187.6), (436.2, 203.8)]]),
    ],
    'apache-peak': [
        ('Apache Drum', 'green', [[(624.28, 235.78), (569.85, 324.23)]]),
        ('Cartwheel Hill', 'black', [[(680.8, 176.4), (637.4, 206.5)]]),
        ('Deer Valley', 'blue', [[(708.6, 69.5), (734.27, 110.21), [(731.9, 117.5)], (722.24, 131.48)]]),
        ('Eagle Feather', 'blue', [[((674.64, 78.6), (677.5, 107.6)), [(676.3, 111), (676.7, 120), (676.7, 135), (676.6, 150)]]]),
        ('Elk Horn', 'blue', [[(648.5, 104.5), (672.97, 133.86), [(678, 135.6)], (686.57, 138.71)]]),
        ('Geronimo', 'black', [[(654.3, 78.6), (647.5, 90.63), (637.49, 143.81), [(637.6, 156), (638.3, 160.3)]]]),
        ("Lower Lupe's Rainbow", 'black', [[(614.74, 148.64)]]),
        ('Lower Quakie', 'blue', [[(582.8, 250.9), (595.81, 267.39)]]),
        ("Lupe's Rainbow", 'green', [[(638.65, 75.83), (603.4, 121.4)]]),
        ('Midway Alley', 'green', [[((759, 113.04), (763.4, 112.6)), (719.43, 123.44), (697.4, 144.6), (640.6, 169.2), (622.58, 175.38)]]),
        ('Red Valley', 'green', [[(672.96, 71.45), (703.92, 147.04)]]),
        ('Shorty', 'green', [[(595.4, 125.82), (569.8, 128.94)]]),
        ('Sunset Meadow', 'green', [[(700.19, 66.73), (767.06, 100.21), ((766.91, 114.34), (763.4, 112.6)), (771.02, 122.59), (766.99, 142.98),
            (664.61, 175.82), (626.2, 202.6)]]),
        ('Twister', 'blue', [[(758.9, 115.6), (736, 134.6)]]),
        ('Wikieup', 'green', [[(622.64, 74.33), (582.55, 163.06)]]),
        ('Young Girl', 'blue', [[(657.3, 68.6), ((674.63, 103.78), (677.5, 107.6)), (693.11, 124.52)]]),
    ],
    'cyclone-circle': [
        ('Chubasco', 'green', [[(828.16, 146.3), (885.47, 204.58)]]),
        ('Cyclone Alley', 'blue', [[(823.7, 112.9), (742.61, 137.05)]]),
        ("Denny's Way", 'green', [[(832.6, 109.01), (779.43, 107.95)]]),
        ('Easy Out', 'green', [[((889.48, 281.02), (867.7, 264))]]),
        ('Eclipse', 'black', [[(761.4, 169.6), (732.11, 198.5), ((688.18, 228.97), (720.5, 213.3))]]),
        ('Falling Star', 'green', [[(909.38, 140.62), (936.23, 181.4)]]),
        ('Hurricane Ridge', 'black', [[(781, 233), (783.47, 318.17)]]),
        ('Lonestar', 'green', [[(861.49, 115.35), ((959.79, 137.9), (867.7, 264)), ((862.98, 270.59), 'blue'), ((847.85, 296.23), (854.5, 285),
            'blue'), (785.04, 328.31), (629.4, 359.14)]]),
        ('Lower Tempest', 'black', [[((651.16, 279.83), (678.4, 262)), (606.23, 343.07)]]),
        ('Phoenician', 'blue', [[(806.99, 169.01), (860.64, 221.78)]]),
        ("Ronnie's Dream", 'expert', [[(777.5, 172.5), (749.6, 201)]]),
        ('Suicide', 'expert', [[(779.6, 183), (759.1, 198.6)]]),
        ('Tempest', 'black', [[(796.23, 150.29), (697.82, 201.04)]]),
        ('Thunder', 'expert', [[(771.92, 212.26), ((704.63, 255.49), (678.4, 262))]]),
        ('Twilight', 'black', [[(768.2, 201.4), (748, 207.6)]]),
        ('Typhoon', 'blue', [[(793.85, 186.98), ((841.05, 243.76), (853.1, 284.4))]]),
    ],
}
