"""Mt. Rose Ski Tahoe's three trail maps: the whole mountain, the Slide Bowl side and the beginner terrain. Each newest edition is a small
picture; the runs' lines and names are those of an earlier PDF of the same drawing, in vectors (skimap.org), and the app's images are these
PDFs' pages with the newer editions' changes (painting.py). names.py is the reading, prepare.py makes its lines; read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and the rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('mt_rose_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Main map'), ('slide-bowl', 'Slide Bowl'), ('beginner', 'Beginner terrain')]
PDF = {'main': 'main_2024-25.pdf', 'slide-bowl': 'slide_2020-21.pdf', 'beginner': 'beginner_2022-23.pdf'}
CLIPS = {'main': (0, 192, 3354, 1691), 'slide-bowl': (0, 0, 1718, 1029.3), 'beginner': (0, 0, 818.96, 1296)}  # pt: the newer pictures' frames
SCALES = {'main': 1.3, 'slide-bowl': 2.3, 'beginner': 3.0}  # map px per PDF point

# The runs by the lift that serves them, and the two bowls' names, as the maps have them. They print no elevations: tops are the ground at the
# top of each lift (tools/trailmap/lift_tops.py; Slide Bowl's the Zephyr Express), and The Chutes' where the highest, El Cap, starts
AREAS = [('northwest', 'Northwest Express', 9532), ('chutes', 'The Chutes', 9311), ('slide-bowl', 'Slide Bowl', 9565),
         ('lakeview', 'Lakeview Express', 9285), ('galena', 'Galena', 8789), ('wizard', 'Wizard', 8452)]
_IN = {
    'northwest': ['Wild Card', 'Upper Northwest', 'Silver Dollar', 'Main Lodge Return', 'Tahoe Vista', 'Kit Carson Traverse', 'Express',
                  'Northwest Passage', 'Bullwhip', 'Waterfall', 'Six Gun', "Greg's Gamble", "Ramsey's", 'Mineshaft', 'Jetta', 'Ponderosa',
                  'Pondo', 'Show Off'],
    'chutes': ['Cardiac Ridge', 'Jackpot', 'El Cap', 'Saddle', 'Fuse', 'Detonator', 'Charge', 'Yellow Jacket', 'Beehive', "Hornet's Nest",
               'Chaos', 'Nightmare', 'Miller Time', 'Cutthroat', 'Lowball', 'Tailings', 'Ore Cart'],
    'lakeview': ['Lakeside', 'Around the World', 'Bunker', 'Kit Carson Bowl', "Aida's", 'Sunset', 'Lone Tree', 'Lariat', 'Pony Express',
                 'Powder Ridge'],
    'galena': ['Galena', 'Buckboard', 'Easy Street', 'Old School', 'Relay', 'North Rim', 'Bronco', 'Mustang'],
    'wizard': ['Merlin', 'Warlock', 'Magic Potion', 'Witches Brew', 'Broomstick', 'Spellbound', 'Mystic', "Dragon's Tail"],
}
_rated = [(nm, rating) for runs in _names.READING.values() for nm, rating, _ls in runs]
AREA_OF = {nm: next((a for a, v in _IN.items() if nm in v), 'slide-bowl') for nm, _r in _rated}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a panel that only names a run gets its marker
GLADES = {nm for nm, rating in _rated if rating == 'glade'}
PARKS = {nm for nm, rating in _rated if rating == 'park'}
NO_LINE = {nm: 'A glade with a name and no line: marker at its name' for nm in GLADES}
