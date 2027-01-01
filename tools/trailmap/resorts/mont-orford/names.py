"""Mont Orford's runs as its 2026-27 map prints them, read on numbered tiles (tools/trailmap/line_tiles.py), in points of the
2021-22 PDF's page (the same drawing, as vectors: painting.py). prepare.py makes each run's lines from them (tools/trailmap/join_names.py
has a line's parts).

READING: per area (resort.AREAS), NAME: (number, rating, [line, ...]). Each run has its number in its symbol: a green circle, a blue
square, a black diamond, two diamonds ("expert"). Names as the map prints them (in capitals), in the resort's own list's small letters.

All 130 strokes are named. Where a line changes colour it is the easier foot of the same run: Super, Maxi and Grande Coulée. Drawn
without a name of their own:
- the green line from Balade's foot to the base is 4 KM's, which Balade ends on, and the one from Le Lien's foot to lift 5 is Le
  Lien's (OpenStreetMap has both so);
- Contour's second way, off at its symbol and back 60 pt lower (OpenStreetMap's Contour splits there too);
- the short way from Cascade into Petite Ourse, inside that glade's dots on the 2021-22 map.
Lacroix has a point of its own where it crosses another run's name (Nicolas Fontaine).

The three snow parks are areas of yellow dots with a sign and no number; their ratings are the resort's list's. The family one lies
on a slope of its own: a line down its middle. The other two are spread over runs (Magog and Familiale; Accès): a marker at the sign.
"""

READING = {
    'orford': {
        '4 KM': (1, 'green', [[(800.8, 78.1), (612.0, 200.5), (652.7, 311.3), (745.6, 372.8)]]),
        'Contour': (2, 'expert', [[(861.7, 81.7), (758.6, 171.6)], [(757.2, 156.4)]]),
        'Super': (3, 'expert', [[(858.3, 119.5), (803.8, 302.5), ((767.0, 409.7), 'blue')]]),
        'Grande Coulée': (4, 'blue', [[(1002.0, 79.7), (950.0, 298.8), ((810.5, 421.3), 'green')]]),
        'Trois-Ruisseaux': (5, 'black', [[(790.6, 181.2), (773.7, 354.9)]]),
        'Passe-Partout': (17, 'green', [[(786.7, 242.3), (673.6, 285.9)]]),
        "L'Entre-Deux": (18, 'black', [[(819.6, 136.5), (835.9, 139.1)]]),
        'Diversion': (19, 'black', [[(813.8, 159.9), (827.1, 164.4)]]),
        'Maxi': (21, 'black', [[(887.3, 89.5), (866.4, 181.6), ((856.7, 226.2), 'blue'), ((820.8, 341.7), 'blue')]]),
        'Rochers Jumeaux': (23, 'expert', [[((802.2, 176.5), (804.1, 172.2)), (812.9, 185.7), (830.2, 192.2)]]),
        'Express': (24, 'expert', [[(786.5, 200.5), ((799.3, 200.9), (808.3, 202.0)), (815.2, 219.7)]]),
        'Connection': (25, 'green', [[(755.6, 359.0)]]),
        'Porc-Épic': (26, 'expert', [[(758.3, 110.7), (703.9, 136.1), (656.5, 175.2)]]),
        "L'Initiation": (29, 'green', [[(723.0, 426.1)]]),
        'Inter': (30, 'green', [[(912.8, 326.2), (851.0, 363.6)]]),
        'Arcade': (36, 'blue', [[(869.7, 225.0), (854.0, 300.0)]]),
        'Escapade': (37, 'blue', [[(606.8, 228.9)]]),
        'Boisé': (38, 'green', [[(584.1, 240.5)]]),
        'Petit Canyon': (40, 'expert', [[(763.0, 96.8)]]),
        'Balade': (42, 'blue', [[(709.1, 280.3), (734.6, 326.0), (740.4, 347.2)]]),
        "L'Écureuil": (43, 'expert', [[(935.1, 63.0), (907.1, 182.1)]]),
        "Passe de l'Ours": (44, 'expert', [[(809.3, 99.3), (676.9, 195.5)]]),
        "L'Intrépide": (45, 'expert', [[(868.9, 79.5)]]),
        'Passe': (53, 'green', [[(868.6, 351.9), (865.6, 377.1)]]),
        'Mini-Passe': (54, 'green', [[(730.2, 396.4)]]),
        'Passe à Liguori': (58, 'blue', [[(710.4, 154.8)]]),
        'Chevreuil': (59, 'expert', [[(765.2, 121.4), (665.4, 183.3)]]),
        "L'Orignal": (60, 'expert', [[(906.1, 80.2), (889.7, 189.3)]]),
        'Belette': (61, 'green', [[(780.1, 262.1), (776.2, 304.6)]]),
        'Parc à neige familial': (None, 'blue', [[[(721.5, 343.5), (721.3, 352), (721, 362), (722, 372), (724.5, 382), (728.5, 392.5)]]]),
    },
    'giroux-nord': {
        'Adams': (6, 'blue', [[(465.5, 361.9), (560.3, 461.1)]]),
        'Magnum': (7, 'black', [[(400.7, 228.0), (485.6, 308.1)]]),
        'Pente Douce': (8, 'green', [[(534.9, 351.7), (625.0, 435.4)]]),
        'Bowen': (9, 'blue', [[(519.6, 267.3), (535.2, 293.1)]]),
        'Gagnon': (10, 'green', [[(449.2, 193.3)]]),
        'Familiale': (11, 'green', [[(411.0, 191.7), (607.2, 321.2), (685.6, 444.9)]]),
        'Petite-Coulée': (16, 'green', [[(428.7, 193.3)]]),
        "L'Alternative": (20, 'green', [[(555.5, 251.1)]]),
        'Accès': (22, 'green', [[(541.4, 269.5), (574.6, 295.0)]]),
        'Jean-Davignon': (31, 'blue', [[(479.1, 244.7), (656.7, 429.5)]]),
        'Magog': (32, 'blue', [[(529.7, 260.6), (576.0, 341.2)]]),
        'Forêt magique': (47, 'green', [[(505.1, 355.6), (554.7, 388.0)]]),
        'Lièvre': (52, 'green', [[(540.9, 247.8), (524.8, 253.9)]]),
        'Mitaine': (55, 'green', [[(613.9, 470.2)]]),
        'Passe 45': (56, 'green', [[(448.3, 203.7), (416.1, 218.7)]]),
        'La 45': (57, 'blue', [[(432.0, 217.3), (461.6, 255.6)]]),
        'Parc à neige principal': (None, 'black', [[[(639.9, 379)]]]),
        'Parc à neige Découverte': (None, 'green', [[[(581.1, 286.6)]]]),
    },
    'giroux-est': {
        'Passe Montagne': (33, 'green', [[(428.5, 384.5), (172.0, 514.6)]]),
        'Sherbrooke': (34, 'black', [[(298.2, 297.8), (106.4, 524.1)]]),
        'Slalom': (35, 'blue', [[(262.9, 283.5), (126.3, 464.1)]]),
        'Sasquatch': (39, 'black', [[(322.5, 255.7), (270.1, 288.2)], [(284.1, 297.5)]]),
        'Lloyd Langlois': (41, 'expert', [[(357.1, 255.3), (227.4, 441.2)]]),
        'Nicolas Fontaine': (46, 'expert', [[(264.4, 394.8), (256.4, 476.4)]]),
        'Lacroix': (48, 'expert', [[(346.4, 311.6), (291.0, 386.8), [(267.0, 414.3)], (251.0, 435.5), (220.8, 488.4)]]),
        'Labrecque': (49, 'expert', [[(342.7, 364.6), (295.1, 401.7)]]),
        'Boogie': (50, 'expert', [[(357.6, 316.3), (371.2, 424.8)]]),
        'Dubreuil': (51, 'expert', [[(392.4, 309.4), (417.0, 383.3)]]),
    },
    'alfred-desrochers': {
        'Toussiski': (12, 'green', [[(1204.0, 188.8), (1014.9, 282.2)]]),
        'Cascade': (13, 'blue', [[(1158.3, 236.0), (978.2, 348.5)]]),
        'Grande-Allée': (14, 'blue', [[(1265.2, 197.0), (1161.6, 264.0)], [(932.1, 412.0), (846.0, 451.6)]]),
        'Ookpic': (15, 'blue', [[(1205.2, 266.9), (1010.8, 393.2)]]),
        'Le Lien': (27, 'green', [[(801.9, 432.5), (817.4, 456.6), (796.4, 468.4)]]),
        'Descente': (28, 'blue', [[(1114.5, 307.9)]]),
        'Petite Ourse': (62, 'blue', [[(947.9, 338.9), (853.3, 404.3)], [(873.5, 400.6)]]),
    },
}
