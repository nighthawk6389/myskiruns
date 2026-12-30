"""Breckenridge pieces settled on zoomed crops (reg/*.jpg): a point on the piece -> its name as printed
(scratch: br_checked.py).

CHECKED names a piece where match.py found no name, several, or the wrong one; UNNAMED records the pieces that are
real lines the map prints no name for (connectors, catwalks, exits), with what each is: aggregate_readings.py hides
them (linePolylines.json's _unnamed). reading.py applies both. Keys are points on the piece, in map px (4374x2535),
the ones farthest from any other piece (common.py's piece_at finds the piece): ids change with every edition. The
ids in the comments are the 2025-26 PDF's.

The crops cited (in the work folder) are re-rendered by checks/crops.sh: reg/<name>_<k>.jpg by checks/zoom.py
(every piece tagged id:auto-name on the map image), f_*.png by checks/fine.py (chosen pieces numbered at both
ends), c_*.png by checks/crop.py (the PDF alone).
"""
CHECKED = {
    # Peak 10 west (reg/p10_0.jpg, c_p10.png)
    (191, 970): 'Mustang', (272, 920): 'Mustang', (411, 888): 'Mustang', (320, 949): 'Dark Rider', (239, 1027): 'Dark Rider', (391, 932): 'Dark Rider',
    (328, 999): 'Blackhawk', (256, 1087): 'Blackhawk', (136, 1171): 'Elan', (86, 1205): 'Elan', (173, 1129): 'Trinity', (209, 1274): 'Trinity', (164, 1258): 'Quiver', (113, 1322): 'Quiver',
    (59, 1285): 'Flapjack', (256, 1399): 'Flapjack', (317, 1480): 'Flapjack', (407, 1017): 'Cimarron', (300, 1203): 'Cimarron', (351, 1346): 'Bronc', (297, 1382): 'Bronc',
    (407, 1198): 'Doublejack', (391, 1426): 'Doublejack', (496, 1000): 'Centennial', (441, 1450): 'Centennial', (528, 831): 'Crystal', (504, 1203): 'Crystal',
    (530, 1274): 'Grits', (560, 1323): 'Grits',
    # Peak 10 east / Peak 9 top (reg/z_corsair_0.jpg, reg/z_sizzler_0.jpg)
    (591, 824): 'Spitfire', (720, 918): 'Spitfire', (621, 950): 'Corsair', (559, 908): 'Corsair', (689, 1009): 'Corsair', (947, 885): 'Sizzler', (873, 945): 'Sizzler',
    (883, 890): 'Upper Lehman', (1060, 799): 'Cashier',
}
CHECKED.update({
    # Peak 6 chutes (reg/pb_0.jpg): each name's line above and below its text
    (3402, 442): 'Epiphany', (3394, 548): 'Epiphany', (3420, 425): 'E.S.P', (3428, 472): 'E.S.P', (3445, 423): 'Contact', (3467, 519): 'Contact', (3440, 356): 'Savor', (3474, 443): 'Savor',
    (3473, 361): 'Whiff', (3501, 483): 'Whiff', (3508, 371): 'Behold', (3529, 467): 'Behold', (3556, 391): 'Echo', (3555, 447): 'Echo', (3626, 378): 'Felicity', (3556, 546): 'Felicity',
    (3660, 333): 'Rapture', (3644, 418): 'Rapture', (3678, 387): 'Yugen', (3658, 448): 'Yugen', (3712, 343): 'Sublime', (3654, 501): 'Sublime', (3742, 330): 'Irie', (3724, 408): 'Irie',
    (3758, 369): 'Chi', (3742, 431): 'Chi', (3345, 387): 'Respite', (3815, 424): 'Bliss', (3678, 598): 'Bliss',
    # Peak 9 north chutes (reg/zz_chutes9_0.jpg, c_chutes9.png): line into the symbol, the name, line on past it
    (1485, 557): 'Double Barrel', (1529, 545): 'Double Barrel', (1538, 562): 'Way Out', (1645, 490): 'Way Out', (1499, 662): 'Quandary', (1572, 576): 'Quandary',
    (1534, 635): 'Too Much', (1601, 581): 'Too Much', (1517, 683): 'Solitude', (1577, 619): 'Solitude', (1546, 690): 'Lobo', (1582, 650): 'Lobo', (1529, 736): 'Hombre', (1613, 659): 'Hombre',
    (1566, 726): 'Amen', (1641, 674): 'Amen', (1576, 744): 'No Name', (1670, 680): 'No Name', (1589, 763): 'Snowbirds', (1696, 689): 'Snowbirds',
    # Peak 8 north side (reg/pb_1.jpg)
    (1801, 321): 'Wacky’s Chute', (1803, 462): 'Wacky’s Chute', (1879, 321): 'Zoot Chute', (1834, 418): 'Zoot Chute', (2016, 294): '9 Lives', (1948, 417): '9 Lives',
    (2000, 374): 'Easy Street', (1901, 637): 'Alpine Alley', (2005, 630): 'Alpine Alley', (1969, 684): 'Alpine Alley',
})
CHECKED.update({
    # Peak 7/8 bowls (reg/pb_2.jpg)
    (2417, 632): 'White Crown', (2520, 669): 'White Crown', (2463, 586): 'Forget-Me-Not', (2347, 661): 'Ptarmigan', (2438, 693): 'Ptarmigan', (2265, 669): 'Pika', (2377, 737): 'Pika',
    # Contest and Horseshoe Bowls (reg/pb_3.jpg)
    (1837, 828): 'King', (1866, 873): 'King', (1876, 828): 'Queen', (1914, 870): 'Queen', (1917, 810): 'Joker', (1952, 844): 'Joker', (1901, 767): 'Stampede', (1936, 749): 'Mule',
    (1973, 785): 'Mule', (1968, 736): 'Rustler', (2007, 786): 'Rustler', (2023, 720): 'Outlaw', (2051, 776): 'Outlaw', (2070, 685): 'Brill’s Thrill', (2084, 776): 'Brill’s Thrill',
    (2132, 656): 'Eagle’s Nest', (2126, 772): 'Eagle’s Nest', (1770, 765): 'Psychopath', (1840, 683): 'Upper 4 O’Clock', (1802, 875): 'Upper 4 O’Clock', (1705, 760): 'Adios',
    (2075, 557): 'Imperial Ridge',
})
CHECKED.update({
    # E-Chair runs (f_echair.png): labels are drawn in the line ("-symbol name-"); where a name sits beside a
    # line instead, the line belongs to the name it runs into (Hades and Purgatory have no line of their own)
    (1149, 787): 'E Lift Line', (1234, 863): 'E Lift Line', (1375, 976): 'E Lift Line', (1215, 893): 'Tom’s Mom', (1389, 932): 'Tom’s Mom', (1183, 905): 'Tom’s Baby',
    (1279, 939): 'Tom’s Baby', (1205, 957): 'Inferno', (1315, 981): 'Inferno', (1140, 978): 'Devil’s Crotch', (1432, 1051): 'Devil’s Crotch', (1307, 1078): 'Mine Shaft',
    (1401, 1095): 'Mine Shaft',
})
CHECKED.update({
    # Peak 6 (reg/pb_5.jpg, reg/pb_6.jpg): Intuition's dashed catwalk on to Barton Breezeway; Delirium's three upper
    # fingers; the stretch below Bliss's symbol is Bliss (Deja Vu's label has its own stub)
    (4212, 728): 'Intuition', (3397, 690): 'Delirium', (3374, 718): 'Delirium', (3371, 781): 'Delirium', (3678, 598): 'Bliss',
})
CHECKED.update({
    # Peak 7 base (f_pb7.png): Claimjumper's upper part branches from Lower Forget-Me-Not and crosses Columbine
    (2603, 972): 'Claimjumper',
})
CHECKED.update({
    # Peak 8 below the bowls (reg/pb_8.jpg, reg/pb_9.jpg): Little Johnny's two upper branches
    (2171, 989): 'Little Johnny', (2143, 1049): 'Little Johnny',
})
CHECKED.update({
    # Peak 9 middle (reg/pb_10.jpg, reg/pb_11.jpg, reg/z_p9mid_0.jpg): Lower Peerless is blue and starts at the
    # Peak 8 Transfer catwalk; Gold King continues to the C-Chair base; American runs on into its park
    (1199, 1337): 'Lower Peerless', (1177, 1453): 'Lower Peerless', (1260, 1660): 'Lower Peerless', (1294, 1531): 'Gold King', (1250, 1154): 'Gold King',
    (1129, 1271): 'American', (1282, 1302): 'Peak 8 Transfer', (1376, 1338): 'Peak 8 Transfer',
})
CHECKED.update({
    # Peak 6 base (reg/pb_12.jpg): Lost Horizon, from Horizon Hut down to the Zendo Chair base
    (3653, 1180): 'Lost Horizon', (3393, 1366): 'Lost Horizon',
})
CHECKED.update({
    # Peak 8 SuperConnect (reg/pb_13.jpg): Sawmill runs on past its subtitle "Easiest Way to Peak 9" to the mid-load station
    (1581, 1365): 'Sawmill',
})
CHECKED.update({
    # Peak 9 base (f_p9base_a.png, f_p9base_b.png, reg/q_1.jpg): Frontier's upper part; A Chair Line and Eldorado run
    # on to King's Way; Silverthorne is the trunk along the
    # Quicksilver SuperChair; Lower Sundown starts below Sundown; Bonanza runs on across Lower American (c_cashier.png:
    # Cashier is complete without it: 139, label, 138, then green 137, label, 136)
    (592, 1703): 'Frontier', (869, 1931): 'A Chair Line', (919, 1954): 'Eldorado', (963, 1605): 'Bonanza', (1030, 2343): 'Silverthorne', (989, 1858): 'Lower Sundown',
})
CHECKED.update({
    # Peak 8 base (reg/q_3.jpg, f_p8base.png): Trygve's runs on past its label to the base
    (2022, 1689): 'Trygve’s',
})
CHECKED.update({
    # (f_wire.png, f_rdv.png, f_140.png): Wirepatch crosses the Peak 6 Parkway catwalk and runs on; Southern Cross
    # runs on under the Rendezvous label down to Tunnel; Country Boy's tail past the green line it crosses
    (2992, 1519): 'Wirepatch', (1573, 1105): 'Southern Cross', (606, 1535): 'Country Boy',
})
CHECKED.update({
    # piece 250 cut where Lowest 4 O'Clock leaves it (split_pieces.py): Lower 4 O'Clock above, Gondola Ski Back below
    (1834, 1852): 'Lower 4 O’Clock', (1913, 2098): 'Gondola Ski Back',
})
CHECKED.update({
    # the lead-in stubs under 4 pt (regen.sh's second extraction pass, 2026-10-07), each on stubs/<id>.png
    # (checks/stubs.py): the line drawn into a name's symbol or out of its last letter ("-symbol name-")
    (1479, 1041): 'Frosty’s Freeway',  # from its diamond down to the Tunnel catwalk
    (1556, 910): 'Frosty’s Freeway',  # from its last letter up to the catwalk from the 6-Chair top
    (1450, 1549): 'Sawmill',           # between SAWMILL and its subtitle "Easiest Way to Peak 9"
    (971, 1946): 'King’s Way',        # from its last letter into Lower Sundown's line
    (2714, 664): 'Y-Chute',           # on down from the Y of its upright label
    (3625, 721): 'Deja Vu',           # from the bottom of Bliss's line into its last letter
    (1301, 896): 'Tom’s Mom',         # from the end of the closure line beside E Lift Line into its double diamond
    (1968, 819): 'Stampede',          # from its last letter to the catwalk along the foot of Contest Bowl
    # Frosty's Freeway's second line, from its diamond up to the catwalk's far end beside the label: drawn right
    # after the two stubs (drawing order 109, 110, then 16, between Snowbirds' and Lobo's pairs: stubs/seq_of.json).
    # match.py named it while the stub was missing; with the stub it only reaches the name through it.
    (1535, 994): 'Frosty’s Freeway',
})
UNNAMED = {
    (1828, 981): 'blue line from under the Vista Haus sign down the right branch of the easiest-route band to the top of Springmeier; no name printed (f_vista.png)',
    (2568, 1521): 'blue feeder from Claimjumper across to Fort Mary B below its label; no name printed',
    (1171, 694): 'black dashed access path from the gate by Little Burn up toward Windows (a bowl drawn with no line)',
    (1464, 1823): 'green connector from the C-Chair base to the Snowflake lift mid-load station; no name printed',
    (1766, 2154): 'green connector from the Snowflake lift base to Lowest 4 O’Clock; no name printed',
    (2080, 1601): 'blue exit from the bottom of the Freeway Terrain Park to the FIVE SuperChair base (the park itself is an orange band)',
    (1008, 1530): 'short green connector from the end of Lower American down toward Lower Sundown; no name printed',
    (1649, 1288): 'green dashed catwalk from beside the Peak 8 SuperConnect mid-load station toward Lower 4 O’Clock; no name printed',
    (1634, 1382): 'the solid green line it becomes, down to Lower 4 O’Clock',
    (1287, 1208): 'short blue connector from Gold King across to Volunteer where Shock begins; no name printed',
    (2677, 1063): 'blue connector from Pioneer down across the Columbine catwalk toward Claimjumper; no name printed',
    (2623, 1101): 'the same connector below the catwalk',
    (2309, 1030): 'black run-out below Cucumber Bowl, from the Columbine catwalk to the top of Duke’s Run; no name printed',
    (2307, 578): 'black dashed catwalk between the two gates across the top of North Bowl; no name printed',
    (2274, 874): 'black dashed catwalk along the foot of Contest and Horseshoe Bowls; no name printed',
    (1722, 587): 'black dashed catwalk from the Peak 9 chutes gate toward the Imperial SuperChair base; no name printed',
}
