"""Discovery's trail maps: the front of the mountain (a JPEG) and its back (a PDF of one flat painting), the back's Silver
Chief inset a panel of its own. Both are the 2017 maps, still the resort's own: its trail map page shows no others.
names.py is the maps read on crops: the runs are painted slopes with no line, so each run's line is the middle of its slope,
read there. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take
NAMES, AREA_OF and the rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('discovery_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front', 'Front Side'), ('back', 'Back Side'), ('silver-chief', 'Silver Chief')]
CUT = {'back': (93, 93, 4414, 2502), 'silver-chief': (4161, 124, 5914, 1269)}  # each panel's box on the PDF, px at 300 dpi
SIZE = {'front': (1936, 1042), 'back': (3600, 2007), 'silver-chief': (1753, 1145)}  # the app's px
SCALE = 1

# The lifts of the resort's trail report (https://www.skidiscovery.com/trail-report/: report.json).
# Tops, in feet, as the maps print them; Easy's is the USGS elevation model's at OpenStreetMap's top (lift_tops.py)
AREAS = [('easy', 'Easy & Totemoff', 6979), ('jubilee', 'Jubilee', 7650), ('rumsey-anaconda', 'Rumsey & Anaconda', 8150),
         ('granite', 'Granite', 8150), ('limelight', 'Limelight', 8000), ('silver-chief', 'Silver Chief', 6785)]
_LISTED = {  # the report's runs, spelled as the maps print them (ELSEWHERE has its own names)
    'easy': ['Lums Run'],
    'jubilee': ['Gold Bug', 'Pintler Scenic Route', 'Sapphire', 'Northern Lights'],
    'rumsey-anaconda': ['Atlantic Cable', 'Berkeley', 'Sluice Box', 'Claim Jumper', 'Southern Cross', 'Silver Bow', 'Red Lion',
                        'Mills Road', 'Platinum', 'Gold Rush', 'Tenderfoot', 'Tea Cups'],
    'granite': ['Winning Ridge', 'Black Moon', 'Truefisher', 'Orphan Girl', 'Center Stage', 'Granite', 'Tap r Lite',
                'Youse Guys', 'Boiler Maker', 'Head Frame', 'Burro Alley'],
    'limelight': ['Medicine Ridge', 'Little Finger', 'Bad Finger', 'Good Finger', 'Mother Lode', 'Haunted Forest', 'Terminator',
                  'Snaggle Tooth', 'Spooky Hollow', 'Christmas Park', 'Guns & Roses', 'Limelight', 'Old # 7', 'The Pitch',
                  'Manhattan', 'Ajax', 'Maverick', 'Catchawave', 'Neversweat', 'Russell', "Trilby's"],
    'silver-chief': ['The Wright Stuff', 'E Miner', "Lord's Retreat", 'Almost Famous', 'Rising Star', 'Exhibition',
                     'Little Darling', 'Reecer', 'The Way West', "Colter's Escape"],
}
_UNLISTED = {'rumsey-anaconda': ['Britton', 'Mungas'], 'granite': ['Stage Right']}  # on the maps alone, by lift
AREA_OF = {nm: a for runs in (_LISTED, _UNLISTED) for a, nms in runs.items() for nm in nms}
_READ = {nm for rows in _names.READING.values() for nm, _r, _l in rows}
assert AREA_OF.keys() == _READ, AREA_OF.keys() ^ _READ
ELSEWHERE = {'Tap r Lite': "Tap'er Lite", 'Guns & Roses': 'Guns and Roses'}  # the report's names (reports/compare.py)
# OpenStreetMap's name -> the map's, where it is another (check_lines.py)
OSM_NAMES = {'Tap Lite': 'Tap r Lite', 'Russel': 'Russell', 'Catchwave': 'Catchawave', 'Teacups': 'Tea Cups'}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a panel that only names a run gets its marker
GLADES = set()
PARKS = set()
NO_LINE = {'Tea Cups': 'a name and a square in the trees: the map paints no slope there'}
