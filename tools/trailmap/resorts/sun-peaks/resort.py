"""Sun Peaks' 2026-27 alpine trail map (sunpeaksresort.com's trail-maps page: one PDF page): two paintings under one
vector layer, the whole resort and, framed at the top left, the West Bowl from its other side, whose runs the main
map crowds together. Runs are 6 to 9 pt strokes on a white casing in their colours, the easiest way to the village
green dashed in light green, ski-outs and connectors yellow dashed in orange. Every name is text over its run's
line (drawn on whole under it), in its colour, its symbol a Wingdings character before it; the open faces of Gil's and the 16 glades a
name or a number with no line. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and
decisions.py, which take NAMES, AREA_OF and the rest from here); prepare.py extracts them."""
import json
import os
import re

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Full map'), ('west-bowl', 'West Bowl')]
# the trail status page's mountains, each with the top printed on the map
AREAS = [('tod-mountain', 'Tod Mountain', 6824), ('west-bowl', 'West Bowl', 6867), ('sundance', 'Sundance', 5676),
         ('mt-morrisey', 'Mt. Morrisey', 5495), ('orient-ridge', 'Orient Ridge', 5003)]
_AREA_ID = {name: aid for aid, name, _e in AREAS}
REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']


def _name(n):
    """The map prints one name where the report lists a run's upper and lower parts (Chute's apart: two names)."""
    n = n.replace('Terrain Park - ', '').replace("Ca M'a", "Ça M'a")  # (its glades', spelled without the cedilla)
    return n if n.startswith('Chute ') else re.sub(r' (Upper|Lower)$', '', n)


AREA_OF = {}
for _n, _a, _r in REPORT:
    if _n != "Gil's Area":  # the area's title on the map, no run
        AREA_OF.setdefault(_name(_n), _AREA_ID[_a])
# the ski-outs and connectors the map names that the report doesn't list, by the mountain they are on
CONNECTORS = {"Gil's Access": 'tod-mountain', "Gil's Traverse": 'tod-mountain', "Gil's Cat Track": 'tod-mountain',
              'Boundary Road': 'tod-mountain', 'Crystal Cat Track': 'tod-mountain', 'Burfield Return': 'mt-morrisey',
              'Static Cling Return': 'mt-morrisey', 'Fairways Ski-Back': 'mt-morrisey',
              'McGillivray Ski-Back': 'orient-ridge'}
AREA_OF.update(CONNECTORS)
NAMES = sorted(AREA_OF)
AS_PRINTED = False
GLADES = {n for n in NAMES if n.endswith(' Glades')}
PARKS = {'Base Camp', 'Basic Training', 'Drop Zone', 'Flight School'}
# names printed with no symbol: the glades (numbers) black, as OpenStreetMap rates them; the parks and the X-course
# blue (the report rates the course so); the ski-outs as the map's note says (7 Mile Road: "a cat track and for
# advanced skiers or riders"), else as OpenStreetMap rates them or, unrated there, as the runs they serve (Gil's
# Access: all black; McGillivray Ski-Back: off the green Orient Return)
RATING = {}
DEFAULT_SYMBOL = {'7 Mile Road': 'diamond', "Gil's Access": 'diamond', "Gil's Traverse": 'diamond',
                  "Gil's Cat Track": 'diamond', 'Static Cling Return': 'diamond', 'Boundary Road': 'square',
                  'Crystal Cat Track': 'circle', 'Burfield Return': 'circle', 'Fairways Ski-Back': 'circle',
                  'McGillivray Ski-Back': 'circle', 'PV X-Course': 'square', **{p: 'square' for p in PARKS},
                  **{g: 'diamond' for g in GLADES}}
DISPLAY = {}
RENAME = {'FAIRWAYS SKI-BACK (SKI-IN TRAFFIC ONLY)': 'Fairways Ski-Back', 'BACKDOOR': 'Back Door',
          'CGILLIVRAY SKI-BACK': 'McGillivray Ski-Back'}
JOIN = [('FALL', 'LINE'), ('SHORT', 'DRAW'), ('WEST', 'BUSHWACKER'), ('EAST', 'BUSHWACKER'), ('RICE', 'BOWL'),
        ('TIGHTEN YER', 'BOOTS'), ('FATHER', 'TOM’S'), ('FRONT', 'DOOR'), ('CRYSTAL', 'BOWL'), ('LITTLE', 'HEADWALLS'),
        ('FAIRWAYS SKI-BACK', '(SKI-IN TRAFFIC ONLY)')]
DROP = [(t, None) for t in ('SKI AREA BOUNDARY', 'SKIAREA BOUNDARY', 'SKUNK HIKE', 'GIL’S HIKE',
                          'EAST', 'Sundance')]  # (the East Village; the summit's sign: the run prints capitals)


def _key(t):
    return re.sub(r'[^a-z0-9]', '', t.lower())


# the page's other text in the names' fonts (elevations, notes, the closed areas and the boundary) names no run, nor
# do the two hikes (Skunk Hike, Gil's Hike: uphill walks); a curved name's single letters are joined later
_KEYS = {_key(n) for n in [*NAMES, *RENAME, *(p for parts in JOIN for p in parts)]}


def is_name(label):
    return len(label['pts']) == 1 or _key(label['text']) in _KEYS
