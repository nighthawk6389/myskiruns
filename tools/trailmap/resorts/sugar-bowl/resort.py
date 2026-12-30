"""Sugar Bowl's 2026-27 trail map as its interactive map draws it (sugarbowl.com/interactive-map): James Niehues's
painting under two SVGs, every run's line, name and symbol in a group numbered as the resort's conditions page numbers
it. prepare.py extracts it; read by tools/trailmap/pdf_resort.py."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = (0, 100, 1190, 815)  # the part of the page kept, in its units (1190 x 835): the sky above and the edge below off
SCALE_SVG = 3  # map px per SVG unit
CLIP = (0, 0, (VIEW[2] - VIEW[0]) * SCALE_SVG, (VIEW[3] - VIEW[1]) * SCALE_SVG)  # the map's units here are its px
SCALE = 1
SOURCE = ("Sugar Bowl interactive map's run lines (sugarbowl.com), tools/trailmap/resorts/sugar-bowl/prepare.py; "
          'percent of the map image')
GROUPED = True  # every line piece and symbol carries its run's name
SYMBOL_REACH = 36  # px from a name's first or last letter to its symbol
END_REACH = 30  # px from a name's end (or its symbol) to the end of the line that runs into it
ALONG = 12  # px: a name printed beside its line

# the conditions page (report.json: status_report.py): [name, lift, rating, group id]
_ROWS = json.load(open(os.path.join(HERE, 'report.json')))['trails']
# its names, but the map's own where the page shortens one (or leaves it out: The Palisades), or has two of a name
_PRINTED = {'63': 'Sunset Boulevard Upper', '64': 'Sunset Boulevard Lower', '5001': 'Steamers', '42': 'Station "B"',
            '4007': 'Silver Belt', '4013': 'The Palisades', '4014': 'Lincoln East Face'}
# on the page, not on the map: a way back from White Pine, and two short links by Lonesome Pine and MacTavish
NOT_DRAWN = {'71': 'Parking Return', '17': 'LP Fingers', '12': 'Mac Runout'}
NAME_OF = {i: _PRINTED.get(i, n) for n, _l, _r, i in _ROWS if i not in NOT_DRAWN}
RATED = {i: r for _n, _l, r, i in _ROWS}
# "(Open as Conditions Permit)" by two names, the arrow from Lincoln East Face's: no part of the name, which its group
# draws first or last
NOTED = {'13001': 'last', '4013': 'first', '4014': 'first'}
NAMES = sorted(NAME_OF.values())
AS_PRINTED = False
# the areas are the mountains, each with the height printed on the map
AREAS = [('mt-judah', 'Mt. Judah', 8238), ('mt-lincoln', 'Mt. Lincoln', 8383), ('mt-disney', 'Mt. Disney', 7953),
         ('crows-nest-peak', "Crow's Nest Peak", 7954)]
_OF_LIFT = {'Jerome Hill Express': 'mt-judah', 'Mt. Judah Express': 'mt-judah', 'Summit Chair': 'mt-judah',
            'White Pine': 'mt-judah', 'Flume Carpet': 'mt-judah', 'Mt. Lincoln Express': 'mt-lincoln',
            'Christmas Tree Express': 'mt-lincoln', 'Mt. Disney Express': 'mt-disney', 'Nob Hill': 'mt-disney',
            "Crow's Peak": 'crows-nest-peak'}
AREA_OF = {NAME_OF[i]: _OF_LIFT[lift] for _n, lift, _r, i in _ROWS if i in NAME_OF}
PARKS = {NAME_OF[i] for i in NAME_OF if RATED[i] == 5} | {'The Condor'}
GLADES = set()


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} that the report does not list: give it an area in AREA_OF')


COLOR_SYMBOL = {}
JOIN = []
TWO_LINE = set()
# printed beside their line, not in it: Fuller's Folly right of it, Crow's Traverse above its gap; Crowley's Fingers on
# two lines between its three
NO_STRETCH = {"Fuller's Folly", "Crow's Traverse", "Crowley's Fingers"}
# printed along their slope with no line drawn: the overlay runs along the name, to its symbol
LABEL_LINE = {"Bill Klein's Schuss", 'Broken Axle', 'Caboose', "Caleb's Way", 'Century Club', 'Chipmunk', 'Easy Street',
              'Gold Rush', 'Hari-Kari Gully', "Henderson's Bowl", 'Hidden Gully', "Kerby's", 'MacTavish Upper',
              'Montgomery', 'Railroad Run', 'River Run Gully', 'Steilhang Gully', 'Tunnel',
              'Union Pacific'}  # (its short line goes on above its square)
DROP = []
RENAME = {}
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
RATING = {}
DEFAULT_SYMBOL = {}
DISPLAY = {}
NO_LINE = {}
