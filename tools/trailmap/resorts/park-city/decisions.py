"""Naming decisions settled on crops, keyed by points in map px (work/park-city/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py park-city add` records new ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # pc/zoom/sunrise_top.jpg: Sunrise's dashed line above the cut where Raptor Way's arc meets it
    ((2930, 1544), 'SUNRISE'),
    # audit, osm_lr_280.png, willow.jpg: the dashed line from behind the Rip Cord sign to the Canyons base is Willow Draw's run-out (its solid line ends at the sign's far side; OpenStreetMap's Willow Draw runs on to the base); Lookout Ridge, Outlaw and Sixes end on it
    ((3068, 1840), 'WILLOW DRAW'),
    # audit (pc/zoom/*, PDF strokes in drawing order (allstrokes.py), OpenStreetMap (osmcheck.py)): Silverado's black line goes on below its name to the Eagle junction (the Silverado Bowl oval has no line); Chrome Alley's line from its symbol up to Upper White Pine's name's end (its arrow points that way; drawn right before Chrome Alley's own stroke); the branch from Red Fox's line ending between the Red Fox and Hawkeye symbols (drawn with Red Fox's strokes; Hawkeye's own line is the one from Buckeye's); Sundog's line on below its symbol to where the blue runs meet (OpenStreetMap's Sundog runs there; 10th Mountain is printed in an oval); the line from Upper Crowning Glory's name's end to Middle Crowning Glory's symbol (Mystic Pines is printed in an oval); Panorama's dashed line on below its second name to the Dreamscape base (OpenStreetMap's Panorama runs there; McDonalds Meadow's line ends at it); Blaster's line from Belmont's down behind the Adventure Alley sign (drawn with Blaster's strokes)
    ((3162, 1476), 'SILVERADO'),
    ((1740, 1118), 'CHROME ALLEY'),
    ((688, 432), 'RED FOX'),
    ((610, 402), 'SUNDOG'),
    ((2518, 630), 'UPPER CROWNING GLORY'),
    ((644, 660), 'BLASTER'),
    ((2236, 706), 'PANORAMA'),
    # x_mimi.png, osm_mimi_516.png, c_ob.png: Mimi's Way's line beside its label (small text), from Blaise's Way's turn down to the gondola top (Blaise's Way's own line runs along its label and round the loop; OpenStreetMap's Mimi's Way is this one); the Transitions park's orange line on below its M sign down to Echo's symbol
    ((1588, 992), 'MIMI’S WAY'),
    ((3434, 980), 'TRANSITIONS'),
    # u1-u3, c_rp.png, osm_rp_504.png (and the PDF's drawing order): Copperhead's dashed line between its two labels; at the Red Pine base, the dashed easier way down from the top of the Over and Out lift drawn as one stroke into Sunrise's symbol (Sunrise's; Raptor Way branches off it at its own symbol), the arc from Doc's Run with its arrow onto that route drawn with Raptor Way's strokes (its start), and the line from Doc's Run across the route into Retreat's (drawn with Retreat's); Diablo's from Lookout Ridge into its symbol; Willow Draw's dashed end; Flume's dashed line from the top of the lift into its symbol; Lower Boa's dashed line on from its name along the slow zone
    ((2034, 1536), 'COPPERHEAD'),
    ((2958, 1608), 'SUNRISE'),
    ((2980, 1548), 'RAPTOR WAY'),
    ((3002, 1610), 'RETREAT'),
    ((3274, 1668), 'DIABLO'),
    ((3298, 1792), 'WILLOW DRAW'),
    ((3520, 1558), 'FLUME'),
    ((3726, 1602), 'LOWER BOA'),
    # s3.png, c_486.png, c_pd.png, c_428.png (and the PDF's drawing order): Upper Boa's dashed line from the top of the Super Condor lift into its symbol; Blaise's Way's line on from its name over the rise and down round the gondola station (its arrow points down it); Boogeyman's and Pipe Dream's black lines broken at the village roads, each drawn right after its own strokes; Copperhead's dashed line from Chrome Alley's arrow into its name's end
    ((3998, 824), 'UPPER BOA'),
    ((1642, 1038), 'BLAISE’S WAY'),
    ((2008, 982), 'BOOGEYMAN'),
    ((2026, 1032), 'BOOGEYMAN'),
    ((1916, 936), 'PIPE DREAM'),
    ((1844, 1206), 'COPPERHEAD'),
    # s1.png, s2.png (and the PDF's drawing order): at the top of the Ninety-Nine 90 lift, Red Pine Road's dashed line from the lift top into its symbol, Grande's and Deschutes' black stubs from the lift top into their double diamonds; Snow Dancer's line on below its symbol to where Badger's Bypass leaves it and on (solid) down to the Saddleback base; Flying Salmon's from Snow Dancer's line past the Adventure Alley sign into its name's end
    ((2892, 724), 'RED PINE ROAD'),
    ((2890, 728), 'GRANDE'),
    ((2894, 754), 'DESCHUTES'),
    ((3116, 780), 'SNOW DANCER'),
    ((3060, 1000), 'SNOW DANCER'),
    ((3180, 682), 'FLYING SALMON'),
    # r1.png, c_hm_r.png, c_hm_l.png, c_hm_inset.png: in the High Meadow Park inset, Hidden Bear's green line from its symbol down to Mellow Moose's and Snow Dancer's below its symbol; the lines entering the inset from above print no name there (the inset is redrawn, not a copy of the main map, so its lines can't be matched to the main map's)
    ((3740, 148), 'HIDDEN BEAR'),
    ((3428, 336), 'SNOW DANCER'),
    # c_sc1.png, c_sc2.png, q1.png, q2.png, c_ob.png (and the PDF's drawing order): the Super Condor experts' runs are drawn line, name, double diamond, line: each one's line on down-left from its double diamond (Western Boundary, A Chute, Lone Pine and Funnel Cloud across EZ Street, Yard Sale, Sticks & Stones' stub to Spider Monkey); EZ Street's on from its switchback down under the Super Condor lift (its arrow points that way); Boomer's dashed line either side of its name; Mainline's from Upper Mainline's junction down into its name's end
    ((3716, 846), 'WESTERN BOUNDARY'),
    ((3742, 892), 'A CHUTE'),
    ((3694, 984), 'LONE PINE'),
    ((3738, 942), 'LONE PINE'),
    ((3700, 1024), 'FUNNEL CLOUD'),
    ((3744, 986), 'FUNNEL CLOUD'),
    ((3668, 1160), 'YARD SALE'),
    ((3610, 1266), 'STICKS & STONES'),
    ((3778, 1102), 'EZ STREET'),
    ((3402, 1338), 'BOOMER'),
    ((3280, 1206), 'BOOMER'),
    ((3348, 908), 'MAINLINE'),
    # p1.png, p2.png, c_315.png: Whitewater's line on across the road into Cascade's (drawn right after Whitewater's strokes); Apparition's on past the lift's icon box down beside the lift to its base; Cloud 9's black line on past the TOMBSTONE ALLEY label down to the slow zone
    ((2194, 1174), 'WHITEWATER'),
    ((2132, 1082), 'APPARITION'),
    ((2768, 1250), 'CLOUD 9'),
    # c_res1.png, c_res2.png, c_harm3.png, seqarea.py (the PDF draws each run's strokes one after another): in the Canyons village each run is drawn in short strokes broken at the road crossings: Serenity's from its symbol down to Lower Harmony's dashed route; Showcase's from Serenity's symbol down into its own and on past its name to Lower Crowning Glory; Sanctuary's from its symbol down to Lower Crowning Glory's line; Lower Crowning Glory's on down to the Sunrise base; Lower Harmony's dashed route between its two HARMONY labels; Twilight's on across the road to the first HARMONY label's symbol, where Whitewater's line starts
    ((2268, 910), 'TWILIGHT'),
    ((2460, 1162), 'LOWER CROWNING GLORY'),
    ((2498, 1278), 'LOWER CROWNING GLORY'),
    ((2474, 930), 'SANCTUARY'),
    ((2458, 1002), 'SANCTUARY'),
    ((2426, 1152), 'SANCTUARY'),
    ((2370, 934), 'SHOWCASE'),
    ((2382, 974), 'SHOWCASE'),
    ((2464, 1106), 'SHOWCASE'),
    ((2324, 942), 'SERENITY'),
    ((2322, 1014), 'SERENITY'),
    ((2338, 1056), 'SERENITY'),
    ((2266, 972), 'LOWER HARMONY'),
    ((2310, 863), 'LOWER HARMONY'),  # (a dash of its line cut short at the road)
    ((2276, 1050), 'LOWER HARMONY'),
    ((2348, 1130), 'LOWER HARMONY'),
    # c_dawn.png, c_dsb.png, o1-o4 (and each piece's stroke in the PDF's drawing order, seq.py; OpenStreetMap's runs, osmcheck.py): Elk Dance's line from its name, broken by the DAWN label's halo, on down to the arrow into Upper Harmony (OpenStreetMap's Elk Dance covers it; it was matched to Upper Harmony's label by its arrow end); Lazy Day's from its name down into Elk Dance's; Backstreet's past the Day Break lift's icon to the Dreamscape base (drawn right after Backstreet's own stroke); Upper Harmony's dashed line on below its second label; OO2's dashed line on from its symbol to Panorama's; Oops' from its name's end down to Backstreet; Sanctuary's from Power Alley down into its name's end; Middle Crowning Glory's from its name's end down across Power Alley to Lower Crowning Glory; Rhapsody's from the Peak 5 base into its name's end
    ((2390, 588), 'ELK DANCE'),
    ((2420, 570), 'LAZY DAY'),
    ((2316, 730), 'BACKSTREET'),
    ((2372, 732), 'UPPER HARMONY'),
    ((2212, 506), 'OO2'),
    ((2240, 610), 'OOPS'),
    ((2480, 804), 'SANCTUARY'),
    ((2566, 708), 'MIDDLE CROWNING GLORY'),
    ((2634, 816), 'RHAPSODY'),
    # n1-n3, t12/t13 tiles: a black line from the Silver Star run across under its lift, through a diamond printed alone, into Ligety Split's line (OpenStreetMap's Ligity Split takes this way); Keystone's second branch down to Jupiter Access; the black line from Fool's Gold's end across Thaynes Canyon into Lite's Out's double diamond; Reaper's line drawn on from its symbol down to the Flat Iron lift (Trance's joins it); Bugle Ridge Bypass's from its name's end up to Pipe Dream; Panorama's dashed line from the top of the Dreamscape lift into its symbol
    ((992, 1498), 'LIGETY SPLIT'),
    ((970, 1508), 'LIGETY SPLIT'),
    ((1130, 430), 'KEYSTONE'),
    ((1274, 804), 'LITE’S OUT'),
    ((1768, 810), 'REAPER'),
    ((1864, 714), 'BUGLE RIDGE BYPASS'),
    ((2054, 570), 'PANORAMA'),
    # l9-l11, c_2.png, c_div.png, c_95.png, l6.png, t20/t21 tiles: Alloy Alley's line under its name past the Adventure Alley sign to the Town lift; Bonanza's from under the Bonanza Express terminal down to the slow zone; Lower Silver Skis' from Homerun's dashed line into its symbol; Erika's Gold's arc from the top of the King Con lift down into its line; Rose Bud's dashed line on to the King Con lift's top
    ((344, 1282), 'ALLOY ALLEY'),
    ((390, 928), 'BONANZA'),
    ((502, 1074), 'LOWER SILVER SKIS'),
    ((746, 1020), 'ERIKA’S GOLD'),
    ((812, 992), 'ROSE BUD'),
    # k490.png, c_stope.png, k373.png: Stope's line on from its name's end to where Turtle Trail's joins it (First Time's below); Dawn's line from the top of the Day Break lift down along it into its symbol (Elk Dance's starts beside the lift's top, along its name)
    ((598, 1482), 'STOPE'),
    ((2332, 504), 'DAWN'),
    # l1-l4, m1-m4 (crops of map.png, pieces drawn on): Georgeanna's dashed line from above into its symbol and on past the McConkey's lift (its solid branch down into Powder Monkey's label is Powder Monkey's top, as OpenStreetMap's Powder Monkey runs); Hawkeye's line on to Buckeye's; Lucky Boy's along the Pioneer lift to its base; Crescent's from the top of the Crescent lift to where Silver Skis leaves it; Mid-Mountain Meadows' past its label's end to the lift; Detonator's past the Adventure Alley sign to the Silverlode lift; Double Jack's from the Summit House; Claimjumper's from the Viking Yurt down the slow zone and dashed past the 3/4 Load junction into its symbol (Rose Bud starts at that junction; OpenStreetMap's Claim Jumper covers it)
    ((422, 404), 'GEORGEANNA'),
    ((538, 484), 'GEORGEANNA'),
    ((516, 484), 'POWDER MONKEY'),
    ((640, 450), 'HAWKEYE'),
    ((642, 528), 'LUCKY BOY'),
    ((576, 860), 'CRESCENT'),
    ((716, 616), 'MID-MOUNTAIN MEADOWS'),
    ((1008, 954), 'DETONATOR'),
    ((836, 502), 'DOUBLE JACK'),
    ((824, 924), 'CLAIMJUMPER'),
    ((638, 774), 'CLAIMJUMPER'),
]
UNNAMED = [
    # audit (pc/zoom/*, PDF strokes in drawing order (allstrokes.py), OpenStreetMap (osmcheck.py)): the green link from the top of the Crescent lift up to Homerun's dashed line (its arrow points to Homerun; 1/4 Load's own line leaves the lift top the other way); the blue link from Homerun's dashed line down to Silver Queen's arrow (drawn with the Loads, apart from Silver Queen's own strokes; Berg's Bowl is printed in an oval); the blue run-out below Phantasm's name across the Dreamcatcher lift to Apparition (OpenStreetMap ends Phantasm, Illusion, Chimera and Specter at the lift)
    ((578, 796), 'a green link from the top of the Crescent lift up to Homerun’s dashed line (its arrow points up to Homerun), with no name'),
    ((552, 830), 'a blue link from Homerun’s dashed line at the Viking Yurt down to Silver Queen’s arrow, with no name (drawn with the Loads’ strokes, not Silver Queen’s)'),
    ((2104, 912), 'the blue run-out from where Phantasm, Illusion, Chimera and Specter end, across the Dreamcatcher lift to Apparition, with no name of its own (OpenStreetMap ends those runs at the lift)'),
    # r1.png, c_hm_r.png, c_hm_l.png, c_hm_inset.png: in the High Meadow Park inset, Hidden Bear's green line from its symbol down to Mellow Moose's and Snow Dancer's below its symbol; the lines entering the inset from above print no name there (the inset is redrawn, not a copy of the main map, so its lines can't be matched to the main map's)
    ((3914, 30), 'a black line entering the High Meadow Park inset from above, its run named only on the main map'),
    ((3800, 42), 'a black line entering the High Meadow Park inset from above, its run named only on the main map'),
    ((3580, 224), 'a dashed blue line entering the High Meadow Park inset from above along the Saddleback lift, its run named only on the main map'),
    ((4116, 30), 'a blue line entering the High Meadow Park inset from above, its run named only on the main map'),
    # c_dawn.png, c_dsb.png, o1-o4 (and each piece's stroke in the PDF's drawing order, seq.py; OpenStreetMap's runs, osmcheck.py): Elk Dance's line from its name, broken by the DAWN label's halo, on down to the arrow into Upper Harmony (OpenStreetMap's Elk Dance covers it; it was matched to Upper Harmony's label by its arrow end); Lazy Day's from its name down into Elk Dance's; Backstreet's past the Day Break lift's icon to the Dreamscape base (drawn right after Backstreet's own stroke); Upper Harmony's dashed line on below its second label; OO2's dashed line on from its symbol to Panorama's; Oops' from its name's end down to Backstreet; Sanctuary's from Power Alley down into its name's end; Middle Crowning Glory's from its name's end down across Power Alley to Lower Crowning Glory; Rhapsody's from the Peak 5 base into its name's end
    ((2278, 740), 'the run-out beside the Dreamscape lift to its base, where McDonalds Meadow, Bliss, Day Dream and Deja Vu end, with no name of its own'),
    # l9-l11, c_2.png, c_div.png, c_95.png, l6.png, t20/t21 tiles: Alloy Alley's line under its name past the Adventure Alley sign to the Town lift; Bonanza's from under the Bonanza Express terminal down to the slow zone; Lower Silver Skis' from Homerun's dashed line into its symbol; Erika's Gold's arc from the top of the King Con lift down into its line; Rose Bud's dashed line on to the King Con lift's top
    ((438, 1090), "a blue link from Treasure Hollow's line to Homerun at the top of Waterfall, with no name"),
    ((980, 1046), "a blue link from King Con's line down to High Card's, with no name"),
    ((798, 1274), "an arrowhead printed below Gotcha Cut-Off's name"),
    # l1-l4, m1-m4 (crops of map.png, pieces drawn on): Georgeanna's dashed line from above into its symbol and on past the McConkey's lift (its solid branch down into Powder Monkey's label is Powder Monkey's top, as OpenStreetMap's Powder Monkey runs); Hawkeye's line on to Buckeye's; Lucky Boy's along the Pioneer lift to its base; Crescent's from the top of the Crescent lift to where Silver Skis leaves it; Mid-Mountain Meadows' past its label's end to the lift; Detonator's past the Adventure Alley sign to the Silverlode lift; Double Jack's from the Summit House; Claimjumper's from the Viking Yurt down the slow zone and dashed past the 3/4 Load junction into its symbol (Rose Bud starts at that junction; OpenStreetMap's Claim Jumper covers it)
    ((446, 642), "the leader from the Mid Mountain Lodge's sign to the lodge"),
]
CUTS = [
    # l4.png: one black stroke from Crescent's label up to the fork below the top of the Crescent lift and down to
    # Silver Skis' label: cut at the fork
    ((538, 912), (566, 884)),
    # k96.png: one black arc from Picabo's name's end over the Eagle lift's station to Commitment's: two runs from
    # the station, cut where the arc passes it
    ((812, 1416), (824, 1418)),
    # k449.png: one blue line from UPPER LOOKOUT RIDGE's name's end down to LOOKOUT RIDGE's: cut where Thunder Rd
    # crosses it (OpenStreetMap ends Upper Lookout Ridge and starts Lookout Ridge by there)
    ((3272, 1552), (3270, 1582)),
    # k297.png: one dashed blue line from UPPER BOA's name's end down to LOWER BOA's: cut halfway
    ((4078, 1080), (4090, 1166)),
    # pc/zoom/sunrise_top.jpg: Sunrise's dashed line, from the top of the Red Pine gondola down to Raptor Way's
    # symbol, is met halfway by Raptor Way's arc from Doc's Run: cut it there, so Raptor Way's overlay joins it at
    # the arc's end rather than at the line's next drawn point above it (both halves stay Sunrise's)
    ((2934, 1550), (2950, 1578)),
]
TRACED = [
    # pc/zoom/ft_all.jpg: two runs whose name, printed on two lines, covers their line: Upper First Time's from the
    # end of its hook off the 3 Kings lift's top down through its name; Turtle Trail's from its symbol down through
    # its name to its short line into the First Time lift's top
    ('UPPER FIRST TIME', [(666, 1404), (666, 1414), (654, 1430), (642, 1446)]),
    ('TURTLE TRAIL', [(606, 1430), (610, 1442), (612, 1454), (612, 1460)]),
    # symbol_audit.py (off), pc/zoom/gaps.jpg: names printed on two or three lines (no stretch along them) or beside
    # the start of their line, between their symbol and the line: from the symbol through the name to the line
    ('LAZY DAY', [(2400, 494), (2418, 502), (2426, 508)]),
    ('MID-MOUNTAIN CUTOFF', [(560, 506), (564, 532), (576, 558)]),
    ('MIDDLE CROWNING GLORY', [(2520, 646), (2526, 656), (2538, 674), (2550, 694)]),
    ('BUGLE RIDGE BYPASS', [(1838, 696), (1850, 704), (1862, 714)]),
    ('ROAD TO THAYNES CANYON', [(1174, 1258), (1206, 1270), (1236, 1276)]),
    ('OOPS', [(2216, 610), (2230, 598), (2240, 590), (2240, 604)]),
]
