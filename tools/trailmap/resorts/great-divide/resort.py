"""Great Divide's trail map (skigd.com/trail-map: one flattened 6880 x 3096 JPEG; no PDF, no interactive map, no trail
report). names.py is the map read on crops: each run's name, rating, symbol, and its line as points, which prepare.py
routes along the drawn one. Read by tools/trailmap/pdf_resort.py."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    'great_divide_names', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

BOX = (44, 76, 6836, 2328)  # the part of the image kept: the mountain with its legend, without the margins and the texts below
SHRINK = 0.75  # map px per image px
CLIP = (0, 0, 5094, 1689)  # the kept part at SHRINK: the map's units are its pixels
SCALE = 1
SOURCE = ('Great Divide trail map 2026-27 (skigd.com, JPEG): the lines read on crops and routed along the drawn ones, '
          'tools/trailmap/resorts/great-divide/prepare.py; percent of the map image')
GROUPED = True  # every line piece carries its trail's name (names.py)
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0

# the map's lifts' faces (the warning on it calls the Meadow Mountain and Good Luck areas the lower mountain), tops as
# printed: Rawhide Peak, the Belmont lift's top; the base (5,900 ft) and the Wild West lift's foot (5,750) with the
# lift's rise (615 and 1,200)
AREAS = [('rawhide-gulch', 'Rawhide Gulch', 7150), ('mount-belmont', 'Mount Belmont', 7250),
         ('lower-mountain', 'Good Luck & Meadow Mountain', 6515), ('wild-west', 'Wild West', 6950)]
_RUNS = {
    'rawhide-gulch': (  # left of Treasure and Surprise
        'Between the Peaks|Rawhide Ridge|Pluto|Big Open|Lower Big Open|Red Tail Trail|Hi-Voltage|Catamount|Puma|Cougar|'
        "Fourth of July|Shanty|Sunshine Bowl|Rawhide Road|Last Hope|Little's|Bull Chutes|Shady Lane|Earthquake|Eclipse|"
        "Jackpot|Fountain Head|Topsy|Brookside|Waterfall|Miner's Basin|Dago Face|Snaggletooth|Huckleberry Hill|"
        'The Hollow|Skyline|Honduran Woods|Mine Dumps|Sleepy Hollow'),
    'mount-belmont': (
        'Treasure|The Drifts|Cruse|Dark Forest|Surprise|Pit Parks|Zees|Relic|Broncho|Old Doug|Hiballer|Aztec|Deadman|'
        "Giant Steps|Snowshoe|Snow Fields|Huff & Puff|Hal's Traverse|Hal's|Eldorado Headwall|Kinnickinnick|Powderbound|"
        'Bonanza'),
    'lower-mountain': (
        "Belmont Bowl|Broadway|Sunnyside|Huggin's Flat|The Meadow|Cub Run|Boomerang|Outback|Rodeo|Wildwood|Rascal|"
        'Revenge|Rowdy|Ruckus'),
    'wild-west': (  # right of the gulch
        'Wild Acres|Go West|North Woods|1806|Hibernation Headwall|Hibernation|Rogue|Draino|North Forty|Renegade|'
        'NW Traverse|Snake Tracks|Trapper|Attitude|Outlaw|Northwest Passage|Whoop Up|Way Out West|Quick Draw|'
        'Great Beyond|Mardi Gras|Gloster|Piegan|Missing Lynx|Misfit|Bucket Drop|Saddle Sore|Gunsmoke|Expedition|'
        'Ghost Owl|High Noon|Wake Up|Voyager|Blizzard|Macho|Drinkwater|Wild West|Wildside|Hardluck|Corkscrew|Crosscut|'
        'Scout|Dude Ranch|Blazing Saddles|Kickapoo|Peace Pipe|Longhorn|Trail Drive|Hayhook|Vigilante|Desparado|'
        'Scared Bear|Cowpuncher|Roundup|Moose Meadows|Phantom'),
}
AREA_OF = {n: a for a, runs in _RUNS.items() for n in runs.split('|')}
NAMES = sorted(AREA_OF)
AS_PRINTED = True  # names.py spells each run


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: give it one in _RUNS')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on through their names already (names.py)
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
GLADES = set()
PARKS = {'Rodeo', 'Wildwood', 'Rascal', 'Revenge', 'Rowdy', 'Ruckus'}
_SYMBOL = {'green': 'green circle', 'blue': 'blue square', 'black': 'black diamond',
           'expert': "red-edged black diamond with a '!'"}

NO_LINE = {r[0]: f'Its name beside a {_SYMBOL[r[1]]} on the open slope or in the trees, with no line drawn: marker at '
                 'the symbol' for r in _names.READING if not r[3]}
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}
