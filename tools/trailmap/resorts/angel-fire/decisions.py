"""Naming decisions settled on crops, keyed by points in map px (work/angel-fire/map.png), so they survive a
re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py angel-fire add` records new ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # the names the 2026-27 map sets on lines the PDF leaves bare, moves or renames, each read on it (z_*.png crops)
    ((1277, 706), 'Silver Chute'),
    ((1309, 649), "Maxwell's Grant"),
    ((968, 565), 'Upper El Sol'),
    ((901, 890), 'El Sol'),
    ((1114, 665), 'The Steeps'),
    ((1088, 841), 'Nice Day'),
    ((1194, 799), "Hell's Bells"),
    ((1132, 820), 'Turbulence'),
    ((1171, 714), 'Grouse Blitz'),
    ((1159, 758), "Hell's Gate"),
    ((2012, 1169), 'Heaven Sent'),
    ((2094, 1210), "Kofler's Run"),
    ((2070, 1191), 'Deer Glade'),
    ((1924, 1216), 'Corkscrew'),
    ((2250, 1365), 'Angel Food'),
    # Joe's Road's line on from its bar, across El Sol, to Hully Gully, where Gully Cut-Off's bar starts
    ((953, 646), "Joe's Road"),
    # two names on one bar's length, or beside another's
    ((2008, 747), "Headin' Home"),
    ((2031, 738), 'Texas Flats'),
    ((983, 865), 'Lower Hari Kari'),
    ((1942, 991), "Lower Leon's Lane"),
    # Bodacious Pitch, from Old Bo's start under its name and the lift to Lower Bodacious
    ((2006, 1155), 'Bodacious Pitch'),
    # Lower Bodacious's bar bends from one line into another: the way from Corkscrew, and the PDF's one stroke from
    # Middle Bodacious' foot to the base (OpenStreetMap: Bodacious to the bend, then Lower Bodacious)
    ((1962, 1194), 'Lower Bodacious'),
    ((2052, 1273), 'Lower Bodacious'),
    # Arriba's blue line on past Arriba Pitch into Lower La Bajada
    ((731, 1006), 'Arriba'),
    ((1644, 775), 'Prospector'),
]
UNNAMED = [
    # the blue line from Nice Day's and Hell's Bells' foot to the lifts: no name on either edition (OpenStreetMap takes
    # it for the end of Hell's Bells, black)
    ((956, 1097), 'a blue line from the foot of Nice Day and Hell\'s Bells to the lifts, with no name'),
]
# one stroke carrying several names: where OpenStreetMap ends the one and starts the next (osm_check.py topo), at the
# run it meets there on the map
CUTS = [
    ((1200, 545), (1292, 550)),  # Fly Home to the Chile Express's top, then Headin' Home
    ((2150, 1125), (2249, 1190)),  # ... to Exhibition's top, then Ridge Run
    ((2343, 1240), (2403, 1290)),  # ... to the bend, then Angel Food
    ((1048, 593), (652, 727)),  # Highway to Baa-Da-Bing's foot, then La Bajada
    ((670, 938), (725, 1023)),  # ... to Arriba's foot, then Lower La Bajada
    ((1753, 861), (1845, 887)),  # Leon's Lane to Bodacious, then Gusto Grande
    ((1840, 1080), (1903, 1165)),  # ... to the name Corkscrew (2024's Gusto Grande ran on)
    ((1544, 890), (1617, 946)),  # Domingo to Malpais, then Middle Domingo
    ((1665, 1012), (1754, 1117)),  # ... to Jasper's, then Lower Domingo
    ((1689, 721), (1754, 1117)),  # Jasper's to Domingo, then Lower Jasper's
    ((1534, 679), (1431, 814)),  # Free Flight to Domingo, then Lower Free Flight
    ((1600, 1000), (1590, 914)),  # Prospector to Domingo, then Lower Prospector
    ((1598, 690), (1561, 787)),  # I-25 to the fingers, then Ring
    ((1523, 819), (1514, 870)),  # ... to Domingo, then Lower I-25
    ((850, 702), (888, 862)),  # Fat City to Short Cut, then Lower Fat City
    ((1039, 648), (980, 646)),  # Gully Cut-Off to Hully Gully, then Joe's Road
]
TRACED = []
