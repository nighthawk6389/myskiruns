"""Bridger Bowl's runs as its map prints them, read on zoomed tiles of the map with the PDF's lines numbered over it
(tools/trailmap/line_tiles.py), in points of the PDF's page. prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per lift, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a circle, blue a square, black a diamond,
expert two diamonds. A road's line is purple (the key's Road); its symbol rates it like the others.

Settled on the tiles, and by the resort's own grooming map (report.json, grooming_map.py):
- Every line lies whole under its name. White Lightning's reaches back only to the middle of its name: the overlay begins at the
  first letters. Several, such as Devil's Dive's, Mogul Mouse's and North Bowl Run's, show little or not at all under the white
  round the letters.
- Hickey's Hollow is drawn twice, by the Snowflake lift and larger in the base area's inset: two lines of one run. The green lines
  beside the Flurry and Sundog carpets, in the inset only, have no name.
- Seven names stand on no line: a marker at the symbol, Glenn's Glade's (which has none) at its name. It is green by its letters,
  and on the grooming map.
- The eight names in large black type have no symbol or line: a marker on the name. Six stand in the shaded RIDGE TERRAIN, 'EXPERTS
  ONLY' in the map's own notice: expert, as OpenStreetMap has the five it lists. South Bowl and North Bowl stand below it, over the
  black diamonds of Emil's Mile and Last Chance, North Bowl Road and North Bowl Run: black.
- Terrain Park is an orange pill below Chalet Road and two small ones by the lodge, with no difficulty: blue, as the other maps'
  parks (docs/trail-map-playbook.md); a marker on the pill that carries the name.
- No runs: Bradley Meadows (outside the boundary, beyond the backcountry gate) and Beacon Park (practice with transceivers).
"""

READING = {
    'ridge': {
        "Mundy's Bowl": ('expert', [[[(96.4, 183.0)]]]),
        "Slushman's Ravine": ('expert', [[[(231.7, 237.8)]]]),
        'Fingers': ('expert', [[[(357.2, 201.0)]]]),
        'The Nose': ('expert', [[[(469.3, 149.2)]]]),
        'Bridger Gully': ('expert', [[[(761.7, 219.4)]]]),
        'Apron': ('expert', [[[(819.9, 239.5)]]]),
    },
    'pierres-knob': {
        'Southbound': ('black', [[(224.4, 302.3)]]),
        'Southern Drawl': ('blue', [[(239.4, 338.4)]]),
        "Pierre's Road": ('blue', [[((283.2, 248.3), 'road')]]),
        "Mayo's": ('black', [[[(213.9, 391.8)]]]),
        "Kurt's": ('black', [[(239.7, 384.0)]]),
        'Emigrant': ('black', [[(253.7, 397.8)]]),
        'Bitterroot': ('blue', [[(288.4, 362.0)]]),
        'Missouri Breaks': ('blue', [[(421.3, 484.2)]]),
        'Thunder Road': ('blue', [[(357.4, 359.4)]]),
        'Sacajawea': ('blue', [[(373.5, 401.0)]]),
        'White Lightning': ('blue', [[[(411.8, 447.8), (421.7, 453.5)], (442.1, 464.1)]]),
        "Pierre's Return": ('blue', [[((240.6, 432.3), 'road')]]),
        'South Bowl': ('black', [[[(376.8, 237.1)]]]),
        'Flippers': ('expert', [[(352.4, 276.8)]]),
        'Last Chance': ('black', [[(349.7, 306.1)]]),
        "Emil's Mile": ('black', [[(383.1, 280.4)]]),
        "Reggie's Rodeo": ('black', [[(417.3, 279.1)]]),
        "Colter's": ('blue', [[(440.7, 366.3)]]),
    },
    'bridger': {
        'High Traverse': ('expert', [[(500.6, 191.4)]]),
        'Zits': ('expert', [[(443.2, 208.8)]]),
        'Lower Nose': ('expert', [[(457.3, 232.8)]]),
        'Exit Chute': ('expert', [[(474.5, 227.5)]]),
        'Avalanche Gulch': ('black', [[(488.0, 266.7)]]),
        'Ptarmigan': ('black', [[(511.9, 249.8)]]),
        'Sluice Box': ('black', [[(499.0, 318.2)]]),
        "Devil's Dive": ('black', [[(467.8, 352.3)]]),
        "Hanton's Hollow": ('blue', [[(519.0, 350.3)]]),
        'Powder Horn': ('blue', [[(540.7, 382.1)]]),
        'Boot Hill': ('blue', [[(555.1, 419.0)]]),
        'Bridger Return': ('blue', [[[(482.4, 424.3)]]]),
        'Bronco': ('black', [[(578.3, 252.2)]]),
        'Bridger Run': ('blue', [[(590.0, 393.0)]]),
        'North Bowl Road': ('black', [[((659.3, 218.8), 'road')]]),
        'North Bowl': ('black', [[[(632.3, 237.7)]]]),
        'North Bowl Run': ('black', [[(674.3, 262.1)]]),
        'The John': ('black', [[(607.1, 293.6)]]),
        'Easy Money': ('blue', [[(622.8, 376.1)]]),
        'Freedom': ('blue', [[(654.2, 325.4)]]),
    },
    'powder-park': {
        'Powder Park': ('blue', [[(671.3, 363.6)]]),
        'Powder Puff': ('blue', [[(707.5, 373.9)]]),
        'Powder Hog': ('black', [[(727.7, 346.0)]]),
        'Eagle': ('black', [[(747.4, 329.1)]]),
        'Baby Bear': ('black', [[(758.2, 304.0)]]),
        'Rugrat': ('blue', [[(724.5, 397.2)]]),
    },
    'alpine': {
        'Porcupine': ('blue', [[(777.3, 353.1)]]),
        'Bobcat': ('blue', [[(832.2, 397.0)]]),
        'Wolverine': ('blue', [[(867.2, 382.5)]]),
        'Maverick': ('blue', [[(874.5, 398.9)]]),
        'Limestone': ('green', [[(912.8, 419.3)]]),
        "Montagne's Meadow": ('green', [[(951.9, 362.7)]]),
        'Crazy Woman': ('blue', [[(955.8, 420.7)]]),
        "Cathy's Cross": ('blue', [[(985.0, 379.4)]]),
        'WASMA': ('blue', [[(1007.9, 354.0)]]),
        'Fox Den': ('blue', [[[(1026.9, 342.5)]]]),
        'Alpine Return': ('blue', [[((975.7, 441.3), 'road')]]),
        'Good Clean Fun': ('blue', [[[(930.5, 438.2)]]]),
        'Elk Run': ('blue', [[(858.3, 525.7)]]),
        "Buck's Run": ('black', [[(800.3, 539.7)]]),
        "Timmy's Road": ('blue', [[((885.2, 546.2), 'road')]]),
        'Upper Sawmill Gulch': ('blue', [[[(790.3, 610.5)]]]),
    },
    'lower-mountain': {
        'Alpine Easy Access': ('green', [[(731.5, 468.8)]]),
        'Alpine Access': ('blue', [[[(693.2, 468.8)]]]),
        'Chalet Road': ('green', [[(593.4, 460.5)]]),
        'Mogul Mouse': ('green', [[(665.7, 494.5)]]),
        'Mully Road': ('green', [[(701.6, 519.3)]]),
        'Lower Limestone': ('green', [[(722.0, 556.9)]]),
        'Terrain Park': ('blue', [[[(611.8, 486.9)]]]),
        'Sunnyside': ('green', [[(629.2, 558.6)]]),
        'Coyote Flats': ('green', [[(592.2, 565.4)]]),
        'Moose Meadows': ('green', [[(611.3, 606.7)]]),
        'Summer Road': ('green', [[((715.7, 608.9), 'road')]]),
        'Sawmill Gulch': ('green', [[(719.9, 640.4)]]),
        "Hickey's Hollow": ('green', [[(586.3, 706.1)], [(140.7, 656.9)]]),
        "Glenn's Glade": ('green', [[[(619.0, 698.0)]]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list)
