"""Naming decisions for the bowl panel, settled on crops, keyed by points in map px
(work/big-sky/bowl/map.png), so they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on under another line: cut it nearest the
         second and drop the part beyond
"""
CHECKED = [
    # bs/bw_gul.png, bs/bw_tl.png, bs/bw_cc0.png, bs/bw_bl0.png (OpenStreetMap's runs): The Gullies' six lines (numbered 1 to 6, each with its symbol) below the Gullies Traverse; Cron's line leaving the first gully under TO CRON'S; Liberty Bowl's line from the summit down the switchbacks past its diamond (as on the South Face inset), hidden under the logo where it meets the Yeti Traverse; Highway's line from the top past its name and diamond to Blue Moon (Country Club is the bowl beside it, its name and diamond on the open slope); Rice Bowl's line below its name and diamond; Cow Flats' line from the Swift Current top west to its name
    ((1038, 732), 'The Gullies'),
    ((1080, 1039), 'The Gullies'),
    ((946, 781), 'The Gullies'),
    ((913, 858), 'The Gullies'),
    ((864, 857), 'The Gullies'),
    ((921, 1089), 'The Gullies'),
    ((1132, 811), "Cron's"),
    ((440, 393), 'Liberty Bowl'),
    ((590, 268), 'Liberty Bowl'),
    ((2682, 1866), 'Highway'),
    ((954, 2600), 'Rice Bowl'),
    ((354, 2517), 'Cow Flats'),
]
UNNAMED = [
    # bs/bw_cc0.png, bs/osm_bw_44.png, bs/osm_bw_52.png, bs/bw_sf0.png
    ((2547, 1986), "a link from where the LRT Traverse ends and Little Tree begins, east to Highway's line, with no name (Zucchini Patch is the tree area below it, its name and double diamond in the trees)"),
    ((1715, 1187), "a blue loop off Morningstar's line round the patrol hut, to the foot of the A-Z chutes' lines, with no name"),
    ((1337, 2217), "a short blue link from Morningstar's line down to White Wing's, with no name"),
    ((207, 2825), "a blue line from Stump Farm's down toward Lobo's, cut by the inset's frame, with no name on this inset"),
]
CUTS = [
    # bs/bwu2.png: one stroke carries the Turkey Traverse from the Powder Seeker top across the bowl, and Exit Chute
    # from where it turns downhill (its double diamond and name below) to the tram base: cut at the turn
    ((847, 1341), (511, 1823)),
]
TRACED = [
]
TRIMS = [
    # bs/c_lb2.png, bs/c_lb3.png (bs/overlaps.py): Liberty Bowl's line runs on from where it meets the Yeti Traverse
    # along the traverse to Otter Slide's foot; the traverse's line is the Yeti Traverse's
    ((358, 510), (551, 508)),
]
