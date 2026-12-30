"""Powder Mountain's 2026-27 trail map: the PDF its trail map page links, one page of two flattened images with the
lines and names baked in: the upper map (the front) and the lower one (Lightning Ridge, DMI, Powder Country and Woody's
World from the other side). Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and
decisions.py, which take NAMES, AREA_OF and the rest from here); prepare.py takes the two images out and routes the
lines read in names.py."""
import json
import os

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same); the maps
# themselves say "See Upper Map" and "See Lower Map"
PANELS = [('upper', 'Upper Map'), ('lower', 'Lower Map')]
# panel -> its image in the PDF (px), the part of it with runs (px; names.py is in px of the whole image), the scale
SHEETS = {'upper': ((8983, 4014), (1450, 380, 7650, 3914), 0.75), 'lower': ((6535, 2908), (1150, 60, 6250, 2660), 0.85)}

# the trail report (report.json: status_report.py): [name, the lift or terrain it is listed under, rating]
_ROWS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
# the report's headings; tops as printed (Hidden Lake 8,900 ft, where Woody's World starts too, Sundown 8,600, the DMI
# lift's as well, James Peak 9,422, Baldy over Powder Country 8,450), the others' the lift's (OpenStreetMap) on the USGS
# elevation model, Cobabe Canyon's the Foxtrot lift's
AREAS = [('hidden-lake', 'Hidden Lake', 8900), ('timberline', 'Timberline', 8715), ('sundown', 'Sundown', 8600),
         ('sunrise', 'Sunrise', 8862), ('paradise', 'Paradise', 8505), ('lightning-ridge', 'Lightning Ridge', 9002),
         ('cobabe-canyon', 'Cobabe Canyon', 8889), ('james-peak', 'James Peak', 9422), ('dmi', 'DMI', 8600),
         ('powder-country', 'Powder Country', 8450), ('woodys-world', "Woody's World", 8900)]
_AREA = {'Hidden Lake Express': 'hidden-lake', 'Timberline': 'timberline', 'Sundown Express': 'sundown',
         'Sunrise': 'sunrise', 'Paradise Express': 'paradise', 'Lightning Ridge': 'lightning-ridge',
         'Cobabe Canyon': 'cobabe-canyon', 'James Peak': 'james-peak', 'DMI': 'dmi',
         'Powder Country': 'powder-country', "Woody's World": 'woodys-world', "Lefty's Canyon": 'leftys-canyon'}
_NOT_PRINTED = {'Boardercross', 'Bootleg', 'Cloud Kicker', 'Colt 45', 'Hidden Lake', 'Hooch', "Lefty's Left",
           'Moonshine Bowl', 'Short Fuse', 'Spring Creek', 'Sun Catcher'}  # the report's trails neither map prints
AREA_OF = {n: _AREA[a] for n, a, _r in reversed(_ROWS) if n not in _NOT_PRINTED}  # its first heading, where it has two
AREA_OF.update({  # on the maps alone
    'Lay of the Land': 'cobabe-canyon', 'Eden to Paradise': 'sunrise', 'Ojeebus': 'sunrise', 'Grizzly Run': 'timberline',
    'Short Snort': 'timberline', 'Angus': 'timberline', 'Skills Park': 'hidden-lake', 'Jump Line': 'hidden-lake',
    'Rail Garden': 'hidden-lake', 'Pinball Alley': 'hidden-lake', 'Lightning Ridge (Traverse)': 'lightning-ridge'})
AREA_OF['Sun Slope'] = 'timberline'  # it ends at the Timberline lift; the report lists it under Paradise too
NAMES = sorted(AREA_OF)
AS_PRINTED = False
GLADES = set()
PARKS = {'Hidden Lake Terrain Park', 'Skills Park', 'Jump Line', 'Rail Garden', 'Pinball Alley'}
NO_LINE = {'North Slope': 'Its name and blue square in the trees between Sunrise and Sanctuary, with no line drawn: marker at the square',
           'Hidden Lake Terrain Park': "The terrain park's sign, over its four lines (Skills Park, Jump Line, Rail Garden, Pinball Alley): marker at the sign"}
