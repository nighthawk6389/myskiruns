"""Dodge Ridge's trail map: this season's picture, flat, a painting of James Niehues's with the names, symbols and lifts printed over it and
no line for a run (painting.py makes the app's image). names.py is the reading, prepare.py makes the lines; read by
tools/trailmap/pdf_resort.py. Points here are the image's px."""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('dodge_ridge_names', os.path.join(HERE, 'names.py'))
_names = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_names)

CLIP = (0, 0, 4256, 2330)
SCALE = 1
IMAGE = (4256, 2330)  # px
SOURCE = ("Dodge Ridge trail map (dodgeridge.com, 2026-27): the middles of its painted slopes, "
          "tools/trailmap/resorts/dodge-ridge/prepare.py; percent of the map image")

# The map names no parts of the mountain: its runs are listed under the chair that serves them. Tops in feet: the ground at the top of each
# one's lift (tools/trailmap/lift_tops.py), Boulder Creek's, Prospector's and Motherlode's the map's own
AREAS = [('boulder', 'Boulder Creek', 8200), ('prospector', 'Prospector', 8200), ('goldrush', 'Gold Rush', 7443),
         ('comstock', 'Comstock', 7399), ('motherlode', 'Motherlode', 7400), ('triple', 'Triple Nugget', 6945),
         ('clementine', 'Clementine', 6826)]
AREA_OF = {nm: a for a, runs in _names.READING.items() for nm in runs}
NAMES = sorted(AREA_OF)
GLADES = {'Sonora Glades', 'Fast Eddies'}  # their names in white on painted trees, no slope of their own
AS_PRINTED = True  # names.py spells each run
NO_LINE = {}

# the resort's trail list's spelling (its two runs more on the map, Fast Eddies and Morningside, are not in it)
ELSEWHERE = {'Bone Yard': 'Boneyard', 'Headwall': 'Head Wall', 'Westside': 'West Side', "Lil' Nugget": 'Lil Nugget'}

GROUPED = True  # every line piece carries its trail's name (names.py)
WHOLE_LINES = True
MATCH_ENDS = False
SYMBOL_REACH = 0  # a run's rating is its symbol's, in names.py
END_REACH = 0  # the pieces are named by names.py, not by where they end
ALONG = 0


def is_name(label):
    return True


def area(c):
    raise ValueError(f'a name at {c} without an area: names.py lists every run under one')


JOIN, TWO_LINE, SPLIT = [], set(), {}
NO_STRETCH = set(NAMES)  # the lines run on under their names already
LABEL_LINE = set()
DROP = []
RENAME = {}
RENAME_AT = []
EXTRA = []
SYMBOL_FIX = []
SYMBOL_OF = []
DISPLAY = {}
RATING = {}
COLOR_SYMBOL = {'green': 'circle', 'blue': 'square', 'black': 'diamond', 'expert': 'double-diamond'}

# OpenStreetMap's lifts on the map, base and top, map px (osm_overlay.py)
LIFT_ENDS = {'Boulder Creek': ((614, 1976), (1399, 347)), 'Prospector': ((2838, 1326), (1470, 347)), 'Gold Rush': ((3274, 1772), (3065, 783)),
             'Comstock': ((3417, 1512), (3256, 819)), 'Motherlode': ((3879, 2019), (3587, 912)), 'Triple Nugget': ((4003, 2064), (3880, 1324)),
             'Clementine': ((3690, 1976), (3458, 1514)), 'T-Bar 643': ((1045, 350), (784, 272))}
