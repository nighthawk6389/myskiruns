"""Keystone: the pieces settled on zoomed crops, where the automatic match (build.py) was wrong or found nothing
(scratch: k_checked.py).

Read by reading.py (CHECKED overrides build.py's names) and regen.sh (UNNAMED goes into linePolylines.json as
_unnamed). CHECKED: piece id -> the name as printed (curly apostrophes as in names.json). UNNAMED: piece id -> why
it carries no name (none on this map). Piece ids are stable: the extraction from the PDF is deterministic. The crops
named in the comments (f_*.png, reg/t_*.jpg, sh_q*.png) are remade by checks/fine.py, checks/zoom.py and
checks/show.py: the README's "Checks done" has each command.
"""
# Keystone pieces settled on zoomed crops (reg/t_*.jpg, f_*.png): piece id -> name as printed
CHECKED = {
    # Outback (f_toad.png, sh_q2.png): each line under its own label; The Black Forest and South Bowl Trees are
    # area labels (no line) at the top of these lines
    (3533, 172): 'Goalpost Gully', (3590, 424): 'The Wolf Den', (4054, 455): 'Mr. Toad’s Wild Ride',
    # Timber Ridge (f_fox.png, f_52.png, f_trunk.png, f_nuchu.png): the Foxtrot loop ends at Anticipation's label;
    # Thorne runs on into the base; Nuchu's line runs on past the trunk as the left branch that Tenderfoot Glades and
    # Foxtrot Glades join
    (3123, 704): 'Foxtrot', (2990, 801): 'Thorne', (3373, 868): 'Nuchu',
    # Oh, Bob runs on to Elk Run (f_oh.png)
    (3706, 945): 'Oh, Bob',
    # River Run side (f_sfe.png, f_base.png, f_jay.png, f_mid.png, f_aca.png): one line under both Santa Fe
    # labels; the lower Whipsaw label's own line; Beger's line ends at Dercum's Dash's label; Silver Spoon starts at
    # Jaybird's circle; Freda's starts at Last Chance's circle; HooDoo's upper branch; Schoolmarm's junction scrap;
    # Acapulco Road starts at the end of Schoolmarm's "Family Ski Trail" label
    (865, 1025): 'Santa Fe', (811, 1206): 'Whipsaw', (670, 1463): 'Beger', (1414, 1415): 'Silver Spoon', (1221, 1561): 'Freda’s', (1039, 1536): 'HooDoo', (749, 1620): 'Schoolmarm',
    (1824, 1190): 'Schoolmarm', (1681, 1531): 'Acapulco Road',
}
# Brahma's line runs whole to its foot this season: Snake Pit's name, on its lower part until 2025-26, is printed
# in the trees beside it now, with no line of its own (a marker)
CHECKED.update({(2411, 890): 'Brahma'})
# the 2026-27 map (work/keystone and last season's PDF side by side): Liberty Trees' foot is no longer drawn, and its
# symbol is close to Patriot's; Midland's line starts at River Run's square; the green stroke along Ina's Way
# and on to the village is River Run's from River Run's circle on (cut there)
CHECKED.update({(2568, 366): 'Patriot', (663, 1414): 'Midland', (461, 1496): 'River Run', (535, 1525): 'Ina’s Way'})
UNNAMED = {}
# a run the resort renamed keeps its id, so its marks stay: {name as printed: id}
KEEP_ID = {'I-70 Cross Course': 'i-70'}
# the names shown, where the trail report (report.json: Keystone's terrain feed as Common Crawl captured it on
# 2025-11-18) spells a run otherwise than the map prints it (each printed form checked on a crop of the map; the ids
# stay the map's, so a trail's skied history is kept). Kept as printed: Jackwhacker (the report's Jackwacker drops
# the h), Ripperoo's Forest and Ripperoo's Glade (the report's Riperoo's misspells the mascot), The Windows (the
# report's Lower Windows; the map prints "The Windows / Closes at 2:00 p.m.").
REPORT_NAMES = {
    'Bighorn': 'Big Horn', 'The Black Forest': 'Black Forest', 'Cat South Glades': 'Cat South Glade',
    'Diamond Back': 'Diamondback', "Gray's": 'Grays', 'Go Devil': 'Go Devil - Upper', 'Lower Go Devil': 'Go Devil - Lower',
    'HooDoo': 'Hoodoo', 'Idabelle': 'Ida Belle', 'Jackface': 'Jack Face', 'Mine Shaft': 'Mineshaft', 'Oh, Bob': 'Oh Bob',
    'Powder Cap': 'Powdercap', 'Silver Spoon': 'Silverspoon', 'Two Sled': 'Two Sled Road', 'Witchita': 'Wichita',
}
