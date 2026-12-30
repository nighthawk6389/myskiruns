"""Heavenly, the main painting: the California and Nevada sides (the 2026-27 PDF's page above the blue band,
../../prepare.py). Trail lines are blue, green and dark outlines, solid or dashed; most runs have no line of their own:
their names are printed along the painted cuts. Names are dark outlined glyphs, or live text where this edition adds
or changes them, the symbol just before the name. Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location('heavenly', os.path.join(os.path.dirname(__file__), '../../resort.py'))
TOP = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TOP)

CLIP = TOP.PAGE['main']  # the panel's part of the page (pt)
SCALE = TOP.SCALE  # map px per PDF point
SOURCE = ('Heavenly 2026-27 trail map PDF (skimap.org 51080), main painting; its outlined blue, green and dark lines, '
          'tools/trailmap/resorts/heavenly/prepare.py; percent of the map image')
SYMBOL_REACH = 8  # pt from a name's first or last character to its symbol
END_REACH = 6  # pt from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 4.5  # pt: a name printed beside its line, about a character's height off it
ALONG_NEAREST = True
ALONG_FIRST = True
NO_STRETCH_BESIDE = True


def is_name(label):
    """The trail names: the layer of names drawn after the lines, and at the page's end those this edition adds or
    changes (the lifts' names, elevations, peaks and the boundary are drawn between them; the last red box, the Galaxy
    lift's, among the new ones)."""
    return 4700 <= label['seq'] < 8400 or (10700 <= label['seq'] < 11300 and label['seq'] != 10922)


# names printed in parts (on two lines, or either side of a lift line), in reading order
JOIN = [('MILKY WAY', 'BOWL'), ('DIPPER', 'WOODS'), ('ARIES', 'WOODS'), ('STAGECOACH', 'WOODS'), ('NEVADA', 'WOODS'),
        (('GALAXY', (690, 2094)), 'WOODS'), ('THE', 'BURN'), ('SKI WAYS', 'GLADES'), ('UPPER', 'NORTH BOWL'),
        ('UPPER', 'CALIFORNIA TRAIL'), ('LOWER', 'CALIFORNIA TRAIL'), ('UPPER', 'VON SCHMIDT'),
        ('LOWER', 'VON SCHMIDT'), ('POWDERBOWL', 'RUN'), ('POWDER BOWL', 'WOODS'), ('GROOVE', 'PARK'),
        ('EAST BOWL', 'WOODS'), ('ENCHANTED', 'FOREST'), ('KILLEBREW', 'CANYON'), ('MOTT', 'CANYON'),
        ('ROCKY', 'POINT'), ('BOUNDARY', 'CHUTES'), ('SKY', 'CANYON')]
JOIN_GAP = 30  # pt between the parts' glyph centres (SKY CANYON is printed either side of a lift)
# names printed on two lines (no stretch along them); Sky Canyon is one line either side of a lift
TWO_LINE = {' '.join(t if isinstance(t, str) else t[0] for t in p) for p in JOIN} - {'SKY CANYON'}
NO_STRETCH = {'Ridge Run Lower'}  # one label on three lines, beside its line
# runs drawn with no line, their names printed along them: the stretch along the printed name (from its symbol) is
# their overlay. Bowls, faces, woods, glades, the canyons' chutes, the parks and the learning areas are markers.
LABEL_LINE = {'Perimeter', 'Outlaw', 'Galaxy', 'Milky Way', 'Dipper Line', 'Meteor', "Jack's", '$100 Saddle',
              'Stagecoach Upper', "Emily's Run", 'Boulder Chute', 'Stagecoach Lower', 'Stagecoach Return', 'Cloud Nine',
              'The Pines', 'Aries', '49er', 'Cascade', "Sam's Dream", 'Tamarack Return', 'Big Easy', "Ellie's Swing",
              'Sky Express Line', 'Sky Canyon', 'Swing Trail', 'Fall Line', 'Waterfall', 'Powder Line', "Stein's Way",
              'Pistol', 'Gunbarrel Upper', 'Gunbarrel Lower', 'World Cup', 'Mineshaft Upper', 'Ridge Way',
              # names printed below or beside their line's end, the run going on along the name: Nova's below the end of
              # its line from Big Dipper, Silver Spur's and Easy Street's off the lines at the top of the gondola
              'Nova', 'Silver Spur', 'Easy Street', 'Pinnacles'}
# the pointer to the inset (SEE INSET BELOW, a sign), and the two carpet runs with no line, which the inset prints larger
DROP = [(t, None) for t in ('SEE NSET', 'BELO', 'BLACK BEAR', 'RED FIR')]
# as the trail report names them, where the map prints them another way (NAMES spells the rest)
RENAME = {'SKI WAYS GLADES': 'Ski Way Glades', 'POWDER BOWL WOODS': 'Powderbowl Woods',
          'GROOVE PARK': 'Groove Terrain Park', 'LAKEVIEW PARK': 'Lakeview Terrain Park', 'CLOUD 9': 'Cloud Nine',
          'GROOVE': 'Groove Trail', 'PIONEER': 'Pioneer Trail', 'UPPER NORTH BOWL': 'North Bowl Upper',
          'UPPER DIPPER RETURN': 'Dipper Return Upper', 'LOWER DIPPER RETURN': 'Dipper Return Lower',
          **{f'{part.upper()} {name.upper()}': f'{name} {part}' for part in ('Upper', 'Lower') for name in (
              'California Trail', 'Comstock', 'Gunbarrel', 'Mineshaft', 'Ridge Run', 'Stagecoach', 'Von Schmidt', 'Mombo')},
          'UPPER OLYMPIC DOWNHILL': 'Olympic Down Hill Upper', 'LOWER OLYMPIC DOWNHILL': 'Olympic Down Hill Lower',
          'LONE WOLF': 'Lone Wolf',
          'UPPER LIZ’S': "Liz's Upper", 'LOWER LIZ’S': "Liz's Lower",
          # read as printed: the glyphs' word gaps
          '$1 OO SADDLE': '$100 Saddle', 'POMA TR AIL': 'Poma Trail',
          # a name the report doesn't list, and Mott and Killebrew Canyons' chutes and lines: as printed, in the case
          # the app shows
          'RIM TRAIL': 'Rim Trail',
          'STATELINE CHUTE': 'Stateline Chute', 'THE FINGERS': 'The Fingers', 'RAMARRAH’S': "Ramarrah's",
          'OUTER LIMITS': 'Outer Limits', 'PIPELINE': 'Pipeline', 'BOUNDARY CHUTES': 'Boundary Chutes',
          'ROCKY POINT': 'Rocky Point', 'PROMISE LAND': 'Promise Land', 'HEMLOCK': 'Hemlock', 'NORTH 40': 'North 40',
          'ERNIE’S': "Ernie's", 'BOB’S BOULEVARD': "Bob's Boulevard", 'SWEETWATER': 'Sweetwater', 'BILL’S': "Bill's",
          'SNAKE EYES': 'Snake Eyes', 'HULLY GULLY': 'Hully Gully', 'THE “Y”': 'The "Y"', 'PINENUTS': 'Pinenuts',
          'SOUTHERN COMFORT': 'Southern Comfort', 'ON HOLD': 'On Hold'}
# the run on the Boulder carpet: its circle beside the lift's box, BOULDER CARPET, which names both
EXTRA = [('Boulder Carpet Run', 1282, 3281, 'circle')]
SYMBOL_FIX = []
# symbols out of reach of their names (printed under the middle of a name on two lines, or below a name): the
# woods', bowls' and faces' diamonds under their names, Hogsback's, East Bowl's, Maggie's Canyon's; Upper Gunbarrel's
# and Bohemian Grove's before their names' starts; those of names on two lines, beside one of them
SYMBOL_OF = [((3900, 2467), 'East Bowl'), ((3874, 2220), 'The Face'), ((3763, 2461), 'East Bowl Woods'),
             ((3694, 1661), 'Powderbowl Woods'), ((4163, 2208), 'Hogsback'),
             ((1511, 2732), 'Nevada Woods'), ((1135, 2403), 'Stagecoach Woods'), ((1438, 1700), 'Aries Woods'),
             ((1043, 1256), 'Dipper Woods'), ((1129, 770), 'Milky Way Bowl'), ((692, 2060), 'Galaxy Woods'),
             ((2592, 1936), "Maggie's Canyon"), ((3976, 2279), 'Gunbarrel Upper'), ((1382, 2786), 'Bohemian Grove'),
             ((1874, 1774), 'Von Schmidt Lower'), ((1716, 2187), 'Olympic Down Hill Upper'),
             ((985, 2617), 'Olympic Down Hill Lower'), ((3214, 953), 'Ridge Run Lower')]
# Mott and Killebrew Canyons' chutes, printed with no symbol: the canyons' double diamond (expert terrain through
# gates, the trail report's Extreme)
DEFAULT_SYMBOL = {nm: 'double-diamond' for nm in (
    'Stateline Chute', 'The Fingers', "Bob's Boulevard", "Ramarrah's", 'Sweetwater', 'Outer Limits', 'Pipeline',
    'Lone Wolf', "Bill's", 'Boundary Chutes', 'Snake Eyes', 'The "Y"', 'Rocky Point', 'On Hold', 'Promise Land',
    'Hemlock', 'North 40', "Ernie's", 'Hully Gully', 'Pinenuts', 'Southern Comfort')}
# the trail report's spelling but for its case (the map prints SKYLINE TRAIL) and Downhill, one word on the map
DISPLAY = {'The "Y"': 'The "Y"', 'Skyline trail': 'Skyline Trail', 'Olympic Down Hill Upper': 'Olympic Downhill Upper',
           'Olympic Down Hill Lower': 'Olympic Downhill Lower'}
# tree skiing printed as an area
GLADES = {'Dipper Woods', 'Aries Woods', 'Galaxy Woods', 'Stagecoach Woods', 'Nevada Woods', 'Powderbowl Woods',
          'East Bowl Woods'}
PARKS = {'Groove Terrain Park', 'Lakeview Terrain Park'}
NO_LINE = {}
NAMES = TOP.NAMES
AREA_OF = TOP.AREA_OF
KEEP_ID = TOP.KEEP_ID


def area(c):
    """A name the trail report doesn't list: its side by where it is printed."""
    return 'nevada' if c[0] < 2280 else 'california'
