"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/aspen-highlands/main/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on along another trail's line: cut it nearest
         the second and keep the part the first point is on
GAPS     [(NAME, (x, y))]: the trail's line is broken there on the map (two lines side by side): no bridge drawn
"""
CHECKED = [
    # Loge Peak: BROADWAY down to where the line forks; HAYDEN the left fork (its pill is on it) down to where the
    # right one, MEADOWS (its pill lower down), joins it again; Meadows from there to Wine Ridge (as OpenStreetMap)
    ((838, 814), 'Broadway'), ((853, 977), 'Hayden'), ((811, 1390), 'Meadows'), ((836, 1145), 'Meadows'),
    # Cloud Nine: WINE RIDGE from the lift's top (Gunbarrel, Scarlett's Run and Heatherbedlam leave it) down past the
    # Loge Peak lift to where T-LAZY-7 CATWALK forks off; PROSPECTOR GULCH below (the 2005-06 map's one blue line)
    ((890, 1345), 'Wine Ridge'), ((800, 1610), 'Prospector Gulch'), ((893, 1719), 'Prospector Gulch'),
    ((1128, 1912), 'Prospector Gulch'),
    # one stroke, GUNBARREL then DEANE'S: cut where Gunbarrel's own lower line leaves it
    ((998, 1190), 'Gunbarrel'), ((1051, 1356), 'Gunbarrel'), ((1106, 1345), "Deane's"),
    # below FACE OF OLY the line is Lower Olympic (named on the Olympic Bowl inset) to where UPPER ROBINSON'S forks
    # off; PYRAMID PARK below, both ways round (no other run claims the outer one); MIDWAY from where they end
    ((1085, 1143), 'Lower Olympic'), ((1187, 1192), 'Pyramid Park'), ((1284, 1290), 'Pyramid Park'),
    ((1268, 1340), 'Pyramid Park'), ((1137, 1446), 'Midway'), ((1333, 1300), "Upper Robinson's"),
    # below Moment of Truth's foot the black line runs on to Park Avenue: Robinson's Run (OpenStreetMap's goes all the
    # way; the report's Moment Catwalk is not on the map)
    ((1454, 1821), "Robinson's Run"),
    # the Olympic Bowl's lines, named on its inset, in the order they leave the ridge and reach the catwalk; the inset
    # draws a fourth, Aerobie, that this map leaves out
    ((1135, 1003), 'No Name'), ((1052, 1040), 'Deception'), ((1021, 1058), 'Aces & Eights'),
    ((1199, 1162), 'Oly Bowl Catwalk'),
    # Temerity: LUCKY FIND's line in two parts, cut where LADY LUCK leaves it; SOUTH CASTLE straight on to the bottom
    # (KESSLER'S and Lady Luck join it)
    ((460, 1002), 'Lucky Find'), ((330, 1157), 'Lucky Find'), ((352, 1190), 'Lady Luck'), ((333, 1285), 'South Castle'),
    ((400, 1163), 'South Castle'),
    # LE CHAMONIX's second way down to Grand Traverse
    ((795, 1430), 'Le Chamonix'),
    # PROSPECTOR to T-Lazy-7 Catwalk, and its fork down to Prospector Gulch
    ((809, 1646), 'Prospector'), ((900, 1580), 'Prospector'),
    # T-LAZY-7 CATWALK to its corner above the Thunderbowl lift; from there across to Nugget the line is Cakewalk, as the
    # 2005-06 map prints it (skimap.org 45113) and the report still lists it
    ((802, 1713), 'T-Lazy-7 Catwalk'), ((937, 1997), 'Cakewalk'),
    ((936, 1636), 'Riverside Drive'), ((1118, 2068), 'Nugget'),
    # the least difficult way down's dots, the only line of the runs it follows here: RED ONION from Merry-Go-Round to
    # Apple Strudel's foot, TROYER'S TRAIL on to Memory Lane's, PARK AVENUE down to Upper Jerome, back round its
    # hairpin and down to its second pill's line (as OpenStreetMap), JEROME from there to the base
    ((1107, 1670), 'Red Onion'), ((1283, 2196), "Troyer's Trail"), ((1351, 2167), "Troyer's Trail"),
    ((1257, 2327), 'Park Avenue'), ((1124, 2570), 'Park Avenue'), ((962, 2744), 'Park Avenue'),
    ((1062, 2680), 'Jerome'), ((1161, 2883), 'Jerome'),
    # AUDACIOUS: its pill stands between two lines, the EX mark on the left one (extreme terrain, OpenStreetMap's
    # Audacious); no other run claims the right one. GOLDEN HORN WOODS ends on P-Chutes Road
    ((998, 2430), 'Audacious'), ((1048, 2421), 'Audacious'),
    # LOWER STEIN's flat runout, a pair of diamonds on it as on the run (Jerome Bowl's pill ends beside it)
    ((1325, 2711), 'Lower Stein'),
    # a pill set beside its line, or in a block above it
    ((653, 1379), 'Grand Traverse'), ((1221, 1454), "Willy's"), ((1272, 2265), 'Golden Barrel'),
    ((850, 1778), 'Sherwood Forest'), ((926, 1825), 'Sherwood Forest'), ((926, 1865), 'Sherwood Forest'),
    ((946, 2334), 'Golden Horn Woods'), ((1083, 2383), 'P-Chutes'), ((1111, 2365), 'P-Chutes'),
    ((967, 2487), 'Lower Golden Horn'), ((934, 2510), 'Lower Golden Horn'), ((951, 2660), 'Epicure'),
    ((1026, 2529), 'Upper Jerome'), ((869, 2733), 'Thunderbowl'),
]
UNNAMED = [
    ((865, 819), "the least difficult way down beside Broadway's line"),
    ((873, 1006), 'the least difficult way down across Hayden to Meadows'),
    ((789, 1284), "the least difficult way down beside Meadows' line"),
    ((871, 1417), "the least difficult way down from Meadows' foot to Merry-Go-Round: no name printed"),
    ((990, 1458), "the least difficult way down round Merry-Go-Round, at Scarlett's Run's foot"),
    ((941, 2015), "the least difficult way down from the Thunderbowl lift to Nugget, beside Cakewalk's and Nugget's lines"),
    ((880, 1489), 'the flat link from Wine Ridge to Merry-Go-Round: no name printed'),
]
CUTS = [
    ((838, 814), (863, 931)), ((853, 977), (766, 1320)), ((890, 1345), (797, 1556)), ((998, 1190), (1021, 1238)),
    ((1085, 1143), (1154, 1175)), ((1137, 1446), (1270, 1388)), ((460, 1002), (357, 1133)),
    ((802, 1713), (888, 2006)), ((936, 1636), (1095, 2006)), ((1107, 1670), (1050, 1473)), ((1107, 1670), (1217, 2167)),
    ((1257, 2327), (1364, 2177)), ((1124, 2570), (1050, 2637)),
]
TRACED = [
    # Troyer's Trail's pill hides the painted cut it is set on, down to the dots, and one gap in the dots; the dots round
    # Park Avenue's hairpin
    ("Troyer's Trail", [(1262, 2075), (1322, 2179)]), ("Troyer's Trail", [(1314, 2183), (1322, 2179), (1343, 2168)]),
    ('Park Avenue', [(1153, 2430), (1134, 2442), (1125, 2450), (1138, 2455), (1155, 2451), (1168, 2445), (1192, 2435),
                     (1215, 2436)]),
    # their lines come out from under their pills' lower ends
    ('South Castle', [(578, 932), (499, 1012)]), ('Grand Traverse', [(606, 1139), (600, 1271)]),
]
TRIMS = [
    ((1333, 1300), (1270, 1388)),  # Upper Robinson's, on along Midway's line
    ((1257, 2327), (1153, 2430)),  # Park Avenue's dots, across the hairpin
]
# runs drawn as two lines side by side: their feet (P-Chutes, Audacious) and tops (P-Chutes, Lower
# Golden Horn) are apart
GAPS = [('P-Chutes', (1111, 2438)), ('P-Chutes', (1073, 2327)), ('Lower Golden Horn', (916, 2451)),
        ('Audacious', (1046, 2484))]
