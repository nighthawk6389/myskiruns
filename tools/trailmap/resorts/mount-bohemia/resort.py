"""Mount Bohemia's 2026-27 trail maps, four JPEGs: the front of the mountain, its Back Side (Haunted Valley, Pirates
Cove and the Outback), Little Boho, and Voodoo Mountain, the resort's snowcat hill. names.py is the maps read on crops:
the runs are painted slopes with no line, so each run's line is the middle of its slope, read there. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take NAMES, AREA_OF and
the rest from here)."""
import importlib.util
import os

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('bohemia_names', os.path.join(_here, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('front', 'Front Side'), ('back', 'Back Side'), ('little-boho', 'Little Boho'), ('voodoo', 'Voodoo Mountain')]
IMAGE = {'front': 'mb', 'back': 'haunted-valley', 'little-boho': 'little-boho', 'voodoo': 'voodoo'}  # 2026-<name>.jpg
SIZE = {'front': (4960, 2280), 'back': (3472, 1813), 'little-boho': (2828, 1958), 'voodoo': (4998, 1920)}  # app's px
SCALE = 1

# The sections of the resort's own run list (https://www.mtbohemia.com/current-conditions/, 2026-12-27; it gives no
# ratings; its Grave Yard is the Back Side below Ghost Trail) and Voodoo's two peaks. Tops, in feet: every section of
# Mount Bohemia is skied from its summit (1,465, the USGS's); Little Boho's and Voodoo's are where their runs start,
# OpenStreetMap's lines on the USGS elevation model (lift_tops.py's ground()).
AREAS = [('mining-co', 'Bohemia Mining Co.', 1465), ('bluffs', 'Bohemia Bluffs', 1465),
         ('tommyknockers', 'Tommyknockers', 1465), ('badlands', 'Badlands', 1465),
         ('backcountry', 'Extreme Backcountry', 1465), ('bear-den', 'Bear Den', 1465),
         ('outer-limits', 'Outer Limits', 1465), ('middle-earth', 'Middle Earth', 1465), ('far-east', 'Far East', 1465),
         ('haunted-valley', 'Haunted Valley', 1465), ('graveyard', 'Graveyard', 1465), ('outback', 'Outback', 1465),
         ('pirates-cove', 'Pirates Cove', 1465), ('haiti-peak', 'Haiti Peak (Voodoo)', 1301),
         ('new-orleans-peak', 'New Orleans Peak (Voodoo)', 1270), ('little-boho', 'Little Boho', 889)]
# The list's runs, spelled as the map prints them (ELSEWHERE has the list's own spellings)
_LISTED = {
    'mining-co': ['Claim Jumper', 'Prospector', 'TNT', 'Pick Axe', 'Widow Maker', 'Copper Plunge', 'Powder Keg', 'Blasting Cap',
                  'Copper Vein', 'Miners Hollow', 'Mine Shaft'],
    'pirates-cove': ['Black Beard', 'Captain Hook', 'Peter Pan', 'The Plank', 'Macaw', 'Pica Pau'],
    'haunted-valley': ['Ghost Trail', 'Phantom', 'The Gremlin', 'Bad Seed', 'Bony Skeleton', 'Cursing Werewolf',
                       'Thirsty Vampire', 'Raging Goblin', 'Ghostly Godiva', 'Black Cat'],
    'graveyard': ['Cobweb', 'Tombstone', 'Goblin', "Witch's Brew", 'Crypt', 'Hades', 'Long Traverse'],
    'bear-den': ['Ice Fall', 'Sleeping Bear', 'The Beast', 'Three Little Bears', 'Rumbling Bear', 'Kodiak Bear', 'Black Bear',
                 'Big Bad Wolf', 'Goldilocks', 'Grizzly Bears', 'To Grand Mothers', 'Brown Bear', 'Panda Bear', 'Polar Bear',
                 'Teddy Bear', 'Mama Bear', 'Brother Bear', 'Sister Bear', 'Baby Bear', 'Papa Bear', 'Tiny Bear', 'Grumpy Bear'],
    'outer-limits': ['Pluto', 'Mercury', 'Venus', 'Mars', 'Red Giant', 'Blazing Sun', 'Sunspot', 'Asteroid', 'Martian',
                     'Spaceman', 'Black Hole', 'Jupiter', 'Saturn', 'Uranus', 'Orion', 'Neptune', 'Shooting Star', 'Fireball',
                     'Meteor', 'Vega', 'White Dwarf', 'Little Dipper', 'Big Dipper', 'Comet'],
    'middle-earth': ['Mordor', 'Shire', 'Rohan', 'Gandalf', "Helm's Deep", 'Moria', 'Rivendell', 'Talion', 'Gollum', 'Frodo',
                     '12 Dwarfs'],
    'far-east': ['Silk Road', 'Lotus Blossom', 'Monkey King', "Dragon's Run", 'Bamboo Grove'],
    'outback': ['Dingo', 'Goldrush', 'Tasmania', 'Down Under', 'Dundee', 'Kangaroo', 'Crocodile'],
    'backcountry': ['Brown Beagle', 'Woodpeckers Hollow', 'Enchanted Forest', 'Sly Fox', 'Shivering Timber', 'Howling Coyote',
                    'Apex Chute', 'Lonesome Wolf', 'Slide Path', 'Hungry Vulture', 'Horseshoe Chute', 'Wandering Grizzly',
                    'Sleepy Possum', 'Dark Forest', 'Flying Squirrel', 'Sleepy Hollow', 'Whacky Jackrabbit', 'Bumbling Bee',
                    'Rabbit Hole'],
    'tommyknockers': ['Dynamite Blast', "Tommyknocker's Plunge"],
    'badlands': ['Jesse James', 'Black Bart', 'Medicine Man', 'Wild Bill'],
    'bluffs': ['Taconite', 'Hematite', 'Cave In', "Miner's Junction", 'Bohemia Bluffs'],
    'little-boho': ['Grumpy', 'Happy', 'Sleepy', 'Bashful', 'Doc', 'Snow White'],
}
# on the maps alone, by the section they are drawn in (the list leaves out Voodoo altogether)
_UNLISTED = {
    'pirates-cove': ['Parrot', 'Toucan'], 'graveyard': ['Grim Reaper', 'Screaming Banshee', 'Ghoul', 'Uphill Climb'],
    'bear-den': ['Gobi Bear', 'Gummy Bear', 'Forbidden Cliffs'], 'outer-limits': ['Milkyway'], 'far-east': ['Celestial Path'],
    'backcountry': ['Bull Moose'],
    'new-orleans-peak': ['Bayou', 'Labyrinth', 'Mambo', 'Flambeaux', 'Gris Gris', 'Dixie', 'Skeleton Key', 'Vieux Carre',
                         'Bourbon Street', 'Ritual', 'Jambalaya', 'Mardi Gras'],
    'haiti-peak': ['Magic', 'Potion', 'Needles', 'Pin', 'Hexed', 'Charms', 'Amulet', 'Zombie', 'Spell Bound', 'Spirit Walker',
                   'Witch Doctor', 'Haitian Creole', 'Sugar Cane', 'Mystical Cat', 'Damballah'],
}
AREA_OF = {nm: a for runs in (_LISTED, _UNLISTED) for a, nms in runs.items() for nm in nms}
_READ = [row for rows in _names.READING.values() for row in rows]
assert AREA_OF.keys() == {nm for nm, _r, _l in _READ}, AREA_OF.keys() ^ {nm for nm, _r, _l in _READ}
# OpenStreetMap's name where it is another (check_lines.py)
ELSEWHERE = {'The Bad Seed': 'Bad Seed', 'Smiling Zombie': 'Bony Skeleton', 'Blackbeard': 'Black Beard', 'Gremlin': 'The Gremlin',
             'Plank': 'The Plank', 'Winow Maker': 'Widow Maker', 'Grizzly Bear': 'Grizzly Bears',
             'To Grandmothers House': 'To Grand Mothers', 'Shivering Timbers': 'Shivering Timber',
             'Celestrial Earth': 'Celestial Path'}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run
MARK_ON_EACH = True  # a panel that only names a run gets its marker
MARK_DRAWN = True  # the front prints Dingo, whose line is on the Back Side
GLADES = set()
PARKS = set()
NO_LINE = {}
