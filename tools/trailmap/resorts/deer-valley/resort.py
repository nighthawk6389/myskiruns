"""Deer Valley's 2026-27 trail map (Rad Smith's painting, Hail Peak now open): two exports of the same artwork on
skimap.org: the print of 2026-11-05 (map 48005: one 10728x6930 image in a PDF, the map image at half its size) and the
resort's web map as a PDF (map 49250: trail lines as strokes and names as outlined glyphs over a coarse painting, the
interactive map's own artwork, resorts-interactive.com map 1815). The lines, names and symbols are the web export's,
registered on the print (AFFINE). Its lines and symbols lie on the print's; 18 names it sets as text, in a substitute
font and off their place: read on the print (TEXT_NAMES); some of its lifts have slipped (Pioche Express, Neptune
Express), which the app doesn't draw. prepare.py extracts it; read by tools/trailmap/pdf_resort.py."""
import json
import os
import re

# the map image: the print's whole picture at half its size (px: x0, y0, x1, y1)
BOX = (0, 0, 5364, 3465)
# the web export's page (pt) on it (px), registered with tools/trailmap/register_pages.py (SIFT matches on the page's
# render, RANSAC: 2674 inliers, median residual 0.075 px): x = a pt_x + b pt_y + c, y = d pt_x + e pt_y + f
AFFINE = (1.5282125, -0.0000103, -109.9708, 0.0000003, 1.5282076, -228.5833)
SCALE = (AFFINE[0] + AFFINE[4]) / 2  # map px per PDF point (the shear, under 0.01 px here, left out)
_x0, _y0 = (BOX[0] - AFFINE[2]) / AFFINE[0], (BOX[1] - AFFINE[5]) / AFFINE[4]
CLIP = (_x0, _y0, _x0 + (BOX[2] - BOX[0]) / SCALE, _y0 + (BOX[3] - BOX[1]) / SCALE)  # PDF points
# the interactive map's SVG (its units) on the map image (px): fitted on the line pieces (tools/trailmap/vicomap.py fit)
VICOMAP_AFFINE = (0.9447050, 0.0000156, -216.9223, 0.0000141, 0.9446502, 80.8387)
SOURCE = ('Deer Valley 2026-27 trail map: the web export (skimap.org 49250), its 2.1 pt green, blue and black strokes '
          'registered on the print of 2026-11-05 (skimap.org 48005), tools/trailmap/resorts/deer-valley/prepare.py; '
          'percent of the map image')
SYMBOL_REACH = 20  # pt from a name's first or last character (or its middle) to its symbol
SYMBOL_CENTRE = True  # bowls', glades' and chutes' symbols are printed under the middle of their name
END_REACH = 12  # pt from a name's end (or its symbol: printed a little apart, in the gap) to the end of the line
ALONG = 4.5  # pt: a name printed beside its line, about a character's height off it


# the names the web export sets as text, a substitute font in the wrong place: their characters' centres along the name
# on the print (map px: first, any bends, last), read on crops
TEXT_NAMES = [
    ('Uno', [(1363, 2084), (1386, 2086)]), ('White Owl', [(2924, 2378), (2977, 2320)]),
    ('Clipper', [(2761, 342), (2786, 302)]), ('Dream', [(2714, 438), (2748, 465)]),
    ('Pirate King', [(1034, 2246), (1089, 2194)]), ('Pirate King', [(1445, 2192), (1518, 2193)]),
    ('Green Monster', [(2711, 381), (2751, 378), (2760, 382), (2776, 432)]),
    ('Northern Light', [(2819, 545), (2870, 575), (2902, 611)]), ('Exchange', [(1666, 696), (1726, 673)]),
    ('Conflict', [(489, 1072), (536, 1098)]), ('Eclipse', [(246, 1438), (273, 1399)]),
    ('Olympia', [(434, 1154), (460, 1203)]), ('Olympia', [(536, 1330), (576, 1367)]),
    ('Hill Yeah', [(476, 1020), (525, 1052)]), ('Hill Yeah', [(407, 1360), (448, 1316)]),
    ('Hill Yeah', [(414, 1592), (436, 1646)]), ('Roaring Lion', [(379, 1375), (365, 1286)]),
    ('Euclid', [(282, 1493), (312, 1462)])]


def is_name(label):
    """The trail names: the names' layer, drawn before the lift names (Sultan Express, from 8842 on), the lodges',
    peaks' and elevations' (TEXT_NAMES' own numbers come before them all)."""
    return label['seq'] < 8840


# the resort's trail report (report.json: the 2026-27 list, every trail with its mountain and rating). Its runs split
# into (Upper), (Mid) and (Lower) are printed as one name, once or several times along the run, with one rating
# (Big Stick's lower part is advanced intermediate, its upper intermediate: both blue): one trail each.
REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']


def _base(name):
    return re.sub(r'\s*\((?:Upper|Mid|Lower)\)$', '', name)


# names as the report spells them (pdf_resort.py matches a printed name to one by its letters alone: the map
# prints Lakeshore, straddle Bug), but for two the map spells better: Ruins of Pompeii (the
# report's Ruins Of Pompeii) and Miner's Delight (its Miners Delight; the report keeps every other apostrophe)
NAMES = sorted({_base(n) for n, _a, _r in REPORT} - {'Ruins Of Pompeii', 'Miners Delight'})
AS_PRINTED = True  # names are shown as printed or, where the report lists them, as it spells them
# the report's mountains, each with its elevation as the map prints it
AREAS = [('bald-mountain', 'Bald Mountain', 9400), ('bald-eagle', 'Bald Eagle Mountain', 8400),
         ('flagstaff', 'Flagstaff Mountain', 9100), ('empire', 'Empire', 9570), ('lady-morgan', 'Lady Morgan', 9000),
         ('park-peak', 'Park Peak', 9350), ('big-dutch', 'Big Dutch Peak', 8170), ('keetley', 'Keetley Point', 7770),
         ('pioche', 'Pioche Point', 7244), ('little-baldy', 'Little Baldy Peak', 7950),
         ('hail-peak', 'Hail Peak', 7585)]
_AREA_ID = {name: aid for aid, name, _e in AREAS}
AREA_OF = {_base(n): _AREA_ID[a] for n, a, _r in REPORT}
AREA_OF.update({'Ruins of Pompeii': AREA_OF['Ruins Of Pompeii'], 'Miner’s Delight': AREA_OF['Miners Delight'],
                'Lower Lily': AREA_OF['Lily'], 'Lower Magnet': AREA_OF['Magnet']})


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


# names printed in parts (two lines, one under the other), in reading order
JOIN = [('Dream', 'Meadow'), ('Anchor', 'Trees'), ('Daly', 'Bowl'), ('Quincy', 'Knoll'), ('Daly', 'Chutes'),
        ('Perseverance', 'Bowl'), ('Mayflower', 'Bowl'), ('Lady Morgan', 'Bowl'), ('Mayflower', 'Chutes'),
        ('Ontario', 'Bowl'), ('Sunset', 'Glade'), ('DT’s', 'Trees'), ('Black', 'Forest'), ('Gumby', 'Glade'),
        ('Gilt', 'Edge'), ('Son of', 'Rattler'), ('Mayflower', 'Link'), ('Sil ver', 'Link'), ('Rising', 'Star'),
        ('Yes', 'YouDo'), ('White', 'Owl'), ('Lucky', 'Bud'), ('Littl e', 'Kate'), ('Lower', 'Lily')]
JOIN_GAP = 20  # pt between the parts' glyph centres (Little Kate's two lines are 19 apart)
TWO_LINE = {' '.join(p) for p in JOIN}
NO_STRETCH = set()
LABEL_LINE = set()
# Magnet is drawn twice at one spot, the first time misspelt (Magent) and hidden under the second
DROP = [('Magent', None)]
RENAME = {'Mtn. Daisy': 'Mountain Daisy'}  # the report's spelling
KEEP_ID = {'Pirate King': 'viola'}  # Viola's line, renamed for 2026-27: marks and votes stay with it
EXTRA = []
SYMBOL_FIX = []
# the unnamed "symbols" left: the black pick-and-shovel icons' and the peaks' small shapes, and squares repeated
# along a run's line (Jordanelle's, Free Will's, Redemption's): no run of their own
LOOSE_SYMBOLS = 'icon shapes and squares repeated along their own run'
# names printed twice with two symbols (the interactive map draws two parts of each, in the two ratings): the report's
# rating. Bluebell and Solid Muldoon: a circle and a square, blue; Solace: a square and a diamond, blue; Stein's Way:
# a square and a diamond, black. Exchange's circle is off its place on the web export: read on the print (x1.png)
RATING = {'Exchange': 'circle', 'Bluebell': 'square', 'Solid Muldoon': 'square', 'Solace': 'square',
          "Stein's Way": 'diamond'}
SYMBOL_OF = []
DISPLAY = {}
GLADES = set()
PARKS = set()
NO_LINE = {}
