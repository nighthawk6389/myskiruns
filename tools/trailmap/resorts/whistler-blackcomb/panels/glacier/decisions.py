"""Naming decisions settled on crops, keyed by points in map px (work/whistler-blackcomb/glacier/map.png), so they
survive a re-extraction: pdf_resort.py finds the piece through each point. `pdf_resort.py whistler-blackcomb/glacier
add` records new ones.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
"""
CHECKED = [
    # gl_all.png: Glacier Road leaves the glacier's foot at its label
    ((796, 937), 'GLACIER ROAD'),
    # gl_all.png, gl_bowls.png, gl_tr.png: the glacier's line beside its name; each bowl's fall lines below or into its label; the line down to the ladder
    ((331, 511), 'BLACKCOMB GLACIER'),
    ((627, 637), 'SAPPHIRE BOWL'),
    ((745, 552), 'GARNET BOWL'),
    ((797, 540), 'DIAMOND BOWL'),
    ((660, 676), 'DIAMOND BOWL'),
    ((664, 773), 'DIAMOND BOWL'),
    ((830, 529), 'RUBY BOWL'),
    ((904, 489), 'RUBY BOWL'),
    ((871, 695), 'RUBY BOWL'),
    ((952, 332), 'SPANKY’S LADDER'),
]
UNNAMED = [
    # gl_all.png
    ((976, 297), 'the line from the Horstman Hut toward the Glacier Express, with no name on this inset'),
]
CUTS = [
]
TRACED = [
]
