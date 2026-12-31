"""Mont-Sainte-Anne's two trail maps (mont-sainte-anne.com's trail maps page: a PDF each): the south side, of December
2026, with the runs' printed list under it, and the north and west sides, of January 2024, still the one the page links,
with a plan of the summit in its corner. Runs are strokes in green, blue and black over a painting, broken for their
names, every name with its symbol on the line above it: a circle, a square, a black square ("very difficult"), two for
"extreme"; a tree on a line marks a glade. Read by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py
and decisions.py, which take NAMES, AREA_OF and the rest from here); prepare.py extracts them."""
import re
import unicodedata

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('south', 'South Side'), ('north', 'North & West Sides'), ('summit', 'Summit')]
PDF = {'south': 'sud.pdf', 'north': 'nord.pdf', 'summit': 'nord.pdf'}
# the sides, as the maps are titled; both print the summit's 800 m (2625'), where all three start
AREAS = [('south', 'South Side', 2625), ('north', 'North Side', 2625), ('west', 'West Side', 2625)]

# the runs by side, spelled as the map prints them (it prints them in capitals): the south side's as in its printed list
SIDES = {
    'south': [
        'La Dolce Vita', 'La Domino', "L'Écolière", 'La Familiale', 'La Grande Allée', 'La Juvénile', 'La Passe à Alex',
        "L'Envolée", 'Première Glisse', "L'Oie Blanche", "L'Alouette", "L'Antre du Dragon", 'La Beaupré', 'La Cachette',
        'Le Corridor', 'Le Gros Vallon', 'Le Court Vallon', "L'Érablière", "L'Express", 'La Gondoleuse-Bas', 'Les Îlots',
        'La Miche', "L'Orléans", 'La Palette', 'La Pichard', 'La Rigolo', 'La Tourmente', 'La Traverse', 'La Belle',
        'La Buissonière', 'La Connexion', 'La Crête', 'La Beauregard', "L'Espoir", 'La Montmorency', 'La Pionnière',
        'La Yahoo', 'Munster', 'Schnell', 'La Bête', 'La Brunelle', 'Le Canyon', 'La Gondoleuse-Haut', 'La P-A Rousseau',
        'La « S »', 'La Saint-Laurent', 'La Super « S »', 'Les Sept-Chutes', 'Triumph',
        'La Passe à Pierrot'],  # (on the map, not in the list)
    'north': [
        'Le Chemin du Roy', 'La Pente Douce', 'La Forêt Enchantée', 'La Ferréolaise', "L'Escapade", 'La Vital-Roy',
        'La Sidney-Dawes', 'La Première Neige', 'La Quanik', 'La Soumande', 'La Printanière', "L'Archipel", 'La Paradeuse',
        "L'Espresso", 'La Bélanger', 'La Mélanie Turgeon', "L'Anore"],
    'west': ['La Passe à Gio', 'La Grande Ouest', "L'Amaroq", 'La Nipivik', 'Le Sentier des Bouleaux'],
}
AREA_OF = {n: side for side, names in SIDES.items() for n in names}
NAMES = sorted(AREA_OF)
AS_PRINTED = True
# printed otherwise on a line than above, or in two parts: {as on the line: name}
PRINTED = {'LA GONDOLEUSE': 'La Gondoleuse-Haut',  # the summit plan's: its black upper half
           "L'OIE": "L'Oie Blanche", 'BLANCHE': "L'Oie Blanche"}

# the runs with a tree on their line (the printed list's dots mark the same on the south side)
GLADES = {'La Cachette', 'Les Îlots', 'La Palette', 'La Rigolo', 'La Belle', 'La Yahoo', 'Munster', 'Schnell',
          'La Brunelle', 'Triumph', 'La Forêt Enchantée', 'La Vital-Roy', 'La Sidney-Dawes'}
NOT_GLADES, PARKS = set(), set()  # (La Grande Allée and L'Envolée, with a snowpark on them, are runs with a rating)
RATING = {
    'La Passe à Pierrot': 'circle',  # a thin green line with no symbol
    'La Grande Ouest': 'square',  # its one symbol is on its black top; its named line is blue, and so is it in the lists
}
DEFAULT_SYMBOL, DISPLAY, RENAME = {}, {}, {}
JOIN, DROP = [], []
MARK_ON_EACH = True


def key(t):
    t = unicodedata.normalize('NFKD', t.replace('’', "'"))
    return re.sub(r'[^a-z]', '', re.sub(r'[̀-ͯ]', '', t).lower())


BY_KEY = {key(n): n for n in NAMES} | {key(k): n for k, n in PRINTED.items()}


def is_name(label):
    return label['text'] in AREA_OF


if __name__ == '__main__':
    print({s: len(n) for s, n in SIDES.items()}, len(NAMES), 'runs')
