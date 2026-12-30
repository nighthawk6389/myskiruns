"""Gore Mountain's 2025-26 trail map (VistaMap's painting): the resort's PDF is flattened, its second page one image,
the map image (IMAGE_CLIP: the page above the legend's strip). Its vectors come from the 2022-23 export of the same
painting (skimap.org map 23116: strokes, outlined names, symbols and the painting bare), registered on it (AFFINE).
About half the runs have a stroke; the others are white slopes with no line: the middle of each slope (slopes.py).
What this season prints otherwise is set out below (GONE, NEW_LABELS, NEW_SYMBOLS) and in decisions.py. prepare.py
extracts it; read by tools/trailmap/pdf_resort.py."""
IMAGE_SCALE = 3.4  # px per point of the 2025-26 page (its image is about 4.17)
IMAGE_CLIP = (0, 0, 1224, 694)  # pt
# the 2022-23 page (pt) on the map image (px), registered with tools/trailmap/register_pages.py (SIFT matches, RANSAC:
# 1361 inliers, median residual 0.54 px): x = a pt_x + b pt_y + c, y = d pt_x + e pt_y + f
AFFINE = (1.6574043, -0.0000006, -96.8947, -0.0001491, 1.6571330, -143.6051)
SCALE = (AFFINE[0] + AFFINE[4]) / 2  # map px per point (the shear, under 0.4 px across the page, left out)
_x0, _y0 = -AFFINE[2] / AFFINE[0], -AFFINE[5] / AFFINE[4]
CLIP = (_x0, _y0, _x0 + 4162 / SCALE, _y0 + 2360 / SCALE)  # points of the 2022-23 page
SOURCE = ("Gore Mountain 2025-26 trail map: the 2022-23 export's run strokes (skimap.org 23116) registered on the "
          "2025-26 PDF's image, and the middles of the slopes painted with no line, "
          'tools/trailmap/resorts/gore/prepare.py; percent of the map image')
COLLECT = ('--max-size', '14')  # pdf_glyphs.py: the letters are up to 10 pt
SYMBOL_REACH = 23  # pt from a name's first or last character to its symbol
END_REACH = 12  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 6  # pt: a name printed beside its line
ALONG_NEAREST = True
GROUPED = True  # the slopes' pieces carry their run's name (prepare.py)

# the resort's own list of its runs (the legend of its 2024-25 map, skimap.org 29926; legend.py reads it): area ->
# rating -> names. Its 81 trails and 27 glades agree with the counts on this season's map's area badges
_G, _B, _K, _KK = 'circle', 'square', 'diamond', 'double-diamond'
LIST = {
    'northwoods': {
        _G: ['Starting Gate', 'Jibland', 'Bear Cub Run', 'Ruby Run', 'Sunway', 'Lower Sunway', "Pete's Paradise", 'Jamboree'],
        _B: ['Quicksilver', 'Otter Slide', 'Foxlair', '3B', 'Ward Hill', 'Little Dipper', 'Twin Fawns', 'Upper Sleighride',
             'Lower Sleighride', 'The Arena', 'Showcase', 'Twister', 'Crystal', 'Tower 6', 'Jug Handle', '1A', '2B',
             'Wild Air', 'Pot Luck', 'Forever Wild', 'Otter Slide Glades'],
        _K: ['Fairview', 'Chatterbox Glades', 'The Trench', 'Twister Glades']},
    'north-side': {
        _G: ['The Loop', 'Pete Gay'],
        _B: ['Upper Wood In', 'Wood Out', 'North Star', 'Powder Pass', 'Sleeping Bear', 'Tahawus', 'Hedges', 'Rabbit Run'],
        _K: ['Tahawus Glades']},
    'high-peaks': {
        _B: ['Upper Steilhang', 'Santanoni', 'Cloud', 'Little Cloud', 'Lower Cloud Traverse', 'Wood Lot North',
             'Wood Lot South', 'Woodchuck', 'Lower Wood In Traverse'],
        _K: ['Lower Darby', 'Hullabaloo', 'Darby Woods', 'Dark Side Glades', 'Birch Bark Alley', 'MacIntyre Glades'],
        _KK: ['Lower Steilhang']},
    'straight-brook': {
        _B: ['The Glen', 'Headwaters', 'Dell', 'Mica'],
        _K: ['Chatiemac', 'Hawkeye', 'Open Pit', 'Mineshaft Glades', 'Straight Brook Glades', 'Chatiemac Glades',
             'The Narrows'],
        _KK: ['The Rumor', 'Lies', 'Upper Darby', 'Double Barrel']},
    'topridge': {
        _B: ['Pine Knot', 'Tannery', 'Lower Uncas'],
        _K: ['Uncas', 'Topridge', 'High Pines Glades', 'Kill Kare Glades', 'Pinebrook Glades', 'Cave Glades']},
    'burnt-ridge': {
        _B: ['Echo', "Cedar's Traverse", "Twister's Little Sister", 'Paradox', 'The Gully', 'Backwoods',
             "Eagle's Nest Crossover"],
        _K: ['Sagamore', 'Cirque Glades', 'Sagamore Glades', 'Abenaki Glades', 'Barkeater Glades', 'Boreas Glades']},
    'ski-bowl': {
        _G: ['Village Slopes', 'Peaceful Valley'],
        _B: ["Half 'n' Half", 'Pipeline Traverse', 'The Peace Pipe', 'The Oak Ridge Trail', 'Moxham'],
        _K: ['Hudson', "JJ's Glades"],
        _KK: ['46er', 'Ski Bowl Glades']},
}
# the elevations printed on the map (Gore Mountain 3600', Bear Mountain 3200', Burnt Ridge Mountain 2735', Little Gore
# Mountain 1900'); the North Side's the top of its quad (OpenStreetMap's line on the USGS's 10 m elevation model,
# tools/trailmap/lift_tops.py)
AREAS = [('straight-brook', 'Straight Brook', 3600), ('high-peaks', 'High Peaks', 3600), ('topridge', 'Topridge', 3200),
         ('northwoods', 'Northwoods', 3200), ('north-side', 'North Side', 2962),
         ('burnt-ridge', 'Burnt Ridge Mountain', 2735), ('ski-bowl', 'North Creek Ski Bowl', 1900)]
AREA_OF = {n: a for a, d in LIST.items() for names in d.values() for n in names}
RATING = {n: s for d in LIST.values() for s, names in d.items() for n in names}
NAMES = sorted(RATING)
AS_PRINTED = False
# printed in brown, their legend's word GLADES or not
GLADES = {n for n in NAMES if n.endswith('Glades')} | {
    'Forever Wild', 'The Trench', 'Rabbit Run', 'Darby Woods', 'Birch Bark Alley', 'The Narrows', 'Double Barrel'}
PARKS = {'Jibland', 'Upper Sleighride', 'Lower Sleighride', 'The Arena', '2B', 'Wild Air', 'Pot Luck'}  # an orange pill


def area(c):
    raise ValueError(f'a name at {c} that the list does not have: DROP it or RENAME it')


def is_name(label):
    return True  # prepare.py keeps the names' colours alone


# where the 2022-23 export draws Jibland's two strokes (orange there, green this season): their first points (map px)
GREEN_PARK = [(1754, 1972), (1765, 2024)]
# spaces read inside a word (narrow letters): what is read -> what is printed
SPACES = [('GLAD ES', 'GLADES'), ('MI CA', 'MICA'), ('P ASS', 'PASS'), ('HAND LE', 'HANDLE'), ('STEILHAN G', 'STEILHANG'),
          ('STRAIG HT', 'STRAIGHT')]
# what the 2022-23 page prints that this season's map prints elsewhere or not at all (near a point, map px): the
# parks' M, M-L and S-M marks (pills with no letters now), Bear Cub Run's name and circle, Half 'n' Half (a glade then,
# its name in brown; a run now) and its square
GONE = {'labels': [('MIL', (1078, 834)), ('MIL', (1215, 901)), ('MIL', (1169, 1020)), ('MIL', (1080, 1102)),
                   ('MIL', (1286, 1327)), ('MIL', (1342, 1708)), ('LIXL', (1218, 1475)), ('LIXL', (1398, 1564)),
                   ('SIM', (1779, 1972)), ('BEAR CUB RUN', (1120, 1917)), ("HALF 'N ' HALF", (3085, 1600)),
                   ('GLADES', (3070, 1619)), ('OTTER SLIDE GLADES', (699, 1416)), ('THE TRENCH', (1176, 912)),
                   ('FOREVER WILD', (1307, 1374))],
        'symbols': [(1078, 1910), (3057, 1635)]}
# and what it prints there now, read on crops of this season's image: a name with its first and last characters'
# centres, a symbol with its own (map px)
NEW_LABELS = [('BEAR CUB RUN', (1148, 1923), (1215, 1944)), ("HALF 'N' HALF", (3061, 1643), (3121, 1630)),
              ('OTTER SLIDE GLADES', (665, 1433), (761, 1433)), ('THE TRENCH GLADE', (1160, 889), (1229, 943)),
              ('FOREVER WILD GLADE', (1293, 1348), (1334, 1426))]
NEW_SYMBOLS = [('circle', (1139, 1919)), ('square', (3134, 1624)),
               # the runs with a park: their rating by the pill, where the 2022-23 page has the pill alone
               ('square', (1091, 839)), ('square', (1180, 1052)), ('square', (1090, 1102)), ('square', (1218, 1487)),
               ('square', (1399, 1557)), ('circle', (1764, 1972)),
               ('diamond', (1149, 878)), ('square', (1285, 1334))]  # The Trench's and Forever Wild's, without one there

# names printed on two or three lines, in reading order
JOIN = [('UPPER', 'DARBY'), ('OPEN', 'PIT'), ('MINESHAFT', 'GLADES'), ('LOWER', 'DARBY'), ('LOWER', 'STEILHANG'),
        ('DOUBLE', 'BARREL'), ('LITTLE', 'CLOUD'), ('LOWER', 'CLOUD TRAVERSE', 'to BEAR MOUNTAIN'),
        ('STRAIGHT', 'BROOK', 'GLADES'), ('THE', 'GLEN'), ('BIRCH BARK', 'ALLEY'), ('CHATIEMAC', 'GLADES'),
        ('UPPER', 'WOOD IN'), ('LOWER WOOD IN TRAVERSE', 'to GORE MOUNTAIN'), ('KILL KARE', 'GLADES'),
        ('PIPELINE TRAVERSE', 'to LITTLE GORE MOUNTAIN'), ('TAHAWUS', 'GLADES'), ('JUG', 'HANDLE'),
        ("TWISTER'S", 'LITTLE SISTER'), ('OTTER', 'SLIDE'), ("EAGLE'S NEST CROSSOVER to", 'BURNT RIDGE MOUNTAIN'),
        ('CEDARS TRAVERSE to', 'BURNT RIDGE MOUNTAIN')]
JOIN_GAP = 14  # pt
TWO_LINE = {' '.join(parts) for parts in JOIN}
RENAME = {'THE TRENCH GLADE': 'The Trench', 'FOREVER WILD GLADE': 'Forever Wild',
          'LOWER CLOUD TRAVERSE to BEAR MOUNTAIN': 'Lower Cloud Traverse',
          'LOWER WOOD IN TRAVERSE to GORE MOUNTAIN': 'Lower Wood In Traverse',
          'PIPELINE TRAVERSE to LITTLE GORE MOUNTAIN': 'Pipeline Traverse',
          "EAGLE'S NEST CROSSOVER to BURNT RIDGE MOUNTAIN": "Eagle's Nest Crossover",
          'CEDARS TRAVERSE to BURNT RIDGE MOUNTAIN': "Cedar's Traverse",
          'MACINTRYE GLADES': 'MacIntyre Glades'}  # as the map prints it
SPLIT = {}
# lodges, bridges and the reservoir
DROP = [(t, None) for t in ('STRAIGHT BROOK', 'LODGE', 'SADDLE', 'BASE', 'NORTHWOODS', 'SKI BOWL', 'YURT', 'PAVILION',
                            'WARMING', 'HUT', 'RESERVOIR', 'ROARING BROOK', 'BRIDGE', 'PIPELINE', "EAGLE'S NEST")]
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
DEFAULT_SYMBOL = {}
NO_LINE = {}
# printed beside or across their line, not in a gap of it
NO_STRETCH = {'Wood Lot North', 'The Loop', 'Lower Uncas', 'Paradox', 'Crystal', 'Jibland'}
LABEL_LINE = {'Bear Cub Run', 'Lower Sleighride'}  # in a gap of their line
