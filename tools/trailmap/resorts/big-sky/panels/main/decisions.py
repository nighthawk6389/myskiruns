"""Naming decisions for the main panel, settled on crops, keyed by points in map px
(work/big-sky/main/map.png), so they survive a re-extraction: pdf_resort.py finds the piece through each point.

CHECKED  [((x, y), NAME)]: the piece through the point is that trail
UNNAMED  [((x, y), why)]: the piece through the point is not a trail (or not one this map names)
CUTS     [((x, y), (x, y))]: the piece through the first point carries two trails: cut it nearest the second
TRACED   [(NAME, [(x, y), ...])]: a stretch drawn along the map's own line where no piece runs
TRIMS    [((x, y), (x, y))]: the piece through the first point runs on under another line: cut it nearest the
         second and drop the part beyond
"""
CHECKED = [
    # the 2026-27 map (each spot looked at on last season's map and this one's; the trail report of 2026-12-29):
    # Hook 'em Home is one stroke from the top down its name, across K1 Return, past the lower double square to K1
    # Return again (that lower part was Chuckles', which now goes down past the Sacajawea lift); Badger's name and
    # circle are on what was Wolf's line (Wolf is gone from the report), and so is that line's stretch inside the
    # road's bend; Lazy Jack is two strokes that meet at Fast Lane; White Magic's line goes on past Swifty Park's foot
    ((561, 1109), "Hook 'em Home"),
    ((572, 981), 'Badger'),
    ((2958, 1240), 'Lazy Jack'),
    ((2068, 1345), 'White Magic'),
    # bs/c_mr2.png, bs/osm_mr_21.png, bs/c_woa.png, bs/osm_woa_30.png (OpenStreetMap's runs): Swift Bear's line from
    # Middle River's circle east to its own circle (OpenStreetMap's Swift Bear leaves Middle River); White Otter
    # Access's line on along its name to the White Otter lift's foot (see CUTS)
    ((2205, 1620), 'White Otter Access'),
    # bs/aud/main (the per-trail audit sheets), bs/c_lm.png, bs/c_lmp.png, bs/c_amb3.png (OpenStreetMap's runs): Lobo Meadows' line from its double square on down past where Chuck's Run leaves to Lobo (OpenStreetMap's Lobo Meadows; it was taken for Chuck's Run's continuation)
    ((2230, 951), 'Lobo Meadows'),
    # bs/mu6-mu12.png, bs/c164b.png, bs/c170c.png, bs/c178p.png, bs/c100.png, bs/c51p.png, bs/c49.png, bs/c121.png, bs/c149.png, bs/c_gul2.png, bs/c3f.png, bs/c_pbj2.png, bs/c300.png, bs/c303.png, bs/osm_m6_*.png, bs/osm_m8_67.png (OpenStreetMap's runs): Chuckles' line on west of its double square and down to K1 Return (OpenStreetMap's Chuckles); Lost Frontier's line from its name's end down past its diamond to Powder River; White Wing's wide line up past where Blue Moon leaves it to the top; Blue Moon's line on below its name to SA Road; Pine Marten's line from Trapline's fork to where they meet again; Cron's line along its name; the Gullies Traverse from the tram's top to its double diamond above The Gullies (named on the insets); The Gullies' six numbered chutes; Trident's middle prong; PB & J Way's blue upper part through its double square; the pink top of Outlook Way from Take a Bough's end; Cabin Access's line on past its name to the Montage
    ((2902, 1414), 'LOST FRONTIER'),
    ((2691, 979), 'White Wing'),
    ((2702, 1461), 'Blue Moon'),
    ((3821, 1500), 'Pine Marten'),
    ((3306, 683), "Cron's"),
    ((3248, 560), 'GULLIES TRAVERSE'),
    ((3196, 661), 'The Gullies'),
    ((3204, 611), 'The Gullies'),
    ((3183, 600), 'The Gullies'),
    ((3162, 607), 'The Gullies'),
    ((3129, 611), 'The Gullies'),
    ((3211, 678), 'The Gullies'),
    ((3539, 699), 'Trident'),
    ((4471, 1451), 'PB & J Way (Upper)'),
    ((306, 1189), 'Outlook Way'),
    ((193, 1125), 'Cabin Access'),
    # bs/mu1-mu4.png, bs/m_sp2.png, bs/m_cas2.png, bs/m_wo.png, bs/m_ybr.png (OpenStreetMap's runs, the PDF's drawing order): Plenty Coup's line from the east to the Cascade lift's top and on into its own (OpenStreetMap's Plenty Coup); Chief Gull's loop through its circle; White Otter Access's line through its circle and name; the lines beside the Tweener and Homer pomas and the Pull-up tow (the report's Tweener Poma Line, Homer Poma Line and Pull Up Tow Line); Wolf's line on below the road (drawn right before Wolf's); Natawista's, Diamond Hitch's and Twin Tunnels' lines on below their names to the Pony Express base; Gator Way's line through its name; Mr. K's line down to Mr. Ed's circle (OpenStreetMap's Mr. K); Sacajawea's line from the Andesite summit down to its name (OpenStreetMap's Sacajawea)
    ((2428, 1710), 'Chief Gull'),
    ((2333, 1584), 'White Otter Access'),
    ((338, 895), 'Tweener Poma Line'),
    ((2896, 1705), 'Natawista'),
    ((2587, 1597), 'Diamond Hitch'),
    ((2517, 1615), 'Twin Tunnels'),
    ((403, 1009), 'Gator Way'),
    ((1300, 916), 'Sacajawea'),
    ((132, 923), 'Homer Poma Line'),
    ((479, 905), 'Pull Up Tow Line'),
]
UNNAMED = [
    # the 2026-27 map (as above): Little Thunder, Plenty Coup and Six Shooter are gone from the map and the report
    ((2295, 2000), "a pink access line from Middle River's circle through a circle printed with no name to the Little Thunder lift's top"),
    ((2319, 1873), "a pink access line from the houses west to Middle River's top (last season's Plenty Coup), with no name"),
    ((611, 1010), "a pink access line from the road's bend down to Take a Bough, with no name"),
    ((2461, 1770), "a pink access link from the road up through the trees to Rosebud Access, with no name"),
    ((341, 1138), "a green link from Clubhouse Loop down to Take a Bough's foot, with no name"),
    # bs/c_mr2.png, bs/c_woa.png (see CUTS)
    ((2423, 1961), "a pink access line from Middle River's circle up to the houses, with no name"),
    ((2272, 1496), 'a pink link from White Wing down across Bozeman Trail to White Otter Access, with no name'),
    # bs/aud/main (the per-trail audit sheets), bs/c_lm.png, bs/c_lmp.png, bs/c_amb3.png (OpenStreetMap's runs): Lobo Meadows' line from its double square on down past where Chuck's Run leaves to Lobo (OpenStreetMap's Lobo Meadows; it was taken for Chuck's Run's continuation)
    ((1532, 1237), "a blue link from where Ambush Meadows ends (and Ambush Glades starts) to Ambush's line at its double square, with no name"),
    # bs/mu6-mu12.png, bs/c164b.png, bs/c170c.png, bs/c178p.png, bs/c100.png, bs/c51p.png, bs/c49.png, bs/c121.png, bs/c149.png, bs/c_gul2.png, bs/c3f.png, bs/c_pbj2.png, bs/c300.png, bs/c303.png, bs/osm_m6_*.png, bs/osm_m8_67.png (OpenStreetMap's runs): Chuckles' line on west of its double square and down to K1 Return (OpenStreetMap's Chuckles); Lost Frontier's line from its name's end down past its diamond to Powder River; White Wing's wide line up past where Blue Moon leaves it to the top; Blue Moon's line on below its name to SA Road; Pine Marten's line from Trapline's fork to where they meet again; Cron's line along its name; the Gullies Traverse from the tram's top to its double diamond above The Gullies (named on the insets); The Gullies' six numbered chutes; Trident's middle prong; PB & J Way's blue upper part through its double square; the pink top of Outlook Way from Take a Bough's end; Cabin Access's line on past its name to the Montage
    ((1329, 1423), 'a blue link from War Dance west to Elk Park Ridge, with no name or symbol'),
    ((1724, 1393), "a blue link from Tippy's Tumble's double square east across the Ramcharger lift to Ambush, with no name"),
    ((2605, 1100), 'a green link from White Wing east across Magic Meadows to Blue Moon, with no name'),
    ((2046, 1581), "the thin green line from the Explorer gondola's foot on through a circle printed with no name to White Wing"),
    ((2403, 1308), "a thin green link from Secret Meadow down past Wolf Pup Park's features to Lone Wolf, with no name"),
    ((3841, 2079), "a green run-out along the Madison base from Cinnabar's line to the lifts, with no name"),
    ((1390, 1083), "a blue link from the first aid at the Thunder Wolf lift's top down past Mad Wolf's start to Silverknife, with no name"),
    ((3989, 1074), "a blue loop off Horseshoe down to Old Faithful's top and back, with no name"),
    ((1223, 1067), "a short blue cut-off between Ponderosa and Bighorn (OpenStreetMap's Big Horn Cut-Off, not on the map or the trail report)"),
    ((3214, 831), 'a black traverse between the tops of Jack Creek and Rock Creek under their triple diamonds, with no name'),
    ((2972, 883), "a black traverse from the Headwaters lift's top east to Alder Gulch and Cold Spring, with no name"),
    # bs/mu1-mu4.png, bs/m_bb0.png, bs/m_cas2.png, bs/m_60.png, bs/m_lw0.png, bs/m_sp2.png
    ((1513, 1579), "a blue run-out from where Colter's Hell meets Mine Shaft east to the Mountain Village (Bear Back Line leaves it along the Bear Back lift), with no name; its square is the only mark on it"),
    ((503, 990), "a 14 pt bit of pink access line below the road at the Pull-up tow's foot, with no name"),
    ((2183, 1865), "a pink link from the White Otter lift's foot to the Cascade lift's top, with no name"),
    ((2124, 1832), "a pink link from the White Otter lift's foot to the Cascade lift's top, with no name"),
    ((2137, 1700), "a pink line beside the White Otter lift from its top to its foot (OpenStreetMap's White Otter, not on the trail report), with no name on the map"),
    ((3070, 1417), "a blue link from Powder River's line across the road down to Cinnabar's, with no name"),
    ((3054, 1394), "a blue link from Powder River's line across the road down to Cinnabar's, with no name"),
    ((1346, 838), "the arrow from the label EVERETT'S 8,800 to the lodge"),
    ((384, 929), "part of the Spanish Peaks Mountain Club's logo"),
]
CUTS = [
    # bs/c127a.png, bs/c127c.png, bs/c239.png, bs/c38a.png, bs/c214.png, bs/c214c.png, bs/c296.png, bs/osm_m7_*.png,
    # bs/topo_*.png (OpenStreetMap's runs and how they meet), bs/c69b.png, bs/c104.png: one line carrying two runs,
    # cut where the second starts:
    # Stillwater Traverse down to the Lone Tree lift's foot, where Meriwether (and Lone Creek Gully) starts
    ((3298, 1054), (3360, 1196)),
    # Rips down to where Great Falls' line joins it, then Great Falls Gully past its diamond (Oxbow leaves there)
    ((3902, 875), (3829, 837)),
    # Lazy Jack from the first aid down to where both Powder Rivers and Bearcat Gully join it, Cinnabar on to the
    # Madison base (OpenStreetMap's Lazy Jack ends at Powder River, its Cinnabar starts there)
    ((3196, 1511), (3021, 1256)),
    # Trapline from its diamond down its left branch to where Pine Marten's line (the right branch) meets it: Lower
    # Trapline goes on to the left there, Pine Marten down past its name (OpenStreetMap's runs)
    ((4093, 1835), (3847, 1569)),
    # Alpine Meadows down its name and round the bend to where Stacey's Way meets it, Hideaway on east past its name
    ((2744, 1673), (2840, 1761)),
    # K1 Return west to where Take a Bough's line crosses it (and its circle is), Clubhouse Loop on round the
    # clubhouse (OpenStreetMap's K1 Return ends at Take a Bough, its Clubhouse Loop starts there)
    ((711, 1118), (415, 1118)),
    # Calamity Jane's upper label and its lower one: the lower part from the lower one's double square, where Huntley
    # Hollow leaves
    ((2307, 1023), (2191, 1132)),
    # a pink line from White Wing down across Bozeman Trail to White Otter Access's line and on along
    # its name: a link, then White Otter Access
    ((2272, 1496), (2252, 1594)),
]
TRIMS = [
    # bs/c_sac4.png, bs/c_lw4.png (bs/overlaps.py: lines lying along another): Sacajawea's thin line runs from the
    # Everett's first aid under Yellow Brick Road's wide one before leaving it along its name; Lone Wolf's thin line
    # runs its last stretch inside White Wing's wide one
    ((1117, 977), (1255, 939)),
    ((2264, 1402), (2449, 1334)),
]
TRACED = [
]
