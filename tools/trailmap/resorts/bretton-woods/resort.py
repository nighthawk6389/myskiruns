"""Bretton Woods' 2026-27 alpine trail map: the PDF its maps page links, one flattened painting with the lines and names
baked in, and the Rosebrook Glades inset printed under it. Read by tools/trailmap/pdf_resort.py, panel by panel
(panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here); prepare.py renders the
two images and routes the lines read in names.py."""
import json
import os

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Bretton Woods'), ('rosebrook-glades', 'Rosebrook Glades')]
NATIVE = 4.392  # px per pt: the map image's own resolution, and names.py's px
# panel -> its part of the page (PDF points), and map px per pt
SHEETS = {'main': ((0, 0, 1233, 776.1), 3.25), 'rosebrook-glades': ((0, 785.6, 304.6, 1170), NATIVE)}

# the trail report (report.json: status_report.py): [name, heading, rating]
_ROWS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
# its headings, the glades with their mountain; the top of Mount Rosebrook as the map prints it, the others' highest
# lift top (OpenStreetMap's lifts on the USGS elevation model)
AREAS = [('mount-rosebrook', 'Mount Rosebrook', 3100), ('west-mountain', 'West Mountain', 2738),
         ('zephyr-area', 'Zephyr Area', 2647), ('mount-stickney', 'Mount Stickney', 2636)]
_AREA = {'Mount Rosebrook': 'mount-rosebrook', 'Mount Rosebrook Glades': 'mount-rosebrook',
         'West Mountain': 'west-mountain', 'West Mountain Glades': 'west-mountain',
         'Zephyr Area': 'zephyr-area', 'Zephyr Glades': 'zephyr-area', 'Stickney System': 'mount-stickney'}
AREA_OF = {n: _AREA[a] for n, a, _r in _ROWS}
AREA_OF['Park Street'] = 'mount-rosebrook'  # the terrain park, on the map alone
NAMES = sorted(AREA_OF)
AS_PRINTED = False
GLADES = {n for n, a, _r in _ROWS if a.endswith('Glades') or a == 'Stickney System'}
PARKS = {'Park Street'}
NO_LINE = {'Jump Turn': 'A glade marked by its letters alone, with no line drawn: marker at its diamond',
           'Park Street': "The terrain park, an orange pill (named in the map's key) with no line of its own: marker at the pill",
           'Snowplay Zone': 'The learning area by the base lodge, with no line drawn: marker at its smiley'}
