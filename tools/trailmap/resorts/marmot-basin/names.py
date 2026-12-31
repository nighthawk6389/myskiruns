"""Marmot Basin's runs, numbered 1 to 91 on its map: each number's name as the 2025-26 map prints it, read on zoomed
crops, with the lines it redrew since the 2017-18 PDF, in px of its image (3825 x 3404). prepare.py reads both.

A run's rating is its line's colour and its symbol, which agree: green circle, blue square, black diamond; DOUBLE: the
numbers in two black diamonds (the legend's Expert). Four runs are drawn as two separate lines, each with the number and
the name, in two ratings: Upper and Lower here (TWO), as the resort's own park page says "Lower Lift Line". Basin Run's
three lines are one run: green to the Knob, blue across below it, green down to the chalet.
"""

RUNS = {
    1: 'Home Run', 2: 'School House', 3: 'Slow Poke', 4: 'Upper Access', 5: 'Rock Gardens', 6: 'Slash', 7: 'Spillway',
    8: 'Lift Line', 9: 'Dromedary', 10: 'Tranquilizer', 11: 'Sleepy Hollow', 12: 'Old Road', 13: 'Triple Access',
    14: 'Bunny Hop', 15: 'Power Line', 16: 'Highway 16', 17: 'Wallow Traverse', 18: 'Wolverine Wallow',
    19: "Willi's Way", 20: 'Exhibition', 21: 'Porteous Way', 22: 'Caribou Knoll', 23: "Kiefer's Dream",
    24: "Jenn's Run", 25: 'Show Off Cat Track', 26: 'Showoff', 27: 'Milk Run', 28: 'Punch Bowl', 29: 'Paradise',
    30: 'Marmot Run', 31: 'S-Turns', 32: 'Gun Sight', 33: 'Basin Run', 34: 'Party Slope', 35: 'Knob Bowl',
    36: 'Knob Hill', 37: 'Dupres Bowl', 38: 'Dupres Chutes', 39: 'Knob Traverse', 40: 'Upper Basin', 41: 'Peak Run',
    42: "McCready's Choice", 43: "Suzie's", 44: "Surfer's", 45: 'Thunder Bowl', 46: 'Upper Eagle Flight',
    47: 'High Trail', 48: 'Chalet Express', 49: 'Eagle Flight', 50: "Charlie's Bowl", 51: 'Expressway',
    52: 'Morning Glory', 53: "Wendy's Choice", 54: "Poacher's", 55: 'Easter Alley', 56: 'Outback', 57: 'Class Is In',
    58: 'Drop Zone', 59: 'Terminator', 60: 'Face Shot', 61: 'South Glades', 62: "Izzie's Everglades", 63: 'Hour Glass',
    64: 'Grizzly Glades', 65: 'Jasper Avenue', 66: 'Diamond Glades', 67: 'Sunset Boulevard', 68: 'Fresh Tracks',
    69: 'Easy Street', 70: "Hobbit's Hollow", 71: 'Roll Out', 72: 'Solace', 73: 'Phone Home Gully', 74: 'T-Bar Ridge',
    75: 'Whyte Avenue', 76: 'Elevator Chutes', 77: 'Little Chicago', 78: 'Birthday Bowl', 79: 'Sugar Bowl',
    80: 'The Dell', 81: "Handlon's Hollow", 82: 'No Show', 83: 'Cornice', 84: 'Headwall', 85: 'Cowleys Way',
    86: 'Escalator', 87: 'Canadian Courage', 88: 'El Diablo', 89: 'No Fear', 90: 'Tres Hombres', 91: 'Holy Guacamole',
}
DOUBLE = {50, 52, 54, 55, 56, 57, 58, 59, 60, 61, 62, 78, 79, 83, 88, 89}
TWO = {7: ('black', 'green'), 8: ('black', 'green'), 9: ('black', 'green'), 10: ('blue', 'green')}  # upper, lower

# the lines this map redrew: points read on the new one, top to foot; the way between two is routed along its ink, and
# straight along a list of them (under the run's number or a name, where the letters hide it)
REDRAWN = {
    41: [(2243, 925), [(2247, 934), (2256, 955)], (2261, 976), [(2263, 985), (2272, 1027)], (2275, 1035)],
    75: [(2762, 2072), [(2757, 2083), (2738, 2123)], (2715, 2175), [(2689, 2233), (2661, 2289), (2631, 2351)],
         (2610, 2417), (2542, 2563)],
    87: [(3083, 1888), (3107, 1899), [(3129, 1910), (3172, 1940)], [(3183, 1945), (3242, 2006), (3302, 2069)], (3352, 2135)],
    88: [(3084, 1701), (3127, 1735), [(3150, 1761), (3193, 1813)], [(3205, 1830), (3262, 1899)], (3298, 1951), (3348, 2024)],
    89: [(3088, 1605), (3138, 1635), [(3170, 1666), (3214, 1722)], [(3233, 1745), (3284, 1807)], (3330, 1880),
         [(3366, 1933), (3392, 1977)], (3414, 2019)],
    90: [(3124, 1490), (3191, 1564), [(3236, 1619), (3271, 1656)], [(3290, 1679), (3332, 1735), (3368, 1792)], (3401, 1851),
         [(3437, 1933), (3456, 1977)], (3488, 2065)],
    91: [(3218, 1547), (3296, 1611), [(3348, 1656), (3388, 1696)], [(3405, 1714), (3452, 1777), (3493, 1843)], (3538, 1940),
         (3575, 2030), (3587, 2093)],
}
# and Knob Traverse's upper end, from the new Knob Quad's top: up to the point where the old line goes on
NEW_TOP = {39: [(2172, 1031), (2265, 1043), (2330, 1070), (2400, 1100), (2420, 1130), (2405, 1152)]}

# no number: the white line back from the foot of Tres Hombres (the PDF's too), and the terrain parks, three orange
# bands with TERRAIN PARK on each, named as the resort's run list and park page have them. Lower Park's band lies over
# Lower Lift Line's green line: its own line here is the band's upper half
WHITE = 'Caribou Knoll Trail'
PARKS = {
    'Lower Park': [(972, 2663), (929, 2694), (847, 2754), (763, 2814), (681, 2876), (597, 2934), (549, 2970)],
    'Mini Rail Park': [(1808, 2118), (1850, 2134), (1900, 2160), (1940, 2184)],
    'Terrain Park': [(2162, 2046), (2215, 2070), (2290, 2112)],
}
