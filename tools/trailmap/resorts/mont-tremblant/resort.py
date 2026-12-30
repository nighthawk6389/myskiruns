"""Mont-Tremblant's 2026-27 trail map (tremblant.ca's maps page: one PDF page with two paintings side by side, the
South Side with Versant Soleil and the North Side with the Edge). Runs are 0.9 pt strokes in green, blue and black,
every name with its number in a gap of its run's line (on a green box for the green runs), its symbol at one end; a
snowpark's stretch of a run is orange; glades are marked with a tree and white dashes, some with no line at all. Read
by tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take KEY, AREA_OF and
the rest from here); prepare.py extracts them."""

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('south', 'South Side & Soleil'), ('north', 'North Side & Edge')]
# the four faces the map names, each with the top printed by it (875 and 840 m); none is printed for Versant Soleil:
# its lift's top (OpenStreetMap's Soleil Express) is at 872 m on Natural Resources Canada's elevation model, which has
# the Edge's at 839
AREAS = [('south', 'South Side', 2871), ('soleil', 'Versant Soleil', 2861), ('north', 'North Side', 2871),
         ('edge', 'The Edge', 2756)]

# the runs' numbers, as printed with their names (a number printed with two names is two runs)
KEY = {
    1: ['Bon Vivant'], 2: ['La Crête'], 3: ['Nansen'], 4: ['Nansen Haut'], 5: ['La Passe'], 6: ['Nansen Bas'],
    7: ['Roger McCarthy'], 8: ['Beauvallon Haut'], 9: ['Mi-Chemin'], 10: ['Standard'], 11: ['Belvédère'],
    12: ['Erik Guay'], 13: ['Vertige'], 14: ['Zig-Zag'], 15: ['Gaétan Boucher'], 16: ['Fripp'], 17: ['Dunzee'],
    18: ['McCulloch'], 19: ['Charron'], 20: ['Deserres'], 21: ['Dernier Cri'], 22: ['Kandahar'], 23: ['Taschereau'],
    24: ['Ryan Haut', 'Ryan Bas'], 25: ['Promenade'], 26: ['St-Bernard'], 27: ['Roy Scott'], 28: ['Flying Mile'],
    29: ['Johannsen'], 30: ['Lucile Wheeler'], 31: ['Bière-en-Bas'], 32: ['Beauvallon Bas'],
    33: ['Curé Deslauriers'], 34: ['Chalumeau'], 35: ['Sentier des Pruches'], 36: ['Équilibre'],
    37: ['Onésime', 'Voyageur'], 38: ['Panache'], 39: ['Le Plateau'], 40: ['Franc Sud'], 41: ['Toboggan'],
    42: ['Tapecul'], 43: ['Tiguidou'], 44: ['Porc-à-Pic'], 45: ['Cascades'], 46: ['Détour'], 47: ['Laurentienne'],
    48: ['Toufou'], 49: ['La Carriole'], 50: ['La Garette'], 51: ['Bon Vieux Temps'], 52: ['Brasse-Camarades'],
    53: ['La Jamme'], 54: ['Les Bouleaux'], 55: ['Jasey-Jay Anderson'], 56: ['Boomerang'], 57: ["Devil's River"],
    58: ['Boiling Kettle'], 59: ['Duncan Haut'], 60: ['Vanier'], 61: ['Duncan Bas'], 62: ['Saute-Moutons'],
    63: ['Les Rapides'], 64: ['Marie-Claude Asselin'], 65: ['Banzaï'], 66: ['Tunnel'], 67: ['Lowell Thomas'],
    68: ['Rope Tow'], 69: ['Rigodon'], 70: ['Gagnon'], 71: ['Beauchemin Haut'], 72: ["P'tit Bonheur"],
    73: ['La Traverse'], 74: ['Short Cut'], 75: ['Andy-Moe'], 76: ['Axel'], 77: ['Beauchemin Bas'],
    78: ['Fuddle Duddle'], 79: ['Sissy Schuss'], 80: ['Windigo'], 81: ['Buzz'], 82: ['Expo'], 83: ['Dynamite'],
    84: ['Cossak'], 85: ['C.B.C.'], 86: ['Émotion'], 87: ['Réaction'], 88: ['Action'], 89: ['Haute Tension'],
    90: ['Sensation Haut', 'Sensation Bas'], 91: ['Escapade'], 92: ['Letendre'], 93: ['Supérieur'],
    94: ['La Griffe'], 95: ['Algonquin'], 96: ['Tam-Tam'], 97: ['LTE'], 98: ['Les Vallons'],
    99: ['Archipel Haut', 'Archipel Bas'], 100: ['Taïga'], 101: ['Extension'], 102: ['Dynagriffe'],
}
# the snowparks, orange pills on the orange stretch of a run, each as prepare.py names it
PARKS = {'Progression Snowpark', 'Adrénaline Snowpark', "Le P'tit Parc Snowpark", 'Mitik Snowpark'}
# the runs they are a stretch of
NOT_PARKS = {'Roger McCarthy', 'Dernier Cri', 'Promenade', 'Curé Deslauriers', 'Sissy Schuss'}
NAMES = sorted({n for names in KEY.values() for n in names} | PARKS)
AS_PRINTED = True

# the faces: the map numbers its runs face by face (1 to 38 South, 39 to 54 Soleil, 55 to 85 North, 86 to 91 Edge),
# but for the ones added since; OpenStreetMap's lifts by each agree
SOLEIL = {*range(39, 55), 95} - {46, 48}
EDGE = {*range(86, 92), 101}
SOUTH = {*range(1, 39), 48, 96}
AREA_OF = {n: 'south' if k in SOUTH else 'soleil' if k in SOLEIL else 'edge' if k in EDGE else 'north'
           for k, names in KEY.items() for n in names}
AREA_OF |= {n: 'north' if n.startswith('Mitik') else 'south' for n in PARKS}

MARK_ON_EACH = True
# the glades: a tree on or by them and the painting's white dashes (Tam-Tam's and Windigo's the dashes alone);
# OpenStreetMap tags all of them gladed but Tunnel, Boiling Kettle and Short Cut
GLADES = {'Bon Vieux Temps', 'Brasse-Camarades', 'La Jamme', 'Buzz'}  # with no line: markers at their names
GLADES_WITH_LINE = {  # (prepare.py marks their names: they keep the stretch along a name in a gap of their line)
    'Les Bouleaux', 'Tam-Tam', 'Taïga', 'Boiling Kettle', 'Tunnel', 'Short Cut', 'Archipel Haut', 'Archipel Bas',
    'Les Vallons', 'Windigo', 'Dynagriffe', 'Émotion', 'Réaction', 'Extension', 'Sensation Haut', 'Sensation Bas'}
NOT_GLADES = set()
RATING = {}
DEFAULT_SYMBOL = {n: 'square' for n in PARKS}  # (no symbol is printed with a snowpark)
DISPLAY = {}
RENAME = {}
JOIN = []
DROP = []


def is_name(label):
    return label['text'] in NAMES
