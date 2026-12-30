"""Winter Park: the name of every line piece, settled on zoomed crops (was the scratch wp_checked.py).

CHECKED: a point on the piece (map px, 4224 x 3152) -> the name as printed (upper case, curly apostrophes as the PDF
prints them). UNNAMED: a point on the piece -> why it has no name (connectors the map prints no name for). Every piece of
linePolylines.json is under exactly one point of the two (tools/trailmap/piece_points.py finds it). Read by reading.py (the reading and the label-gap stretches), checks/collinear.py and, as `_unnamed`, by
regen.sh into linePolylines.json.

They were keyed by piece id until the 2026-27 map, which draws the same 232 lines, four of them in another order.
The crops that settled them (work/winter-park/reg/r_*.jpg, z*_0.jpg, chutes_0.jpg, with every
piece drawn and tagged id:auto-name) come from checks/zoom.py; the README lists the boxes.
"""
# pieces settled on zoomed crops (reg/r_*.jpg, reg/chutes_0.jpg): point -> name as printed (upper case)
CHECKED = {
    # Easy Way's band (2226, 2905) runs on past the Discovery Park callout to TO VILLAGE WAY, where it meets Village Way
    (1328, 390): "PARRY’S PEEK", (374, 1079): "PARRY’S PEEK", (710, 658): "PARRY’S PEEK", (620, 797): 'FOREVER EVA',
    (1728, 274): 'FORGET-ME-NOT', (1483, 649): 'FORGET-ME-NOT', (1565, 690): 'JUNIPER', (1264, 611): 'CALYPSO',
    (1394, 760): 'PAINTBRUSH',
    (1150, 497): 'KINNIKINNIC', (1147, 774): 'KINNIKINNIC', (1101, 791): "WILLETT’S WAY",
    (1085, 513): "WILLETT’S WAY", (941, 797): 'JOHNSTONE JUNCTION',
    (1643, 680): 'LARKSPUR', (1849, 414): 'LARKSPUR', (1655, 742): 'SKY PILOT', (1867, 557): 'SKY PILOT',
    (1675, 805): 'FIREBERRY GLADE', (2004, 624): 'FIREBERRY GLADE',
    (1918, 781): 'LUPIN', (1903, 392): 'VILLAGE WAY', (2084, 781): 'VILLAGE WAY', (2388, 1281): 'VILLAGE WAY',
    (1955, 246): 'VASQUEZ CIRQUE ACCESS', (2620, 307): 'VASQUEZ CIRQUE ACCESS', (2114, 486): 'BELLE FOURCHE',
    (2534, 652): 'BELLE FOURCHE',
    (2612, 658): 'UPPER EGRESS', (2682, 598): "100’S", (2706, 615): 'ROLLOVER', (2825, 622): 'ELDORADO',
    (476, 1175): 'EDELWEISS', (1403, 850): 'EDELWEISS', (926, 904): 'EDELWEISS', (1104, 948): 'BLUEBELL',
    (539, 1179): 'BLUEBELL',
    (1117, 986): 'COLUMBINE', (830, 1100): 'COLUMBINE', (1156, 1059): 'ROUNDHOUSE', (858, 1138): 'ROUNDHOUSE',
    (585, 1292): 'ROUNDHOUSE',
    (924, 1190): 'TRESTLE', (691, 1459): 'TRESTLE', (1154, 1150): 'BETTER NOT', (1096, 1155): 'KEY HOLE',
    (1082, 1188): 'HOLE-IN-THE-WALL',
    (1077, 1222): 'AWE CHUTE', (1065, 1246): "BALDY’S", (1055, 1287): "JEFF’S", (1016, 1367): 'DERAILER',
    (946, 1985): 'DERAILER',
    (1670, 870): 'PRIMROSE', (1846, 868): 'PRIMROSE', (1299, 1066): 'ROLLINS RIDGE', (1302, 1104): 'SLEEPER',
    (1331, 1395): 'SLEEPER',
    (1206, 1495): 'FREERIDERS', (1500, 1005): 'SIDE TRACK', (1540, 998): 'WHISTLESTOP', (1883, 1255): 'WHISTLESTOP',
    (1990, 1052): 'SWITCHYARD',
    (1884, 1129): 'LONESOME WHISTLE', (2240, 1224): 'LONESOME WHISTLE', (2083, 948): 'THUNDERBIRD TRAVERSE',
    (2554, 975): 'THUNDERBIRD TRAVERSE',
    (2281, 805): 'THUNDERBIRD', (2858, 978): 'THUNDERBIRD', (2391, 731): 'LEFT HAND', (2704, 793): 'LEFT HAND',
    (2482, 731): 'BLACK COAL', (2733, 841): 'BLACK COAL',
    (2452, 756): 'MEDICINE MAN', (2770, 892): 'MEDICINE MAN', (2423, 780): 'LITTLE RAVEN',
    (2690, 918): 'LITTLE RAVEN', (2927, 1020): 'SHARP NOSE', (3099, 1090): 'SHARP NOSE',
    (2932, 1047): 'EAGLE WIND', (3139, 1159): 'EAGLE WIND', (3069, 1016): 'UPPER EGRESS',
    (3624, 1476): 'LOWER EGRESS', (2985, 897): 'WATERFALL', (3276, 849): 'MRC',
    (3013, 1322): 'GUNBARREL', (534, 1687): 'CORONA WAY', (874, 1445): 'CANNONBALL', (595, 1605): 'CANNONBALL',
    (886, 1503): 'LONG HAUL', (627, 1665): 'LONG HAUL',
    (842, 1577): 'SHORT HAUL', (845, 1681): 'BRAKEMAN', (591, 1793): 'BRAKEMAN', (612, 1893): 'COUPLER',
    (819, 1765): 'BOILER', (863, 1731): "NEEDLE’S EYE",
    (905, 2012): "NEEDLE’S EYE", (1029, 1448): 'RAILBENDER', (1055, 1800): 'RAILBENDER',
    (1174, 1525): 'PHANTOM BRIDGE', (1360, 1909): 'SUPER GAUGE TRAIL',
    (1453, 1717): 'RAINBOW CUT', (1539, 1634): 'LOWER ARROWHEAD LOOP', (1544, 2044): 'LOWER ARROWHEAD LOOP',
    (1634, 1266): 'UPPER ARROWHEAD LOOP',
    (1650, 1321): 'GOLDEN SPIKE', (1678, 1675): 'GOLDEN SPIKE', (1676, 1317): 'STERLING WAY',
    (1754, 1575): 'STERLING WAY', (1699, 1874): 'MARY JANE', (1956, 1448): 'MARY JANE', (1879, 1327): 'MARY JANE',
    (1913, 1501): 'GANDY DANCER', (1911, 1566): 'SOBER ENGLISHMAN',
    (1478, 1287): 'SUPER GAUGE TRAIL', (1625, 1419): 'IRON HORSE TRAIL', (1235, 1208): 'FREERIDERS',
    (1772, 1850): 'DRUNKEN FRENCHMAN', (1987, 1549): 'DRUNKEN FRENCHMAN', (2163, 1482): 'HOOKUP',
    (2413, 1471): 'HOOKUP', (2110, 1502): 'DORMOUSE', (2356, 1699): 'MARCH HARE',
    (2082, 1715): 'SOBER ENGLISHMAN', (2228, 1663): 'WHISTLESTOP', (2689, 1591): 'WHISTLESTOP',
    (2329, 1542): 'JABBERWOCKY', (2638, 1642): 'JABBERWOCKY', (2734, 1718): 'JABBERWOCKY',
    (2296, 1585): 'WHITE RABBIT', (2410, 1647): 'WHITE RABBIT', (2711, 1801): 'WHITE RABBIT', (2300, 1804): 'CRANMER',
    (2365, 2432): 'CRANMER', (2457, 2128): 'CRANMER', (2360, 1820): 'CRANMER',
    (2215, 1872): 'OUTRIGGER TRAIL', (2135, 1920): "RETTA’S RUN", (2066, 1932): "BRADLEY’S BASH",
    (1974, 2000): 'BALCH', (1993, 1868): 'HUGHES', (2643, 1894): 'MARCH HARE',
    (2703, 1414): 'GUNBARREL', (2727, 1553): 'VILLAGE WAY', (2735, 1491): 'LONESOME WHISTLE',
    (3079, 1725): 'LONESOME WHISTLE',
    (2827, 1714): 'CHESHIRE CAT', (2959, 1808): 'CHESHIRE CAT', (3106, 1997): 'CHESHIRE CAT', (3089, 1369): 'GAMBLER',
    (3101, 1664): 'GAMBLER', (3152, 1378): 'WILD SPUR TRAIL',
    (3310, 1636): 'WILD SPUR TRAIL', (3133, 1406): 'ACES AND EIGHTS', (3239, 1396): 'SUNDANCE',
    (3625, 1710): 'SUNDANCE', (3366, 1429): 'STAGECOACH', (3410, 1737): 'QUICKDRAW',
    (3652, 1860): 'QUICKDRAW', (3435, 1836): 'SHOOTOUT', (3309, 1863): 'BUCKAROO', (3278, 1927): 'CHUCK WAGON',
    (3188, 1985): 'CHUCK WAGON',
    # auto-matched and/or grouped with the name in the PDF's own object order, seen on the crops
    (2910, 1964): 'WHITE RABBIT', (3188, 2207): 'WHITE RABBIT', (3871, 2346): 'WAGON TRAIN',
    (2874, 2222): 'VISTA DOME', (2226, 2905): 'EASY WAY', (1967, 2970): 'VILLAGE WAY',
    (1586, 2954): 'VILLAGE WAY', (1800, 2814): 'VILLAGE WAY', (2541, 2184): 'VILLAGE WAY',
    (2245, 2378): 'VILLAGE WAY', (2814, 1885): 'VILLAGE WAY', (2632, 2155): 'VILLAGE WAY',
    (1703, 3064): 'TURNPIKE', (2198, 2967): 'TURNPIKE', (3275, 2365): 'TIN HORN', (3538, 2354): 'TIN HORN',
    (3352, 1665): 'SUNDANCE', (3660, 1621): 'STAGECOACH', (1114, 1861): 'SLEEPER',
    (974, 1342): 'RUNAWAY', (961, 1374): 'RUNAWAY', (2189, 2235): "RETTA’S RUN", (3023, 2287): 'RENDEZVOUS',
    (1403, 2087): 'RAINBOW CUT', (2310, 2193): 'OUTRIGGER TRAIL',
    (1344, 2237): 'MARY JANE', (1743, 2188): 'LITTLE PIERRE', (1650, 2453): 'LITTLE PIERRE',
    (1415, 2842): 'LARRY SALE', (1797, 2557): 'LARRY SALE', (1833, 2581): 'LARRY SALE',
    (3148, 2535): 'JACK KENDRICK', (2633, 2677): 'JACK KENDRICK', (1266, 2825): 'LOWER HUGHES',
    (1665, 2509): 'LOWER HUGHES', (1514, 2442): 'HUGHES', (1602, 2217): 'HUGHES',
    (1819, 2089): 'HUGHES', (1777, 1770): 'GANDY DANCER', (2868, 2380): 'ENGELDIVE', (2655, 2479): 'ENGELDIVE',
    (2872, 2678): 'EASY WAY', (2512, 2748): 'EASY WAY',
    (2135, 2640): 'DOGPATCH', (2246, 2529): 'DOGPATCH', (773, 1787): 'COUPLER', (1191, 2407): 'CORRIDOR',
    (1140, 2768): 'CORRIDOR', (808, 2061): 'CORONA WAY',
    (2938, 2350): "BUTCH’S BREEZEWAY", (2621, 2641): "BUTCH’S BREEZEWAY", (3568, 2161): 'BUCKAROO',
    (2054, 2318): "BRADLEY’S BASH", (3862, 2241): 'BIG VALLEY',
    (3739, 1810): 'BIG VALLEY', (1946, 2327): 'BALCH', (2451, 2546): 'ALLAN PHIPPS', (2579, 2264): 'ALLAN PHIPPS',
    (3162, 1729): 'ACES AND EIGHTS',
    (2790, 2257): 'OVER ‘N’ UNDERWOOD', (1711, 2890): 'LOWER PARKWAY', (3135, 2057): 'LONESOME WHISTLE',
    (3011, 1983): 'JABBERWOCKY', (1966, 1836): 'OUTHOUSE', (1715, 1994): 'OUTHOUSE',
}
UNNAMED = {
   
    (2768, 1764): 'black dashed connector (advanced-intermediate symbol) from Cheshire Cat down to the Village Way band; no name printed',
    (2804, 1841): 'the same dashed connector, below its symbol',
   
    (2942, 1968): 'black dashed stretch (advanced-intermediate symbol) below Jabberwocky; the PDF groups it with 0 and 1, not with a name',
   
    (535, 1291): 'short black arrow with an advanced-intermediate symbol at the bottom of Roundhouse; no name printed',
}
