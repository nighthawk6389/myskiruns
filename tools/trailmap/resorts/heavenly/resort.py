"""Heavenly's 2026-27 trail map PDF (skimap.org map 51080, made 2026-11-06; skiheavenly.com links no winter PDF): one
page, the main painting of the California and Nevada sides and below it the Top of Gondola inset, as two panels; its
lines and symbols vector, its names outlined glyphs or live text (prepare.py). Read by tools/trailmap/pdf_resort.py,
panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES and AREA_OF from here)."""
import json
import os

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'California and Nevada'), ('top-of-gondola', 'Top of Gondola')]
# the trail report's three areas, each with its highest point: as printed, the top of the Sky Express in California
# (10,040 ft) and the summit above Milky Way Bowl in Nevada (10,067 ft); the map prints none in the Top of Gondola
# area: the top of the Tamarack Express (9,725 ft, as Vail Resorts gives it: news.vailresorts.com, 2009-06-25)
AREAS = [('california', 'California', 10040), ('nevada', 'Nevada', 10067), ('top-of-gondola', 'Top of Gondola', 9725)]

# the resort's trail report (report.json: every trail with its area and rating)
REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
# names as the report spells them (the map prints capitals): pdf_resort.py matches each printed name to one
NAMES = [name for name, _area, _rating in REPORT]
AREA_ID = {'California': 'california', 'Nevada': 'nevada', 'Top of Gondola': 'top-of-gondola'}
AREA_OF = {name: AREA_ID[area] for name, area, _rating in REPORT}
# a name the report doesn't list
AREA_OF['Rim Trail'] = 'nevada'

# the page's panels (pt: x0, y0, x1, y1) and the map images' scale (px per pt)
PAGE = {'main': (0, 0, 1152.75, 949), 'top-of-gondola': (0, 961, 751, 1314)}
SCALE = 4

# runs this edition renames, or divides into an upper and a lower part (the upper one keeps the id): marks and votes
# stay with them. Olympic Downhill's id as the map spells it.
KEEP_ID = {'Sky Express Line': 'express-line', 'Canyonland Right': 'canyonland', "Liz's Upper": 'lizs',
           'Ridge Run Upper': 'ridge-run', 'Gunbarrel Upper': 'gunbarrel', 'Comstock Upper': 'comstock',
           'Mineshaft Upper': 'mineshaft', 'Stagecoach Upper': 'stagecoach', 'Von Schmidt Upper': 'von-schmidt',
           'California Trail Upper': 'california-trail', 'Olympic Down Hill Upper': 'olympic-downhill',
           'Olympic Down Hill Lower': 'olympic-downhill-lower'}
