"""Silver Mountain Resort's runs as its map prints them, read on zoomed tiles of the map with the found lines numbered over it
(tools/trailmap/line_tiles.py) and on gridded close-ups, in units of lines.UNIT px of the image. prepare.py makes each run's lines from
them (tools/trailmap/join_names.py has a line's parts).

READING: per chair, as the resort's trail status page has them, NAME: (rating, [line, ...]). A rating is the printed symbol's: green a
circle, blue a square, black a diamond, expert two diamonds.

Settled on the tiles, by OpenStreetMap's runs (work/silver-mountain/osm.json, from tools/trailmap/osm_check.py fetch) and by the resort's
2017 map (skimap.org's 13600, the same painting with other lettering):
- A line stops at its run's name or symbol, and at a chair, and goes on after it: each is carried through them.
- Steep & Deep and Quicksilver turn from black to blue on their way down: from there on they are Lower Steep & Deep and Lower
  Quicksilver, whose names and squares are further down.
- One NOAH'S, with a circle above it and a square below: the status page's two runs, Upper Noah's down to the name and Lower Noah's from
  the square. The page has six other runs in two parts that the map draws and names as one (Sunrise, North Star, Tamarack ...).
- Klondike Express runs on past Alpenway's circle to the chairs. Dawdler runs on past Chair 5 to Chair 3, 170 ft lower; Home James comes
  down to Chair 3 from Midway on the other side, by the arrows "To Chair 3".
- Gold's fork: the right branch is Lower Gold's, the left one Gold's down to Tamarack's line, and Tamarack's from there.
- Centennial is Lower Centennial from Home James on; Easy Street is Claim Jumper from its bend on.
- Solitude is one name and diamond between two lines, Bootlegger's line forks: one run each.
- Silver Basin Traverse has no symbol of its own: its line ends at Silver Basin's two diamonds.
- SOB Glades, The North Face Glades and Shortcut are a name and a symbol with no line: a marker at the symbol, but along the name for SOB
  Glades, which is printed twice.
- The orange pills (terrain parks) have no names on the map; the gates and the training park are not runs.
"""

# drawn lines too short, too faint or too close to a symbol for lines.py, read on gridded close-ups
SHORT_LINES = [
    ('blue', [(232.2, 332), (228.2, 333.1)]),
    ('blue', [(173.6, 364.3), (167.7, 365.9), (164.1, 368.8), (160, 373)]),
    ('blue', [(307.6, 130), (302, 131)]),
    ('blue', [(137.5, 169.8), (130, 172.4), (120, 175.6), (111.6, 178.5)]),
    ('blue', [(68.3, 207.6), (65, 211.5), (60, 217), (56.8, 220)]),
    ('black', [(211, 170.5), (210.2, 173.5)]),
    ('blue', [(196.8, 295.9), (193.5, 299.7), (190, 302.8), (185, 306.9), (180, 311.3)]),
    ('blue', [(159.5, 360.5), (158.9, 373)]),
    ('blue', [(235.3, 272.9), (238.9, 277.4)]),
    ('black', [(154.2, 209.3), (153.8, 215.2)]),
    ('black', [(97.7, 276.2), (96.3, 281.7)]),
    ('black', [(156.6, 284), (156.2, 286.4)]),
    ('blue', [(196.5, 230.6), (194.3, 241.6)]),
    ('blue', [(171.6, 269), (167.5, 274.6), (164.4, 280)]),
    ('blue', [(207.7, 253.7), (203, 258.6), (198, 263.4)]),
    ('blue', [(98.6, 347.1), (95.8, 351.8)]),
    ('black', [(431, 455), (433.2, 458.8)]),
    ('blue', [(531, 162.3), (527.8, 163)]),
    ('blue', [(547.7, 205.2), (550.7, 207.9), (552.1, 211.4), (550.9, 214.5), (547, 218.2)]),
    ('blue', [(516.1, 170.8), (517.7, 172.3)]),
    ('blue', [(542.7, 192.3), (546.8, 196.8), (548.5, 200.5), (549, 204)]),
    ('black', [(486.4, 191.4), (484.2, 203.3)]),
    ('black', [(523.2, 197.1), (521.8, 199.3)]),
    ('blue', [(463.6, 275.7), (465.4, 279.8)]),
    ('blue', [(480.3, 267.8), (483.5, 271.4)]),
    ('blue', [(551, 207), (554.8, 210), (558.3, 213)]),
    ('blue', [(605.5, 244.2), (611.4, 246.8), (617.7, 250.6)]),
    ('blue', [(574.1, 244.1), (576.9, 246.6)]),
    ('black', [(620.7, 401.7), (624.8, 410.4)]),
    ('black', [(723.8, 141.8), (724.2, 146), (722.6, 149.8), (718, 154.3)]),
    ('black', [(727.8, 142.5), (732.8, 151)]),
    ('black', [(836.8, 306.1), (835.5, 311.2), (832.7, 314.7)]),
    ('black', [(852.3, 334.7), (848.2, 339), (845, 341.1)]),
    ('green', [(247.1, 397.3), (246.5, 400)]),
    ('green', [(244.5, 433.5), (243.8, 442.1)]),
    ('green', [(268.9, 390.5), (270.9, 399.1)]),
    ('green', [(270.9, 405.7), (269.2, 414.3), (266.8, 421.2)]),
    ('green', [(230.3, 474.8), (229.3, 481), (227, 486.6), (224, 491.6), (221.2, 495.8)]),
    ('green', [(280.5, 511.5), (283, 513.4), (287, 514.2)]),
    ('green', [(229, 489.3), (233.5, 493.5)]),
    ('green', [(261.5, 518), (263.3, 519.8)]),
]

READING = {
    'chair-1': {
        'Alpenway': ('green', [[(293.3, 338.2), (218.9, 326.7), (182.2, 329.4), (129.8, 344.3), (120.3, 351.5), [(111.2, 358.9)], (118.7, 362.7), (137.6, 369.4), (151.7, 376.7), [(155.1, 380.6)]]]),
        'Fast Eddy': ('blue', [[(229.2, 332.83), (193.2, 344.8), (170.9, 352.9)]]),
        'Junction': ('blue', [[(244.2, 343.8), (191.0, 359.6), ((165.9, 367.35), (160, 373))]]),
        'Shortcut': ('blue', [[[(296.8, 358.4)]]]),
        'Get There': ('black', [[(277.2, 345.6), (255.1, 363.1), ((202.0, 374.9), (213.0, 371.7))]]),
        'Happy Jack': ('black', [[(257.5, 374.8), (208.6, 385.2), (193.5, 387.7)]]),
        'Gem': ('black', [[(231.5, 392.2), (201.4, 396.4), (189.3, 394.9)]]),
    },
    'chair-2': {
        'SOB Cat Track': ('blue', [[(306.2, 130.25), (293.2, 133.4), (275.1, 137.9), (213.2, 152.7), (178.4, 160.1), (145.7, 167.7), (125.0, 174.0), (95.5, 184.8), (73.9, 202.2), (62.5, 214.25), (36.1, 245.4)]]),
        'SOB Glades': ('blue', [[[(91, 198.3), (102, 198.3), (113, 198.3)]], [[(48, 238.8), (62, 238.8), (76.5, 238.8)]]]),
        'Sunrise': ('blue', [[(285.5, 143.4), (170.6, 178.4), [(125.2, 199.3), (120.2, 202.8)], (101.9, 221.4), (32.4, 269.9), (100.9, 355.4)]]),
        'Tall Paul': ('black', [[(210.8, 171.25), (203.6, 214.8)]]),
        'Steep & Deep': ('black', [[(287.6, 154.3), (235.9, 207.1)]]),
        'Quicksilver': ('black', [[(326.3, 165.4), (286.7, 194.3), (267.8, 209.0)]]),
        'Klondike Express': ('blue', [[(329.2, 191.1), (272.3, 221.0), (224.8, 258.0), (186.25, 305.88), (170.4, 319.9), (159.9, 347.9), ((159.2, 366.75), (158.9, 373))]]),
        'North Star': ('blue', [[(319.1, 215.4), (262.3, 245.2), (235.8, 259.7), (236.2, 274.02)]]),
        'Northern Lights': ('blue', [[(313.6, 244.7), (244.8, 276.0), (206.1, 298.4)]]),
        'Silver Belt': ('blue', [[(334.2, 171.0), (329.1, 291.7)]]),
        'Skyway Ridge': ('blue', [[(337.2, 122.4), (349.8, 129.9), (435.8, 176.1)]]),
        'T2D2': ('black', [[(154.1, 210.78), (149.5, 247.3), (143.3, 273.2)]]),
        'Heaven': ('black', [[(93.9, 238.0), (96.65, 280.32)]]),
        'Lower Steep & Deep': ('blue', [[(211.3, 224.3), (143.7, 256.1), (69.3, 311.5)]]),
        "Hammy's Delight": ('black', [[[(161.6, 248.2), (162, 252.5), (157.1, 281.4)], (156.5, 284.6)]]),
        'Why Not': ('blue', [[(194.85, 238.85), (165.18, 278.65)]]),
        'Lower Quicksilver': ('blue', [[(232.3, 230.1), (199.25, 262.2), (185.5, 274.6), (128.7, 340.4)]]),
        'Dribble Down': ('blue', [[[(121.2, 310.2), (119, 312.3), (117.2, 314.6)], (97.9, 348.28)]]),
        'The North Face Glades': ('expert', [[[(378.9, 203.4)]]]),
        'Sunset': ('black', [[(432.7, 178.2), (446.9, 244.6)]]),
        'Shady Lady': ('expert', [[(352.9, 234.4), ((422.9, 344.0), (387.7, 285.9))]]),
        'Rendezvous': ('black', [[(354.8, 283.8), (420.1, 391.7)]]),
    },
    'chair-3': {
        'Collateral': ('blue', [[(300.7, 367.4), (351.4, 397.2), (402.4, 437.7)]]),
        'Saddleback': ('black', [[(338.4, 353.9), (403.0, 416.5), (432.65, 457.85)]]),
        'Paymaster': ('blue', [[(294.2, 392.4), (371.7, 444.4)]]),
        'Lower Paymaster': ('black', [[(409.6, 473.9), (473.5, 526.8)]]),
        'Terrible Edith': ('black', [[(282.3, 425.3), (297.2, 436.5), (343.9, 475.1)]]),
        'Lower Terrible Edith': ('expert', [[(361.1, 491.4), ((440.0, 554.9), (405.1, 545.4))]]),
    },
    'chair-4': {
        'Centennial': ('blue', [[(530.2, 162.48), ((518.1, 192.9), (547.4, 205.4)), (548.95, 216.35), (450.5, 286.8), ((470.0, 425.0), (461.6, 443.6))]]),
        'Lower Centennial': ('blue', [[((460.4, 455.0), (461.6, 443.6)), (500.2, 554.1), (625.9, 566.7)]]),
        'Hercules': ('blue', [[(516.5, 171.18), (543.73, 193.43)]]),
        'Eureka': ('black', [[(485.85, 194.38), (476.9, 244.5)]]),
        'Corkscrew': ('black', [[(522.85, 197.65), (502.1, 239.8)]]),
        'Solitude': ('black', [[(580.6, 183.9)], [(568.3, 205.4)]]),
        'Half Pipe': ('blue', [[(464.95, 278.78), (486.4, 322.2)]]),
        'Quarter Pipe': ('blue', [[(482.7, 270.5), (493.3, 325.3)]]),
        'Bootlegger': ('black', [[(529.5, 265.8), (503.9, 364.4)], [(504.5, 328.0)]]),
        'Moonshine': ('expert', [[(540.9, 304.8), (516.9, 385.3)]]),
        'The Ridge': ('blue', [[(545.5, 239.4), (561.9, 355.4)]]),
        'Lower Ridge': ('black', [[(583.7, 436.6), (621.5, 526.3)]]),
        'Gold': ('blue', [[((557.42, 212.25), (558.3, 213)), (572.5, 226.3), (606.98, 244.85), (623.0, 253.6), (634.1, 265.6), ((621.1, 289.1), (608.6, 306.8))]]),
        'Lower Gold': ('blue', [[[(626.9, 256.4)], (644.7, 261.5), (640.6, 350.3)]]),
        'Tamarack': ('blue', [[(558.2, 229.1), (576.2, 245.97), (597.1, 287.9), ((614.9, 325.1), (608.6, 306.8))]]),
        'Prospector': ('black', [[(559.1, 296.5), ((602.9, 354.0), (589.1, 330.8))]]),
        'Last Chance': ('black', [[(680.5, 274.8), (666.0, 360.2)]]),
        'Shaft': ('black', [[(623.77, 408.22), (638.3, 443.7), (666.6, 508.6)]]),
        'Jackass': ('black', [[(596.3, 433.9), (656.0, 510.7)]]),
        'Home James': ('green', [[[(622.3, 395.6), (612.1, 402.8), (602.8, 409.3), (593.6, 415.8), (590, 418)], (573.2, 422.2), (485.4, 430.2)]]),
        'Wardner Peak Traverse': ('black', [[(569.1, 168.9), (714.1, 205.6)]]),
        '16 to 1': ('black', [[(723.9, 142.85), (675.6, 216.7)]]),
        'Sheer Bliss': ('expert', [[(729.05, 144.62), (744.7, 200.4)]]),
        'Morning Star': ('black', [[(741.8, 229.2), (671.1, 261.4)]]),
        'Silver Basin Traverse': ('expert', [[(756.8, 217.4), ((817.4, 219.0), (811.0, 214.4))]]),
        'The Meadows': ('expert', [[(761.9, 226.9), (839.1, 292.6)]]),
        'Silver Basin': ('expert', [[[(819.5, 228), (823, 232.6)], ((858.6, 283.1), (842.3, 259.2))]]),
        'Midway Chair 4 Traverse': ('black', [[(833.4, 313.82), (709.9, 356.4)]]),
        'Access Road': ('black', [[(845.8, 340.58), (798.4, 357.8), (789.0, 368.3), (733.3, 381.8)]]),
        'Assay Road': ('black', [[(856.1, 341.3), (765.1, 432.9)]]),
    },
    'chair-5': {
        "Ross' Run": ('green', [[(246.65, 399.32), (243.98, 439.95)]]),
        "Upper Noah's": ('green', [[(270.4, 396.95), (267.4, 419.47), [(265.8, 424.8), (264.5, 431.8), (258.6, 446.4)]]]),
        "Lower Noah's": ('blue', [[(269.9, 486.1), (312.3, 503.5)]]),
        'Claim Jumper': ('green', [[(221.9, 426.4), (228.15, 483.8), (217.3, 501.3)]]),
        'Huckleberry': ('green', [[(244.1, 482.1), (281.12, 511.98)]]),
        'Bear Grass': ('green', [[(232.38, 492.45), (261.95, 518.45)]]),
        'Dawdler': ('green', [[(213.3, 516.8), (254.2, 523.2), (293.8, 513.7), (335.0, 498.5), (399.3, 470.1), (432.3, 461.4)]]),
    },
    'prospector': {
        'Easy Street': ('green', [[(258.5, 377.1), (219.9, 411.3)]]),
    },
}


def is_marker(line):
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
