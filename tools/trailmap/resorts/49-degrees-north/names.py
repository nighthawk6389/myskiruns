"""49 Degrees North's runs: the reading of its interactive map (https://www.ski49n.com/mountain-info/trail-map-stats).

Its lines are named already: the page's SVG has a group per run (`<g id="Silver_King">`). Its names and symbols are in one
transparent image over them, so whose a symbol is, and where a name stands, were read on zoomed crops.

RUNS   {name on the map: (group id, basin, [symbol's middle, ...], [(first letter, last letter), ...])}. Symbols are in
       the SVG's units (1098 x 665), as checks/symbols.py finds them on the image; names in px of the image at half its
       size (2286 x 1384). A run without a symbol has its line's colour. Upper and lower halves the map prints as one name
       (Alpine Steel, Gunslinger, Tin Star) or twice the same (Angel Heart) are two groups, two rows of the run list.
GLADES {name: [name's middle, symbol's middle]}: a dotted outline, and the stretch its overlay adds through the name
"""
W, C, S = 'west', 'central', 'sunrise'  # the run list's basins (trail_status.py)

RUNS = {
    # West Basin
    '4800 Road': ('4800_Road', W, [(748.33, 202.69)], [((1624, 413), (1713, 409))]),
    'Upper Angel Heart': ('Angel_Heart_Upper', W, [(1003.02, 198.25)], [((2112, 406), (2190, 335))]),
    'Lower Angel Heart': ('Angel_Heart_Lower', W, [(849.92, 256.13)], [((1796, 517), (1896, 497))]),
    'Bakken': ('Bakken', W, [(857.96, 177.72)], [((1777, 488), (1783, 427))]),
    'Upper Concentrator': ('Upper_Concentrator', W, [(823.62, 165.11)], [((1665, 365), (1749, 383))]),
    'Concentrator': ('Concentrator', W, [], [((1734, 535), (1734, 424))]),
    'Cherub': ('Cherub', W, [(936.6, 248.0)], [((1958, 514), (1991, 481))]),
    'Crusher': ('Crusher', W, [(714.11, 290.35)], [((1510, 627), (1574, 650))]),
    'Gold Rush': ('Gold_Rush', W, [(710.39, 334.78)], [((1524, 686), (1610, 710))]),
    'Green Beret': ('Green_Beret', W, [(907.31, 251.44)], [((1773, 562), (1861, 534))]),
    'Griz': ('Griz', W, [(954.27, 302.96)], [((1932, 689), (1957, 662))]),
    'Last Chance': ('Last_Chance', W, [(631.85, 122.6)], [((1360, 268), (1438, 345))]),
    'Lost Dutchman': ('Lost_Dutchman', W, [(711.47, 112.63)], [((1531, 247), (1653, 297))]),
    "Upper Cy's Glades": ('CysGlades_Upper', W, [(760.46, 164.15)], [((1549, 296), (1624, 314))]),
    "Lower Cy's Glades": ('CysGlades_Lower', W, [(796.84, 240.28), (806.81, 240.28)], [((1640, 455), (1716, 473))]),
    'Lower Dutchman': ('Lower_Dutchman', W, [(959.07, 337.3)], [((1824, 711), (1973, 719))]),
    'New Prospector': ('New_Prospector', W, [(700.9, 213.14)], [((1320, 372), (1440, 437))]),
    'Northeast Ridge': ('Northeast_Ridge', W, [], [((2144, 473), (2220, 352))]),
    'Outer Dutchman': ('Outer_Dutchman', W, [(963.87, 358.07)], [((1858, 826), (2000, 799))]),
    'Pipeline': ('Pipeline', W, [(995.57, 209.42)], [((2010, 494), (2061, 448))]),
    'Quartzite Ridge': ('Quartzite_Ridge', W, [(946.22, 180.48)], [((2057, 354), (2186, 317))]),
    'Separate Reality': ('Separate_Reality', W, [(1007.82, 249.64)], [((2030, 592), (2085, 550))]),
    'Sluice Box': ('Sluice_Box', W, [(694.42, 185.16)], [((1342, 292), (1412, 349))]),
    "Stockholder's": ('Stockholders', W, [(668.0, 119.24), (677.84, 119.24)], [((1443, 277), (1521, 370))]),
    'Stope': ('Stope', W, [(895.55, 275.22)], [((1814, 624), (1846, 586))]),
    'Tailings': ('Tailings', W, [(760.46, 249.64)], [((1594, 537), (1634, 592))]),
    'Wolf': ('Wolf', W, [(973.36, 182.4)], [((1982, 408), (2010, 384))]),
    "Wolf's Den": ('Wolfs_Den', W, [(915.0, 226.47)], [((1916, 458), (1960, 416))]),
    "Sara's Lane": ('Saras_Lane', W, [], [((1257, 184), (1302, 199))]),  # not on the run list
    'Virtue': ('Virtue', W, [(649.63, 158.38)], [((1360, 346), (1390, 383))]),  # not on the run list
    # Central Basin
    'Upper Alpine Steel': ('Alpine_Steel_Upper', C, [(468.79, 273.54)], []),
    'Lower Alpine Steel': ('Alpine_Steel_Lower', C, [], [((1016, 611), (1074, 677))]),
    'Beaver Slide': ('Beaver_Slide', C, [(475.75, 282.55)], [((1097, 562), (1203, 581))]),
    'Ben Andras Way': ('Ben-Andrus_Way', C, [], [((1306, 498), (1317, 605))]),
    'Bishop': ('Bishop', C, [(398.9, 447.41)], [((828, 845), (822, 901))]),
    'Boothill': (None, C, [(551.3, 385.95)], [((1121, 776), (1178, 776))]),  # the downloadable map's: BOOTHILL
    'Carpet Bagger': ('Carpet_Bagger', C, [(520.42, 282.79)], [((964, 490), (1053, 569))]),
    'Claim Jumper': ('Claim_Jumper', C, [(625.61, 408.99)], [((1295, 673), (1308, 794))]),
    'Double Jack': ('Double_Jack', C, [], [((1340, 441), (1436, 484))]),
    'Easy Slide': ('Easy_Slide', C, [(751.93, 383.05)], [((1600, 791), (1688, 794))]),
    "Fool's Gold": ('Fools_Gold', C, [], [((1498, 846), (1543, 860))]),
    'Gambler': ('Gambler', C, [], [((1103, 720), (1142, 673))]),
    'Gambit': ('Gambit', C, [], [((793, 838), (849, 809))]),
    'Gold Chute': ('Gold_Chute', C, [(721.67, 454.86)], [((1453, 786), (1548, 797)), ((1525, 934), (1590, 864))]),
    'Gold Pan Alley': ('Golden_Pan_Alley', C, [], [((1356, 610), (1382, 716))]),
    'Upper Gunslinger': ('Gunslinger_Upper', C, [(466.99, 260.21)], []),
    'Lower Gunslinger': ('Gunslinger_Lower', C, [], [((1052, 622), (1105, 678))]),
    "Hans' Highway": ('Hans_Highway', C, [(736.56, 468.31)], [((1553, 955), (1655, 875))]),
    'Hobbit Forest': (None, C, [], [((1318, 932), (1374, 948))]),  # a name in blue among the trees, no line
    'Hole-in-the-Wall': ('Hole_in_the_Wall', C, [(465.91, 201.61), (546.24, 287.59)], [((990, 440), (1081, 539))]),
    'Klondike': ('Klondike', C, [(595.47, 216.74)], [((1234, 424), (1236, 349))]),
    'Knight': ('Knight', C, [(424.6, 451.02)], [((884, 848), (883, 901))]),
    "Mahre's Gold": ('Mahres_Gold', C, [(573.14, 112.99), (632.45, 203.65)],
                     [((1246, 312), (1307, 392)), ((1351, 474), (1414, 553))]),
    'Mine Shaft': ('Mine_Shaft', C, [], [((1302, 655), (1358, 714))]),
    'Upper Peacemaker': ('Upper_Peacemaker', C, [(481.28, 154.54), (491.24, 154.54)], [((1019, 343), (1025, 394))]),
    'Lower Peacemaker': ('Lower_Peacemaker', C, [], [((957, 360), (1002, 386))]),
    'Peacemaker': ('Peacemaker', C, [(494.96, 202.69)], [((1062, 455), (1133, 533))]),
    'Portal': ('Portal', C, [(424.6, 381.01), (447.89, 304.52), (481.76, 468.07)],
               [((840, 700), (881, 664)), ((940, 851), (940, 900)), ((1094, 987), (1145, 985))]),
    'Powder Keg': ('Powder_Keg', C, [(561.01, 177.72), (571.09, 177.72)], [((1120, 327), (1170, 346))]),
    'Rook': ('Rook', C, [], [((776, 909), (776, 867))]),
    'Silver Dollar': ('Silver_Dollar', C, [], [((1395, 740), (1431, 645))]),
    'Silver Drift': ('Silver_Drift', C, [], [((1140, 253), (1198, 311))]),
    'Silver Jack': ('Silver_Jack', C, [(449.57, 377.29)], [((929, 765), (926, 673))]),
    'Silver King': ('Silver_King', C, [(481.16, 305.36), (555.12, 433.48)], [((1013, 660), (1068, 733))]),
    'Silver Queen': ('Silver_Queen', C, [(466.87, 308.12)], [((978, 684), (1001, 788))]),
    'Silver Ridge': ('Silver_Ridge', C, [(444.89, 164.03)], [((1079, 258), (1172, 215)), ((931, 370), (949, 471))]),
    'Single Jack': ('Single_Jack', C, [(594.87, 260.93)], [((1253, 530), (1314, 463))]),
    'Tamarack': ('Tamarack', C, [(598.59, 365.52)], [((1251, 804), (1266, 886))]),
    'Temptation': ('Temptation', C, [(704.02, 248.2)], [((1477, 530), (1535, 595))]),
    'Upper Tin Star': ('Tin_Star_Upper', C, [(484.52, 264.77)], []),
    'Lower Tin Star': ('Tin_Star_Lower', C, [], [((1077, 610), (1117, 648))]),
    'Tombstone': ('Tombstone', C, [(504.09, 144.33)], [((1050, 394), (1148, 393))]),
    'Treasure Hill': ('Treasure_Hill', C, [(696.7, 385.21)], [((1455, 820), (1475, 924))]),
    'Trolley Car': ('Trolley_Car', C, [(769.46, 406.59)], [((1615, 841), (1668, 853))]),
    "Ursula's Alley": ('Ursulas_Alley', C, [], [((1069, 284), (1118, 299))]),  # not on the run list
    # Sunrise Basin
    'Alpine Road': ('Alpine_Road', S, [(66.88, 321.33), (216.02, 344.51)], [((228, 683), (327, 706))]),
    'Asgard': ('Asgard', S, [(382.33, 178.44), (392.3, 178.32)], [((755, 460), (782, 408))]),
    'Big Bear': ('Big_Bear', S, [(236.07, 224.07)], [((512, 540), (543, 603))]),
    'Blastface': ('Blastface', S, [(385.93, 289.39)], [((820, 582), (874, 522))]),
    'Broadway': ('Broadway', S, [(316.17, 202.57)], [((623, 524), (652, 446))]),
    'Bugaboo': ('Bugaboo', S, [(287.11, 208.34)], [((594, 530), (598, 458))]),
    'Chilkoot Pass': ('Chilkoot_Pass', S, [(176.4, 229.71), (227.07, 213.14)], [((195, 554), (305, 512))]),
    'Classifier': ('Classifier', S, [(445.61, 281.1)], [((806, 667), (871, 621))]),
    'Dreamline': ('Dreamline', S, [(353.15, 275.94)], [((748, 555), (806, 488))]),
    'Huckleberry Ridge': ('Huckleberry_Ridge', S, [], [((566, 415), (718, 373))]),
    'Left Wing': ('Left_Wing', S, [(232.23, 255.41)], [((450, 485), (487, 503))]),
    'Little Bear': ('Little_Bear', S, [], [((118, 628), (150, 602))]),
    'Moose Track Corner': ('Moose_Track_Corner', S, [], [((48, 538), (113, 573))]),
    'Right Wing': ('Right_Wing', S, [(172.55, 273.42), (182.52, 273.42)], [((335, 521), (380, 539))]),
    'Roller Coaster': ('Roller_Coaster', S, [(193.21, 234.15)], [((414, 520), (476, 626))]),
    'Sabre': ('Sabre', S, [(349.31, 197.77)], [((675, 458), (710, 428))]),
    'Scimitar': ('Scimitar', S, [(436.13, 193.09)], [((824, 510), (874, 457))]),
    'Single Malt': ('Single_Malt', S, [], [((670, 546), (690, 463))]),
    'Sunrise': ('Sunrise', S, [(416.67, 172.19)], [((806, 436), (844, 384))]),
    'Valhalla': ('Valhalla', S, [(362.76, 185.76)], [((708, 496), (736, 440))]),
}
# two diamonds side by side are one symbol, expert: the pairs above of these runs
EXPERT = {'Right Wing', 'Asgard', 'Upper Peacemaker', 'Powder Keg', "Stockholder's", "Lower Cy's Glades"}

# glades the map outlines in white dots: their overlay is the outline, and this stretch from their name (from their symbol
# along the name, where it is set on a slant, as the downloadable map draws their line) through to the symbol
GLADES = {
    'Right Wing': [(171.5, 249.0), (177.5, 273.4)],
    'Left Wing': [(223.8, 232.0), (232.2, 255.4)],
    'Powder Keg': [(552.8, 156.0), (566.0, 177.7)],
    "Upper Cy's Glades": [(756.0, 141.5), (760.5, 164.2)],
    "Lower Cy's Glades": [(799.7, 217.0), (801.8, 240.3)],
    'Asgard': [(387.3, 178.4), (375.6, 196.0), (362.6, 221.0)],
    "Stockholder's": [(672.9, 119.2), (693.1, 133.0), (711.8, 155.4), (730.5, 177.7)],
}

# Boothill, cut through the trees between Gambler and Silver King (its cut is in this season's painting), is drawn and named
# on the downloadable map and left out of the interactive one: its line there, from the top, px of that JPEG (traced along
# its ink), with its name's box and its diamond's middle and half diagonal
BOOTHILL = [(629.2, 446.5), (630.2, 451.1), (630.4, 456.0), (631.1, 460.6), (632.5, 464.8), (634.4, 469.0), (637.0, 472.9),
            (639.9, 476.4), (643.0, 484.2), (644.2, 488.4), (645.2, 492.9), (646.6, 497.3), (648.9, 501.4), (651.4, 505.4),
            (654.8, 508.9), (658.1, 511.1), (661.9, 513.2), (666.0, 515.4), (669.3, 518.9), (671.5, 523.0), (673.6, 526.8),
            (676.1, 530.8), (679.0, 534.6), (681.5, 537.2), (684.2, 540.9), (686.9, 544.7), (688.4, 547.8), (689.9, 552.2),
            (691.5, 556.4), (692.4, 560.1), (693.4, 564.8), (694.3, 568.4)]
BOOTHILL_NAME = (638.5, 474.5, 677.0, 486.0)
BOOTHILL_DIAMOND = ((657.4, 495.8), 7.6)
