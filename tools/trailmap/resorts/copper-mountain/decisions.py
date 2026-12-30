"""Copper Mountain: the naming decisions settled on zoomed crops (was cu_checked.py). reading.py and regen.sh read it.

CHECKED: a point on the piece (map px, 3911 x 2708) -> the name as printed (glyph spelling, upper case, curly
apostrophe). It overrides build.py's automatic match. reading.py turns the points into this run's piece ids
(tools/trailmap/piece_points.py) and stops on one with no piece under it; checks/fine.py draws given pieces on the PDF.
UNNAMED: a point on the piece -> why it is a link the map prints no name for (none at Copper).

The crops named in the comments were made in the original working folder (reg/t_*.jpg: checks/zoom.py over the
map's regions, each piece tagged id:auto-name; f_*.png: checks/fine.py; z_*.png: checks/crop.py or checks/show.py);
they were not kept.
"""
# Copper Mountain pieces settled on zoomed crops (reg/t_*.jpg, f_*.png): point -> name as printed
CHECKED = {
    # Lillie-G Traverse runs under its own label (f_lillie.png)
    (1508, 529): 'LILLIE G TRAVERSE',
    # East Village side (f_bee.png, f_tz.png, f_ohno.png): Bee Traverse's upper part crosses Formidable; Free Fall
    # Glade's line carries its own label; Hodson's Cut runs up to Triple Zero's label (Triple Zero's line is the one
    # under its name), Sawtooth carries its label (Resolution Bowl is the bowl's name: a marker); Slot Car Track
    # is its own line beside Oh No
    (730, 1758): 'BEE TRAVERSE', (902, 1800): 'FREE FALL GLADE', (620, 1036): 'HODSON’S CUT', (686, 1192): 'SAWTOOTH',
    (929, 1135): 'SLOT CAR TRACK',
    # Union Peak / Flyer's (f_lt.png): each line under its own label
    (2213, 733): 'LITTLE TREES', (2052, 848): 'SPILLWAY',
    # Timberline (f_cf.png): Jacque's Pique's line carries its label and joins Copperfield's
    (2655, 1189): 'JACQUE’S PIQUE',
    # I-Dropper / Liberty (z_usr2.png, z_usr3.png): Liberty's label is on its line; Upper Skid Road has no line
    (1960, 1402): 'LIBERTY',
    # Minor Matter junction (f_mm.png, f_ef.png): Woodwinds runs on through it to Woodwinds Traverse; the two scraps
    # at the junction are Minor Matter's line
    (2342, 1544): 'WOODWINDS', (2261, 1477): 'MINOR MATTER', (2287, 1481): 'MINOR MATTER',
    # Woodwinds Traverse (f_ef.png, f_hv2.png): from the lift base under its label, across Easy Feelin', Vein Glory
    # and Hidden Vein, on to Loverly
    (2376, 1642): 'WOODWINDS TRAVERSE', (2234, 1818): 'WOODWINDS TRAVERSE', (2155, 1901): 'WOODWINDS TRAVERSE',
    (1944, 1954): 'WOODWINDS TRAVERSE',
    # Kokomo (f_fw.png): Timber Road and Prospector carry their labels (Kokomo Glade is a marker)
    (2593, 1705): 'TIMBER ROAD', (2507, 1860): 'PROSPECTOR',
    # West Village (f_hv.png, f_hv_plain.png): Scooter's line (Peace Park is the park beside it); Hidden Vein's
    # upper part branches off Vein Glory; Sno Deal's second branch has its own square
    (2071, 1760): 'SCOOTER', (2130, 1864): 'HIDDEN VEIN', (2038, 2011): 'SNO DEAL',
    # Leap Frog junction (f_lf.png): Coppertone ends just below Leap Frog, Leap Frog runs on past its circle to
    # Loverly
    (1771, 1661): 'LEAP FROG', (1766, 1683): 'COPPERTONE', (1844, 1744): 'LEAP FROG',
    # the dark casing of Loverly's line across the coaster (f_122.png)
    (1745, 2092): 'LOVERLY',
}
UNNAMED = {}
