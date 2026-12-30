"""How Killington's 2026-27 trail map prints its trails (pdf_resort.py reads this; prepare.py makes its inputs).

One PDF page: a painting under vectors. Runs are 3 pt strokes in their colours, each name in a gap of its own line in
outlined glyphs (shapes read on contact sheets: letters.json), its symbol on the line at the name's upper end, so the
line above a symbol belongs to the name below it. A red tree marks a glade: a name and symbol, no line.

Last season's map (2025-26) was reviewed trail by trail by a person. This edition redraws hardly any line, so that
review is the first source of the names (review.json, reviewed.json: tools/trailmap/carry_review.py), the printed names
the second, and decisions.py holds what neither settles and what this map prints anew. Names and the split of a run
into parts were checked against the resort's status page (report.json, 30 December 2026).
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CLIP = (0, 95, 2626.8, 1660)  # PDF points: the map without its title strip and legend
SCALE = 1.74  # map px per PDF point
SOURCE = "Killington's 2026-27 trail map PDF (its strokes, glyphs and symbols)"
SYMBOL_REACH = 20
END_REACH = 14
ALONG = 5

LAST = json.load(open(os.path.join(HERE, 'last_trails.json')))  # last season's list: id, name, rating, peak
AREAS = [('snowshed', 'Snowshed', 2150), ('sunrise', 'Sunrise', 2456), ('ramshead', 'Ramshead', 3610),
         ('snowdon', 'Snowdon', 3592), ('skye-peak', 'Skye Peak', 3800), ('killington-peak', 'Killington Peak', 4241),
         ('bear-mountain', 'Bear Mountain', 3295)]
# spelled as this map prints them, or as the resort's page does; the run keeps its id, and with it people's marks
SPELL = {'Homerun': 'Home Run', 'Launchpad': 'Launch Pad', 'Spacewalk': 'Space Walk', 'Skye Bits': 'Skyebits',
         'Lil Stash': "Lil' Stash"}
GONE = {'Sunrise Connector'}  # printed on neither map, not on the resort's page: its line is Sunrise Trail's
AREA_OF = {SPELL.get(n, n): a for _i, n, _d, a, *_k in LAST if n not in GONE}
AREA_OF |= {'Cascade Headwall': 'killington-peak', 'Downdraft Headwall': 'killington-peak',  # printed since 2026-27
            'Cascade Runout': 'killington-peak', 'Lower Ridge Run': 'killington-peak', 'Middle Skyeburst': 'skye-peak'}
# the peak a run is on, where last season's list had another (the resort's page lists them by lift)
AREA_OF |= {n: 'snowdon' for n in ('Mouse Trap', 'Great Bear', 'Highline', "Patsy's", 'Tin Man', 'Mouse Run', 'Vagabond',
                                   'Scarecrow')}
AREA_OF |= {n: 'skye-peak' for n in ('Bittersweet', 'Northbrook Trail', 'High Road', 'Low Road', 'The Northway',
                                     'Old Superstar', 'Superstar', 'Ledgewood Yurt Trail', 'Juanita', 'Julio')}
AREA_OF |= {'Twister': 'ramshead', 'Highridge': 'snowshed', 'Highlander': 'snowshed', 'Home Run': 'killington-peak',
            'Bear Trax': 'killington-peak'}
NAMES = list(AREA_OF)
KEEP_ID = {SPELL.get(n, n): i for i, n, *_r in LAST if n not in GONE}


def area(c):
    raise ValueError(f"a name at {c} that last season's list does not have: give it an area in AREA_OF")


DROPTEXT = {'VALE', 'PARKING', 'LOT', 'R', 'T'}


def is_name(l):
    return l['text'] not in DROPTEXT and len(l['text']) > 1


# names printed in two parts, or on two lines
JOIN = [('SNOWSHED', 'CROSSOVER'), ('NORTHBROOK', 'TRAIL'), ('D REAM', 'MAKER -', 'HEADWALL'), ('DREAM', 'MAKER'), (('PIPE', (2141, 571)), ('D REAM', (2189, 550))),
        (('PIPE', (1735, 717)), ('D REAM', (1785, 703))), ("DEVIL'S", 'DEN'), ('S KYE', 'PEAK LIFTLINE'),
        ('SPACE', 'WALK'), ('THE', 'NORTHWAY'), ('BIG', 'DIPPER'), ('DOUBLE', 'DIPPER'), ('EDGEMONT /', 'WHIFFLETREE'), ('LAUNCH', 'PAD'),
        ('HIGH', 'TRAVERSE'), ('HELTER', 'SKELTER'), ('RIDGE', 'RUN'), ('SQUEEZE', 'PLAY'), ('HIGH', 'ROAD'), (('OLD',(2398,839)), ('SUPERSTAR',(2415,870))),
        ('PANIC', 'BUTTO N'), ('SOUTH RIDGE', 'LINK'), ('NIVIS', 'WALK'), (('VERTIGO',(2241,1167)), 'HEADWALL'),
        (('CASCADE',(2587,399)), ('HEADWALL',(2575,403))), ('DOWNDRAFT', ('HEADWALL',(2641,415))), ('BUNNY', 'BUSTER'), ('LOW', 'RIDER'), ('MOUSE', ('RUN',(3512,690))), ("RACER'S", 'EDGE'), ('ROYAL', 'FLUSH'),
        ('TIN', 'MAN'), ('JUG', 'HAND LE'), (('ROUNDABOUT',(1696,763)), 'GLADE'), ('B EAR', 'VIEW'), ('SUN', 'DOG'), ("CARPENTER'S", 'RUN'), ('VALLEY', 'PLUNGE'),
        ('TOUCH', 'DOWN'), ('LEARN TO', 'AREA'), ('GREAT', 'NORTHERN'), ('GREAT', 'B EAR'), ('ALPINE TRAINING', 'VENUE'), ('MOUSE', 'TRAP'), ('LEDGEWOOD', 'YURT TRAIL'), ('B EAR', 'CUB'), (('CASCADE',(2914,972)), 'RUNOUT')]
JOIN_GAP = 40
RENAME = {'LEARN TO AREA': 'Learn to Ski & Ride Area'}
# one name printed for each part of a run, each with its own symbol: told apart as the resort's page does
RENAME_AT = [((2327, 976), 'SKYELARK', 'Upper Skyelark'), ((2982, 609), 'EAST FALL', 'Upper East Fall'),
             ((1091, 2207), 'HOMESTRETCH', 'Lower Home Stretch'), ((1360, 1397), 'WILDFIRE', 'Lower Wildfire'),
             ((1779, 1050), 'SKYEBURST', 'Upper Skyeburst'), ((1526, 1309), 'SKYEBURST', 'Middle Skyeburst'),
             ((3143, 617), 'RIDGE RUN', 'Lower Ridge Run')]
# symbols nearer another name's end than their own
SYMBOL_OF = [((3406, 1031), 'Mouse Run'), ((3320, 1110), 'Great Northern'), ((2813, 513), 'Double Dipper')]
# a run printed with two ratings, one for each part: the one the review confirmed. Lil' Stash prints none: the page's
RATING = {'Bear Trax': 'square', 'Great Northern': 'square', "Needle's Eye": 'square', 'Ovation': 'diamond',
          'Royal Flush': 'diamond', 'The Jug': 'square', 'Double Dipper': 'double-diamond', 'Skyehawk': 'square',
          "Lil' Stash": 'circle'}
GLADES = [SPELL.get(r[1], r[1]) for r in LAST if 'glade' in r[4:] and r[1] != 'Spacewalk'] + [
    "Patsy's", 'Tin Man', 'Somewhere', 'Julio']  # by a red tree, no line
NO_STRETCH = [('The Stash', (1751, 979)), 'Skyewalker', 'Spillway',  # printed beside their line (The Stash: its lower name)
              ('Easy Street', (4347, 830)),  # its upper label
              'The Northway']  # on two lines: traced (decisions.py)
WHOLE_LINES = True  # every name in a gap has its stretch: nothing left to join across the map
PARKS = ['The Stash', "Lil' Stash"]
LABEL_LINE = set()
DROP = []
EXTRA = []
SYMBOL_FIX = []
DEFAULT_SYMBOL = {}
DISPLAY = {}
NO_LINE = {}
