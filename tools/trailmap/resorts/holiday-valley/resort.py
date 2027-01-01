"""Holiday Valley's trail map: in progress. names.py is its reading; only the map's frame and OpenStreetMap's lifts on it are here so far
(osm_overlay.py), no prepare.py or regen.sh yet, and the resort is not in the app."""
CLIP = (0, 0, 2000, 1000)
SCALE = 1
LIFT_ENDS = {'SnowPine Quad': ((242, 697), (485, 346)), 'Sunrise Quad': ((698, 765), (453, 395)), "Cindy's Quad": ((888, 659), (539, 324)),
             'Creekside Quad': ((793, 693), (677, 552)), 'Eagle Quad': ((969, 458), (833, 265)), 'Morning Star Express Quad': ((986, 435), (1194, 248)),
             'Mardi Gras Six Xpress': ((948, 689), (1257, 277)), 'Chute Quad': ((1374, 611), (1238, 349)), 'Yodeler Quad': ((1411, 469), (1294, 290)),
             'Tannenbaum Express Quad': ((1557, 419), (1437, 199)), 'Spruce Lake Quad': ((1592, 404), (1802, 200))}
