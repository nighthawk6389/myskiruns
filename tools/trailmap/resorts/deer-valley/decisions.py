"""Naming decisions settled on crops, keyed by points in map px (work/deer-valley/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py deer-valley add` records new ones.

The crops: piece sheets (tools/trailmap/piece_sheet.py, each piece alone in magenta with the names around it, tagged
with the interactive map's trail covering it: `vicomap.py check`), the interactive map's own lines drawn over the
map (`vicomap.py show`), and zoomed grid crops (grid_crop.py). The interactive map (resorts-interactive.com map 1815)
draws this map's strokes again, grouped by trail name: where it names a piece, the crop was read for the name printed
along or at the end of that line.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # Flagstaff (sheets s_0, s_1, v1.png: the interactive map's Bluebell, Lily, Silver Buck and Mountain Daisy over
    # the map): the blue line from the summit down the lift to Bluebell's first label; the line from Bluebell's square
    # on past Lower Lily's junction to the lift base (the interactive map's Bluebell; Lower Lily's line joins it);
    # the blue line from the Quincy Express base to Hidden Treasure's label (the green one beside it is Mountain
    # Daisy's), twice; Peeler's, Star Gazer's and Three Ply's lines from the Mountain Daisy junction down to their
    # symbols, Square Deal's from the lift base to its diamond
    ((3716, 726), 'Bluebell'),
    ((4055, 1332), 'Bluebell'),
    ((3620, 972), 'Hidden Treasure'),
    ((3527, 917), 'Hidden Treasure'),
    ((3654, 1077), 'Peeler'),
    ((3765, 1067), 'Star Gazer'),
    ((3533, 1136), 'Three Ply'),
    ((3569, 1001), 'Square Deal'),
    # Empire Canyon and Lady Morgan (s_0-s_3, v2.png, v5.png): Magnet's line from its diamond up to the lift, and on
    # from its name's start to Lower Magnet's diamond; Lucky Jack's from its circle to the lift base; the line from
    # the Empire Canyon base east to Nugget's (the interactive map's Walker, which runs on down the slow road past
    # Walker's name); Pearl's hairpin from its name's start down to its second name by the lift base (new in 2026-27;
    # c.png), Webster's from the fork above that name down to its own and Walker's from its far side (as OpenStreetMap
    # has the three); Dakota's blue line from the lift to Pearl's; Custer's from the road to its circle; Buckeye's,
    # Conviction's, Domingo's and Orion's from their symbols to the lift and the summit
    ((4846, 1049), 'Magnet'),
    ((4558, 1121), 'Magnet'),
    ((4229, 1020), 'Lucky Jack'),
    ((4388, 1023), 'Walker'),
    ((4500, 1080), 'Webster'),
    ((4598, 1031), 'Pearl'),
    ((4607, 927), 'Dakota'),
    ((4212, 1282), 'Custer'),
    ((4730, 779), 'Buckeye'),
    ((5185, 549), 'Conviction'),
    ((5132, 582), 'Domingo'),
    ((5181, 530), 'Orion'),
    # Silver Lake and Bald Eagle (s_2, s_5-s_8, v_sunrise.png, c6.png): Trainer's line by its name; Wizard's and
    # Ottobahn's from their squares down to the lift base; Sunrise's line from Silver Lake across the lifts to the
    # junction by Silver Link's square, the stub from there to the road, down across the Bald Eagle summit and on
    # past Rising Star's name (the interactive map's Sunrise, all of it; Silver Link's line leaves the junction down
    # along its own name); Rising Star's from the road to its name, Roamer's from Rising Star's square to its own, Big
    # Stick's from the road by Roamer's square to its own; Solid Muldoon's two lines (the blue one under the Bald Eagle
    # summit, the green one from the junction above Wide West down to its circle, then on to Little Stick's junction)
    ((3220, 1442), 'Trainer'),
    ((2705, 1344), 'Wizard'),
    ((3061, 1385), 'Ottobahn'),
    ((3163, 1494), 'Sunrise'),
    ((3051, 1545), 'Sunrise'),
    ((2804, 1613), 'Sunrise'),
    ((2726, 1685), 'Sunrise'),
    ((2751, 1698), 'Rising Star'),
    ((2795, 1761), 'Roamer'),
    ((2920, 1798), 'Big Stick'),
    ((3027, 1659), 'Solid Muldoon'),
    ((2921, 2477), 'Solid Muldoon'),
    ((2913, 2387), 'Solid Muldoon'),
    # Bald Eagle's lower slopes and Snow Park (s_2, s_3, s_7, s_10): Deer Hollow's long line from Gnat's Eye down to
    # the base; the stub between Success's name and Little Bell's; White Owl's black line past its two-line name;
    # Last Chance's from the road down to the boundary; Dew Drop's from under its name down to Last Chance's; Crescent's
    # and Cascade's from their symbols to the lift base and to Deer Hollow
    ((2643, 2660), 'Deer Hollow'),
    ((3134, 1804), 'Little Bell'),
    ((3321, 2188), 'Last Chance'),
    ((3195, 2304), 'Dew Drop'),
    ((2077, 3141), 'Crescent'),
    ((2379, 2913), 'Cascade'),
    # Bald Mountain (s_3, s_4, s_8, s_9): Evergreen's, Ruins of Pompeii's, Tycoon's, Blue Ledge's and Grizzly's lines
    # from the summit to their symbols; Edgar's Alley's from Stein's Way's diamond down past Perseverance's line to
    # its square, and its link from Stein's Way lower down (the interactive map's Edgar's Alley, four pieces);
    # Perseverance's from its bowl to its square; Rattler's from its diamond to the lift base; Morning Star's,
    # Paradise's and Free Thinker's from their diamonds up to the Mayflower Bowl traverse; Finis's from its diamond
    # down to Tycoon's square
    ((2445, 943), 'Evergreen'),
    ((2510, 722), 'Ruins of Pompeii'),
    ((2522, 868), 'Tycoon'),
    ((2464, 699), 'Blue Ledge'),
    ((2471, 730), 'Grizzly'),
    ((2248, 821), "Edgar's Alley"),
    ((2289, 847), "Edgar's Alley"),
    ((2290, 771), "Edgar's Alley"),
    ((2099, 1146), "Edgar's Alley"),
    ((2329, 777), 'Perseverance'),
    ((2642, 1368), 'Rattler'),
    ((2095, 799), 'Morning Star'),
    ((1851, 1070), 'Paradise'),
    ((1994, 1037), 'Free Thinker'),
    ((2030, 1307), 'Finis'),
    # Park Peak, Big Dutch and Keetley (s_10-s_13, v3.png, v6.png): Spitfire's and Rebellion's lines down to their
    # diamonds; Nemesis's and Deep Enuf's from Redemption's line to theirs; Free Will's from its square to the lift,
    # Redemption's from its square round to the Reliance junction; Mountain Monarch's from Matchless's square to its
    # own (the interactive map's Mountain Monarch); Mayflower Link's from the Keetley base past its two-line name;
    # Lady of the Lake's long line from the Star junction down to its name (the auto-match gave it to Stein's Way,
    # whose name ends at its top); McHenry's from Sultan Connection's name to its own, and from its name to the East
    # Village base; Exchange's two stubs either side of its name
    ((1121, 1110), 'Spitfire'),
    ((769, 1122), 'Rebellion'),
    ((1964, 391), 'Nemesis'),
    ((2411, 303), 'Deep Enuf'),
    ((2695, 292), 'Redemption'),
    ((2658, 310), 'Free Will'),
    ((1263, 1143), 'Mountain Monarch'),
    ((1569, 1395), 'Mayflower Link'),
    ((1507, 1509), 'Lady of the Lake'),
    ((2213, 1626), 'McHenry'),
    ((664, 2099), 'McHenry'),
    ((1676, 721), 'Exchange'),
    # Jordanelle (s_7): its line from the gondola's base down to its first name, and from Mountaineer's down to its
    # third name's square
    ((1066, 2976), 'Jordanelle'),
    ((2198, 2536), 'Jordanelle'),
    # Pioche (v3.png): Minnow's line from the end of Viola's second name down the east side (the interactive map's
    # Minnow: Viola's own line runs under the lift to that name); Dispute's black stub from Niagara's line to its
    # diamond (1.68 pt)
    ((1542, 2261), 'Minnow'),
    ((1528, 2312), 'Dispute'),
    # the four strokes cut in two (CUTS below), a point on each part
    ((3333, 679), 'Trump'),
    ((3126, 942), 'Ontario'),
    ((2865, 2091), 'Champion'),
    ((2886, 2040), "Know You Don't"),
    ((3089, 528), 'Clipper'),
    ((3030, 645), 'Golden Age'),
    ((986, 1875), 'Lady of the Lake'),
    ((898, 1963), 'All Right'),
    ((1551, 701), 'Persistance'),
    # f.png: the blue link from the Mountain Daisy junction down to where Lily and Silver Buck meet: no name printed
    # along it and no trail on it in the interactive map, but Silver Buck's names stand at both its ends and
    # OpenStreetMap runs Silver Buck along it
    ((3784, 1093), 'Silver Buck'),
    # f.png: Kimberly's stroke crosses Little Stick's and goes on to Big Stick's squares (CUTS): Big Stick's from there
    ((2723, 1895), 'Kimberly'),
    ((2800, 2125), 'Big Stick'),
    # the 2026-27 map (q1.png, b1.png, p3.png): Dream's and Green Monster's parts of one stroke (CUTS), Free Will's and
    # Redemption's of another; the blue line from the Reliance junction round into Age of Reason's; Catch All's from its
    # diamond to the Revelator base; Olive Branch's west of the road (b1.png)
    ((2775, 484), 'Dream'),
    ((2499, 584), 'Green Monster'),
    ((2450, 268), 'Free Will'),
    ((2258, 268), 'Redemption'),
    ((2659, 363), 'Age of Reason'),
    ((1640, 635), 'Catch All'),
    ((930, 2481), 'Olive Branch'),
    # p4.png: the short line from the Pinyon Express base down into Ontario's, Ontario's last season too
    ((3206, 763), 'Ontario'),
]
UNNAMED = [
    # v5.png: a blue line along the Empire Express, under its lift line, from Solace's line to the Empire Canyon base:
    # no name printed along it, and the interactive map draws no trail there
    ((4511, 933), 'the line along the Empire Express lift: no name printed along it'),
    # b2.png: a blue line across from Nabob's to Keno's above Kebob, no name along it; the interactive map draws no
    # trail there
    ((2872, 1127), 'a link between Nabob and Keno: no name printed along it'),
    # d1.png: the link from Supreme's line down to Pearl's by its name, green and Pearl's until this edition draws it
    # blue: no name printed along it, and none in OpenStreetMap
    ((4683, 908), 'a link between Supreme and Pearl: no name printed along it'),
    # p3.png: Exchange's stub by its circle, off its place on the web export (as Revelator's lift is): traced (TRACED)
    ((1838, 800), "Exchange's stub, slipped on the web export"),
]
CUTS = [
    # s_0 (and `vicomap.py check --along`): one stroke from Trump's name down through the lift-base junction on to
    # Ontario's name: Trump's down to the junction, Ontario's from there
    ((3333, 679), (3264, 738)),
    # s_10: one stroke forks at Little Stick's junction into Champion's line (to its diamond) and Know You Don't's
    ((2865, 2091), (2872, 2010)),
    # s_11, v4.png: one stroke from Clipper's name along the boundary to the Pinyon Express base and back up to Golden
    # Age's name: Clipper's down to the base, Golden Age's from it
    ((3089, 528), (3218, 724)),
    # s_12, e1.png: one stroke from Lady of the Lake's name down to All Right's: Lady of the Lake's as far as its line
    # goes on west, All Right's from there
    ((986, 1875), (907, 1943)),
    # q1.png: one stroke from Dream's circle through the junction with Green Monster's line and on west round Bald
    # Mountain: Dream's down to the junction, Green Monster's from there (this edition swaps the two names above it)
    ((2499, 584), (2791, 495)),
    # b1.png: one stroke from Free Will's name into Redemption's line and on to Redemption's next name (this edition
    # swaps these two names as well)
    ((2258, 268), (2385, 261)),
    # c.png: one stroke from Webster's circle up the hairpin to Pearl's name: Webster's up to the fork by Pearl's second
    # name, Pearl's from there
    ((4500, 1080), (4513, 1016)),
    # f.png: one stroke from Kimberly's name across Little Stick's line to Big Stick's squares
    ((2723, 1895), (2784, 2070)),
]
# p3.png, x1.png: strokes that run on under Exchange's green line: Persistance's own ends where the green starts,
# Catch All's at the fork by Exchange's circle
TRIMS = [
    ((1551, 701), (1650, 703)),
    ((1840, 634), (1766, 659)),
]
# h1.png: Hill Yeah's upper part comes down into Tug of War's line and its lower part leaves it below: the line between
# is Tug of War's. d1.png: Dakota's two parts meet Pearl's line either side of Pearl's name
GAPS = [
    ('Hill Yeah', (564, 1207)),
    ('Dakota', (4740, 980)),
]
TRACED = [
    # c10.png, v11.png: the November image draws Gilt Edge's line, a short green stub from Birdseye's line under the
    # Sterling Express to its name (the October PDF has none; the interactive map draws it): traced on the image
    ('Gilt Edge', [(3013, 1234), (3028, 1229), (3045, 1224)]),
    # p3.png: Exchange's from its circle up to Catch All's line and back to the Revelator base
    ('Exchange', [(1744, 668), (1764, 660), (1750, 658), (1727, 657)]),
    # c.png: the print draws the lower ends of Homeward Bound (from its name to the Sterling Express base) and of
    # Gemini (from its square to Silver Buck's line); the web export doesn't. These are all the lines it lacks
    # (`ink_check.py deer-valley --extra`), with a short green link from Homeward Bound's across the lift that has no
    # name printed along it
    ('Homeward Bound', [(3092, 1059), (3093, 1078), (3095, 1100), (3098, 1122), (3101, 1144), (3102, 1166),
                        (3096, 1188), (3087, 1210), (3084, 1232), (3090, 1254), (3100, 1276), (3113, 1298),
                        (3128, 1320), (3143, 1342), (3157, 1363), (3172, 1384)]),
    ('Gemini', [(3778, 1274), (3789, 1285), (3800, 1297), (3811, 1309), (3823, 1319), (3837, 1328), (3851, 1335),
                (3866, 1341), (3881, 1345), (3889, 1345)]),
]
