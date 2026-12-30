"""Naming decisions for this panel, settled on crops, keyed by points in map px (work/snowmass/<panel>/map.png), so
they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on along another trail's line: cut it nearest
         the second and keep the part the first point is on
"""
CHECKED = [
    # new on the 2026-27 map: PIPELINE, its own line from Sunnyside down under BANZAI RIDGE's sign to Max Park's foot
    ((2773, 1039), 'Pipeline'),
    ((2901, 979), 'Sunnyside'),
    # Elk Camp: one line runs from the top of Elk Camp past TURKEY TROT, then turns down past FUNNEL (see CUTS)
    ((1442, 1104), 'Turkey Trot'),
    ((1182, 1400), 'Funnel'),
    # the line from Funnel's foot on down past FUNNEL (its lower name) to the base; above the turn it runs back up to
    # the Elk Camp lifts, no name printed (UNNAMED)
    ((1594, 1712), 'Funnel'),
    # a second line beside SLIDER's, from the same place to the same place
    ((1434, 1390), 'Slider'),
    # the short branches beside BULL RUN's and SANDY PARK's lines, where each splits around a stand of trees
    ((846, 1128), 'Bull Run'),
    ((1108, 1083), 'Sandy Park'),
    # the green line from the base past ASSAY HILL turns at the bottom and runs on past BRIDGES (see CUTS)
    ((1534, 1693), 'Assay Hill'),
    ((1697, 1749), 'Bridges'),
    # Hanging Valley on the whole mountain, as the inset names its lines (the main map prints few of its names): the
    # cased line from Cookies' top to the junction below POSSIBLE and BABY RUTH is Hanging Valley Glades (its name is
    # printed beside the junction), on down to the foot Weird Woods (see CUTS); the line through BABY RUTH's EX from
    # The Edge's top to that junction is Baby Ruth
    ((1663, 958), 'Hanging Valley Glades'),
    ((1543, 1023), 'Weird Woods'),
    ((1434, 1071), 'Weird Woods'),
    ((1651, 917), 'Baby Ruth'),
    # the cased traverse along the boundary from High Alpine (the upper of its two lines, and the lower one as far as
    # the Roberto's and Valley Valley junction) is the inset's High Pass (Lower BD); from there on down past LOWER
    # LADDER, Lower Ladder (the inset's Upper Ladder too: the main map doesn't print it) (see CUTS)
    ((1721, 784), 'High Pass (Lower BD)'),
    ((1513, 821), 'High Pass (Lower BD)'),
    ((1244, 965), 'Lower Ladder'),
    # the Cirque: EAST WALL is printed on the cased line from the corner of the top traverse down to the Cirque
    # Headwall junction (see CUTS)
    ((2110, 803), 'East Wall'),
    # Big Burn: one black line runs down GLISSADE to its foot, then back up the gully past GARRETT GULCH to the top
    # (see CUTS; West Face and Free Fall join it on the way, WEST GARRETT is printed beside it with its EX: the
    # extreme terrain beside the gully, a marker); its foot to Trestle is the gully's too
    ((2290, 1097), 'Glissade'),
    ((2465, 886), 'Garrett Gulch'),
    ((2340, 1167), 'Garrett Gulch'),
    # Sheer Bliss splits at the top: SHEER BLISS is printed on the upper branch; the lower (past West Face's top)
    # rejoins it below
    ((2404, 850), 'Sheer Bliss'),
    # from the Cirque's lift top down into Whispering Jesse, at its name's top
    ((2492, 829), 'Whispering Jesse'),
    # the line down WINESKIN runs on to the Big Burn lift's foot, then on down MONKSHOOD (see CUTS)
    ((2540, 1007), 'Wineskin'),
    ((2352, 1242), 'Monkshood'),
    # from the Big Burn lift's foot past TRESTLE to the Sheer Bliss lift's foot, then down past GREEN CABIN (see CUTS)
    ((2287, 1185), 'Trestle'),
    # from Sam's Knob along BANZAI RIDGE, down beside CONEY GLADE to the Coney lift's top, then down past BLUE GROUSE
    # (see CUTS)
    ((2760, 1053), 'Banzai Ridge'),
    ((2637, 1146), 'Coney Glade'),
    ((2516, 1304), 'Blue Grouse'),
    # HAL'S HOLLOW is printed across its line, which runs from the Coney lift's top down to the base
    ((2700, 1259), "Hal's Hollow"),
    ((2597, 1409), "Hal's Hollow"),
    # COYOTE HOLLOW is printed on the top of a line that runs on down beside the Big Burn lift, TIMBERLINE beside its
    # foot (the only line by that name): cut where Whispering Jesse leaves it (see CUTS)
    ((2533, 793), 'Coyote Hollow'),
    ((2500, 997), 'Timberline'),
    # Green Cabin from the High Alpine lift's foot (Green Cabin (Upper) ends there) to the Sheer Bliss lift's foot,
    # where GREEN CABIN is printed again on the lower part (see CUTS)
    ((2106, 1118), 'Green Cabin (Lower)'),
    # the Cirque: HANG ON HALVIN'S is printed beside the cased line leaving Buckskin's past its EX
    ((2153, 1039), "Hang On Halvin's"),
    # Sam's Knob: FAST DRAW is printed below the black line from the ridge down to Ute Chute's (no other line by it)
    ((2826, 1056), 'Fast Draw'),
    # WILDCAT is printed on the line from the top of Sam's Knob that turns back up to the Campground's (see CUTS); on
    # down to the junction above Sam's Knob's foot, then on down to Slot's
    ((3048, 1028), 'Wildcat'),
    ((3113, 1112), 'Wildcat'),
    ((3200, 1263), 'Wildcat'),
    ((3214, 1067), 'Campground'),
    # DAWDLER is printed at the foot of its green line
    ((2933, 1369), 'Dawdler'),
]
UNNAMED = [
    ((1500, 1449), 'from Funnel back up to the Elk Camp lifts: no name printed'),
    ((1880, 1399), "a connector from Green Cabin's foot: no name printed"),
    ((1282, 1197), "the run-out from Hanging Valley's foot to the Meadows: no name printed"),
    ((1385, 991), "a cased line between Wall Two's and Cassidy's with no name printed (the inset's differ here)"),
    ((1229, 1121), "the exit from Hanging Valley's foot: no name printed"),
    ((1339, 1100), "the traverse along Hanging Valley's foot: no name printed"),
    ((2560, 757), 'the traverse along the top of Big Burn between the lifts: no name printed'),
    ((2700, 1341), "the green connector from Hal's Hollow to Scooper: no name printed"),
    ((2379, 1328), 'from Monkshood across the lifts at the Hot Dogger: no name printed'),
    ((2460, 1381), 'on from the Hot Dogger to Velvet Falls: no name printed'),
    ((2006, 1064), "from under the Alpin Room's callout to the High Alpine lift's foot: no name printed"),
    ((2115, 1031), "the cased exit from the foot of the Cirque's runs (two double diamonds): no name printed"),
    ((3083, 1251), "from the Wildcat and Howler junction to Sam's Knob's foot: no name printed"),
    ((3184, 1200), "from the Campground lift's top across to the Wildcat and Howler junction: no name printed"),
    ((3065, 1176), 'a cut-across from Wildcat to Slot: no name printed'),
    ((2836, 1222), "from Moonshine's and Ute Chute's foot across to Sam's Knob's: no name printed"),
    ((2201, 1517), 'a green run-out at the base, below Cabin: no name printed'),
    ((2327, 1481), 'a green run-out at the base, below Cabin: no name printed'),
    ((2300, 740), "the cased traverse along the top of the Cirque's runs, from Big Burn's top: no name printed"),
    ((2184, 910), "the Cirque's run-out below its headwalls (two double diamonds): no name printed"),
]
CUTS = [
    ((1442, 1104), (1010, 1245)),  # Turkey Trot / Funnel, where the line turns down
    ((1594, 1712), (1313, 1521)),  # Funnel / the connector back up, at the turn
    ((1534, 1693), (1312, 1853)),  # Assay Hill / Bridges, at the turn
    ((2290, 1097), (2336, 1153)),  # Glissade / Garrett Gulch, at Glissade's foot
    ((2540, 1007), (2397, 1189)),  # Wineskin / Monkshood, at the Big Burn lift's foot
    ((2287, 1185), (2112, 1214)),  # Trestle / Green Cabin, at the Sheer Bliss lift's foot
    ((2760, 1053), (2662, 1093)),  # Banzai Ridge / Coney Glade, where the line turns down
    ((2637, 1146), (2617, 1210)),  # Coney Glade / Blue Grouse, at Lunchline
    ((2533, 793), (2567, 849)),  # Coyote Hollow / Timberline, where Whispering Jesse leaves
    ((2106, 1118), (2029, 1076)),  # the connector / Green Cabin, at the High Alpine lift's foot
    ((3048, 1028), (3023, 980)),  # Wildcat / Campground, at the turn
    ((3113, 1112), (3135, 1220)),  # Wildcat / the traverse to Sam's Knob's foot, at the junction
    ((1663, 958), (1619, 974)),  # Hanging Valley Glades / Weird Woods, at the junction
    ((1513, 821), (1392, 859)),  # High Pass (Lower BD) / Lower Ladder, at the Roberto's junction
    ((2110, 803), (2047, 755)),  # the top traverse / East Wall, at the corner
    ((2110, 803), (2171, 835)),  # East Wall / the run-out, at the Cirque Headwall junction
]
# ROCK BAND CHUTE's line is drawn from the top down along Grinder's (beside GRINDER) to where it leaves it: its own
# stretch is from there on
TRIMS = [((1938, 896), (1888, 872))]
TRACED = []
