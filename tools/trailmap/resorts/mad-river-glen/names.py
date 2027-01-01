"""Mad River Glen's runs as its map prints them, read on zoomed tiles of the map with the found lines numbered over it
(tools/trailmap/line_tiles.py), in units of 9 px of the full-size picture (lines.py). prepare.py makes each run's lines from them
(tools/trailmap/join_names.py has a line's parts).

READING: per part of the mountain in the resort's conditions page (report.json), NAME: (rating, [line, ...]). The map prints no symbols:
a rating is the colour of a run's line and name, by its key green a novice's, blue an intermediate's, black an expert's.

Settled on the tiles, by the resort's list and by OpenStreetMap's runs (tools/trailmap/osm_check.py topo):
- Snail, Periwinkle, Robin and Wren are each printed in green and again in blue on two lines: two runs of one name (resort.DISPLAY). The
  top the last two share is "Robin/Wren", as it is printed; the one blue stroke below it is Wren's, and Robin's turns off it.
- "Upper" above "Waterfall" is Upper Waterfall, in black.
- Ferret begins above Moody's, at Broadway; the other short black line down from Broadway runs into Moody's name and is Moody's.
- Quacky II goes on below Quacky III to Broadway; Quacky III goes on beyond Gazelle and the chair.
- Gazelle is black as far as its line is, below Broadway too; Lower Gazelle is the blue one under it.
- Chipmunk passes under the Sunnyside Chair: the line right of the chair, behind the yellow sign, is its lower half.
- Beaver forks above Bunny, Lower Beaver has two tops, Lower Antelope goes both ways round an island of trees, Duck has a second way down
  across Snail, and the short solid line up to Catamount's second name is a way into it.
- The dashes ("easiest way down") are a run like the others, in its colour: Lower Panther's end at Lark, and Chipmunk Bowl's begin beyond it.
- Rockefellers, Half Moon and Callie's Corner have their line, or its top, along their name.
- Left out: the short blue line from Lower Gazelle across to Porcupine, which nothing names.
"""

READING = {
    'upper-single': {
        'Antelope': ('blue', [[(179.3, 359.5), (269.4, 478.4)]]),
        'Upper Antelope': ('blue', [[(271.4, 197.0), (102.5, 279.6)]]),
        'Lower Antelope': ('black', [[(267.0, 546.8), ((88.7, 690.3), (173.5, 876.8)), (191.3, 1137.9), (507.9, 1206.1)], [((130.8, 916.7), (173.5, 876.8))]]),
        'Catamount Bowl': ('black', [[(267.9, 209.7), (198.7, 308.4)]]),
        'Catamount': ('blue', [[(191.3, 320.3), (324.3, 436.7), (422.7, 505.1)], [(338.5, 504.2)]]),
        'Chute': ('black', [[(358.0, 328.0), (402.7, 444.3)]]),
        'Donkey': ('black', [[(307.6, 286.2), (233.8, 304.3)]]),
        'Fall Line': ('black', [[(375.5, 203.3), (455.0, 311.7), (464.1, 462.0)]]),
        'Paradise': ('black', [[(488.7, 217.9), (556.3, 354.1), (637.9, 454.7)]]),
        'Creamery': ('black', [[(516.5, 443.9), (559.4, 487.4)]]),
        'Lynx': ('black', [[(350.1, 532.5), (400.7, 585.3)]]),
        'Marten': ('black', [[(279.8, 942.2), (399.1, 1005.9)]]),
    },
    'lower-single': {
        'Beaver': ('black', [[(446.8, 597.9), (444.1, 752.1), (506.6, 876.6)], [(460.8, 919.9)]]),
        'Lift Line': ('black', [[(454.3, 566.4), (549.2, 793.0)]]),
        'Broadway': ('green', [[(452.3, 510.2), (541.9, 501.2), (714.0, 539.6), (869.4, 597.9), (1041.7, 636.7)]]),
        'Upper Glade': ('black', [[(482.1, 564.6), (549.3, 683.5), (605.6, 780.4)]]),
    },
    'lower-mountain': {
        'Canyon': ('black', [[(699.9, 579.8), (694.9, 631.2)]]),
        'Grand Canyon': ('black', [[(729.8, 684.9), (729.0, 845.6)]]),
        'Bunny': ('blue', [[(748.1, 638.6), (625.0, 782.1), (556.1, 866.4), (477.1, 1002.1), (572.0, 1083.2)]]),
        'Lower Glade': ('black', [[(626.1, 818.9), (714.6, 906.0)]]),
        'Porcupine': ('blue', [[(903.1, 703.3), (835.4, 818.4)]]),
        'Chipmunk': ('blue', [[(912.1, 625.6), (958.5, 685.2), (970.0, 741.2), (957.3, 831.1)]]),
        'Snail (green)': ('green', [[(1165.2, 666.1), (1215.8, 702.4)]]),
        'Snail': ('blue', [[(1353.5, 736.2), (1272.1, 907.3), (938.7, 981.5)]]),
        'Upper Waterfall': ('black', [[(707.2, 1038.8), (746.8, 1081.0)]]),
        'Waterfall': ('blue', [[(749.8, 1102.2), (751.8, 1171.0)]]),
        'Rockefellers': ('blue', [[[(626.5, 1111), (624, 1124), (621.5, 1137), (619, 1150), (617, 1163), (615.8, 1175)], (619.8, 1188.0)]]),
        "Moody's": ('black', [[(608.8, 519.9), (775.4, 592.1)], [(663.4, 523.5)]]),
        'Ferret': ('black', [[(645.9, 520.8), (632.9, 579.7), (582.0, 642.4)]]),
        'One Way': ('black', [[(834.8, 985.6), [(798, 1008.5), (791.5, 1016), (787, 1025), (784, 1034)], (781.0, 1059.4)]]),
        'S-Turn': ('blue', [[(870.4, 993.1), (821.4, 1060.3)]]),
        'Periwinkle (green)': ('green', [[(1127.9, 670.2), (1170.1, 740.8), (1197.8, 795.8)]]),
        'Periwinkle': ('blue', [[(1275.5, 825.2), (1159.4, 927.2)]]),
        'Periwinkle Bowl': ('black', [[(1040.6, 1010.5), (898.7, 1067.7)], [(937.3, 997.8)]]),
        'Lower Lift Line': ('black', [[(577.3, 862.2), (616.0, 959.2)]]),
        'Lower Beaver': ('blue', [[(565.1, 920.2), (506.7, 1050.2)], [(532.1, 965.0), [(579, 975.5), (576, 979.5), (572, 982.8)]]]),
        'Lower Gazelle': ('blue', [[(955.9, 722.8), (918.4, 817.4)]]),
        'Lower Panther': ('green', [[(1084.7, 663.9), [(1062, 690), (1056, 701), (1046, 710), (1034, 717), (1020, 723)], (979.3, 764.1)]]),
        'Chipmunk Bowl': ('green', [[(947.9, 856.3), (864.5, 899.5), (763.8, 976.2)]]),
        'Easy Way': ('green', [[(630.4, 1087.5), [(689.5, 1094), (695, 1093), (699.5, 1090.2), (706, 1089.5), (711, 1089), (717, 1088.9), (724, 1090), (730.7, 1091.7), (734.8, 1093.5)], (734.2, 1127.5), [(708.7, 1148.7)], (671.7, 1180.0)]]),
    },
    'upper-double': {
        'Fox': ('green', [[(1027.3, 415.9), (882.9, 439.8), (683.6, 485.3)]]),
        'Vixen': ('green', [[(778.9, 465.3), (703.9, 504.0)]]),
        'Quacky': ('black', [[(988.9, 443.4), (922.9, 474.9)]]),
        'Quacky II': ('blue', [[(881.9, 458.9), (837.7, 511.9), (830.4, 573.0)]]),
        'Quacky III': ('blue', [[(772.4, 498.7), (957.8, 582.7), (1032.8, 623.1)]]),
        'Gazelle': ('black', [[(1046.0, 465.5), (1003.1, 597.4), (975.8, 673.7)]]),
        'Gazelle Glades': ('black', [[(1001.4, 518.7), (950.6, 567.1), (931.7, 600.3)]]),
        'Panther': ('black', [[[(1040.5, 417), (1035.5, 423.5)], (1014.1, 476.2), (1079.0, 494.8), (1075.1, 593.4)]]),
        'Slalom Hill': ('black', [[(1128.6, 526.4), (1141.0, 620.6)]]),
        'Partridge': ('black', [[(1110.9, 452.6), [(1113.8, 475), (1115, 480.5), (1117, 486), (1120.5, 491), (1125.8, 495.5), (1132.5, 498.7), (1138, 500.5), (1143, 501.8)], (1172.5, 524.6)]]),
    },
    'birdland': {
        'Lark': ('green', [[(1222.8, 647.5), (1215.5, 678.9), (1183.2, 720.6), (1120.8, 745.9), (1024.5, 816.4)]]),
        'Loon': ('green', [[(1301.3, 641.5), (1257.0, 679.5), (1191.0, 738.6), (1121.6, 798.7), (984.7, 890.3)]]),
        'Robin/Wren': ('blue', [[(1334.5, 643.4), [(1327, 655), (1324.5, 661), (1322, 668), (1320, 675.5), (1319.3, 685), (1318, 694), (1314.5, 701.5)], (1304.0, 711.1)]]),
        'Robin (green)': ('green', [[(1162.2, 808.4), (1122.7, 861.0)]]),
        'Robin': ('blue', [[(1247.0, 761.8), (1209.6, 774.8)]]),
        'Wren (green)': ('green', [[(1189.7, 827.2), (1127.5, 881.1)]]),
        'Wren': ('blue', [[(1256.1, 770.2), (1226.5, 800.8)]]),
        'Duck': ('green', [[(1281.1, 604.8), (1190.0, 649.5)], [[(1178.6, 661.3), (1172.8, 668)], (1158.6, 686.1)]]),
    },
    'practice-slope': {
        'Race Hill': ('blue', [[(939.9, 1171.0), (866.1, 1212.6)]]),
        'Upper Cricket': ('blue', [[(1220.8, 1081.5), (1115.0, 1135.2)]]),
        'Lower Cricket': ('blue', [[(1003.3, 1198.5), (894.0, 1254.1)]]),
        "Eaton's Run": ('blue', [[(1018.8, 1088.4), (852.1, 1110.6)]]),
        'Grasshopper': ('blue', [[(1168.7, 1071.0), (1045.0, 1128.6)]]),
        'Half Moon': ('blue', [[[(988, 1086.5), (982.5, 1097), (976.5, 1107.5), (970.5, 1118)], (957.1, 1138.6)]]),
    },
    'callies-corner': {
        "Callie's Corner": ('green', [[[(683, 1201.5), (694, 1207), (705, 1212.5), (716, 1218)]]]),
    },
}


def is_marker(line):
    """A name with no line: [[(x, y)]] (tools/trailmap/join_names.py)."""
    return len(line) == 1 and isinstance(line[0], list) and len(line[0]) == 1
