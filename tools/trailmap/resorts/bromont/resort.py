"""Bromont's 2026-27 trail map (bromontmontagne.com's maps page: one PDF page): two paintings, the mountain's front and its
back, an inset of the summit and the key, under vectors. Runs are strokes in green, blue and black, the snow parks' in
orange, drawn on under their symbols (a circle, a square, one or two diamonds, the run's number in white) and broken
only where the name is printed along them. Glades are dotted areas with no line. Read by
tools/trailmap/pdf_resort.py, panel by panel (panels/<panel>/resort.py and decisions.py, which take KEY, AREA_OF and
the rest from here); prepare.py extracts them."""
import json
import os

# the map panels, in the order the app's panel switcher shows them (src/resorts.ts names them the same)
PANELS = [('main', 'Main map'), ('west', 'Côte Ouest & Midi'), ('summit', 'Summit')]
# the map's seven sides (the key's columns), each with its highest lift's top in feet, from the ground there
# (OpenStreetMap's lifts on SRTM: tools/trailmap/lift_tops.py --dataset srtm30m)
AREAS = [('village', 'Versant du Village', 1785), ('lac', 'Versant du Lac', 1768), ('epinettes', 'Versant des Épinettes', 1598),
         ('cantons', 'Versant des Cantons', 1575), ('cote-ouest', 'Versant de la Côte Ouest', 1631),
         ('midi', 'Versant du Midi', 1585), ('mont-soleil', 'Mont Soleil', 1004)]

# the runs' numbers: the map's key, spelled as the names are printed on the map (prepare.py checks them against the
# key), by side: number, name, and the key's symbol: g a circle, b a square, k a diamond, kk two; G a glade, P a snow
# park (orange)
KEY = {
    'village': [
        (11, 'Brome', 'g'), (12, 'Max Parrot', 'g P'), (13, "P'tit PRK", 'g P'), (15, 'Iron Hill', 'g'),
        (17, 'Bromont', 'b'), (20, 'St-Lambert', 'kk G'), (21, 'Max Parrot', 'k P'), (22, 'Knowlford', 'k'),
        (23, 'Connex PRK', 'b P'), (26, 'Laval', 'kk G'), (27, 'Knowlton', 'k'), (28, 'Bedford', 'k'),
        (30, 'Beloeil', 'g'), (31, 'Magog', 'k'), (32, 'Evo PRK', 'b P'), (34, 'Coupe du Monde', 'kk'),
        (35, 'Marieville', 'k'), (36, "St-Paul l'Ermite", 'k'), (38, 'Waterloo', 'kk'), (40, 'Roxton', 'g'),
        (41, 'Sherbrooke', 'kk'), (42, 'Montréal', 'k'), (44, 'Chambly', 'kk G'), (47, 'Cowansville', 'b'),
        (47, 'Vallée des bonbons', 'b P'), (48, 'Trois-Rivières', 'kk G'), (50, 'Mystic', 'b'),
        (51, 'Grand Loup', 'b'), (52, 'Hero PRK', 'b P'), (53, 'St-Tite', 'kk G')],
    'lac': [
        (61, 'Toronto', 'g'), (62, 'Cleveland', 'g'), (63, 'Détroit', 'b'), (64, 'New York', 'b'), (65, 'Wells', 'b G'),
        (67, 'Buffalo', 'kk'), (68, 'Washington', 'kk'), (69, 'Albany', 'k'), (70, 'Philadelphie', 'k'),
        (71, 'Burlington', 'b'), (72, 'Niagara', 'b'), (73, 'Hamilton', 'g'), (75, 'Atlanta', 'b G'),
        (76, 'Portland', 'g'), (78, 'Pittsburgh', 'g'), (79, 'Augusta', 'b'), (80, 'Halifax', 'b G'),
        (81, 'Fredericton', 'b G'), (82, 'St-Louis', 'b'), (83, 'Hartford', 'b G'), (85, 'Plattsburgh', 'b'),
        (86, 'Syracuse', 'g'), (87, 'Côte Est', 'g')],
    'epinettes': [
        (99, 'Brantford', 'k'), (150, 'Cornwall', 'g'), (152, 'Ottawa', 'b'), (153, 'Petawawa', 'b'),
        (154, 'Sudbury', 'b'), (155, 'Hawkesbury', 'k'), (157, 'Kitchener', 'kk G'), (158, 'Barrie', 'k'),
        (160, 'Markham', 'kk G'), (161, 'Timmins', 'k'), (163, 'Kingston', 'b'), (165, 'Pembroke', 'kk G'),
        (167, 'Hearst', 'kk G'), (168, 'Trenton', 'b'), (172, 'Belleville', 'g')],
    'mont-soleil': [
        (1, 'Pente-école', 'g'), (2, 'Victoriaville', 'g'), (3, 'Shefford', 'b G'), (4, 'Sorel', 'b'),
        (4, 'Ini PRK', 'b P'), (5, 'Daveluyville', 'b'), (8, "Station d'apprentissage - ondulations", 'g P'),
        (9, 'Farnham', 'b G')],
    'cantons': [
        (91, 'Fernie', 'g'), (92, 'Medicine Hat', 'g'), (93, 'Jasper', 'k G'), (94, 'Banff', 'b'), (95, 'Canmore', 'g'),
        (96, 'Calgary', 'g'), (96, 'SBX PRK', 'g P'), (97, 'Regina', 'b'), (98, 'Winnipeg', 'b'), (100, 'Red Deer', 'b'),
        (101, 'Edmonton', 'b'), (102, 'Moose Jaw', 'k G'), (103, 'Saskatoon', 'k'), (104, 'Vernon', 'k G'),
        (105, 'Kamloops', 'k'), (106, 'Vancouver', 'b'), (110, 'Kelowna', 'kk G'), (111, 'Mission', 'g'),
        (112, 'Forêt des Cantons', 'g G')],
    'cote-ouest': [
        (128, 'Seattle', 'g'), (129, 'Oakland', 'g'), (130, 'San Francisco', 'g'), (131, 'San Diego', 'g'),
        (132, 'Napa', 'kk G'), (133, 'Pebble Beach', 'b'), (135, 'Sonoma', 'kk G'), (136, 'San José', 'b'),
        (137, 'La Jolla', 'k'), (138, 'Santa Barbara', 'b'), (139, 'Pasadena', 'kk'), (140, 'Los Angeles', 'k'),
        (141, 'Carmel', 'k'), (142, 'Sacramento', 'kk G'), (143, 'Anaheim', 'k'), (144, 'Malibu', 'k'),
        (147, 'Santa Cruz', 'g'), (148, 'Santa Monica', 'kk G')],
    'midi': [
        (119, 'Delray', 'g G'), (120, 'Miami', 'b'), (121, 'Pompano', 'b'), (122, 'Fort Lauderdale', 'b G'),
        (123, 'Orlando', 'g'), (124, 'Daytona', 'b'), (125, 'Tampa', 'g'), (126, 'Fort Myers', 'g'), (127, 'Keys', 'b')],
}
SYMBOL = {'g': 'circle', 'b': 'square', 'k': 'diamond', 'kk': 'double-diamond'}
# two parks have one name, told apart by their numbers
SAME = {(12, 'Max Parrot'): 'Max Parrot (12)', (21, 'Max Parrot'): 'Max Parrot (21)'}
ROWS = [(n, SAME.get((n, nm), nm), a, SYMBOL[k.split()[0]], k.split()[1:]) for a, r in KEY.items() for n, nm, k in r]
NUMBER = {}  # number: [names], a run first, then the park with the same number
for _n, _nm, _a, _s, _k in ROWS:
    NUMBER.setdefault(_n, []).append(_nm)
NAMES = sorted(nm for _n, nm, _a, _s, _k in ROWS)
AREA_OF = {nm: a for _n, nm, a, _s, _k in ROWS}
RATING = {nm: s for _n, nm, _a, s, _k in ROWS}  # the key's: a run drawn in two colours (Knowlton, Carmel) goes by it
GLADES = {nm for _n, nm, _a, _s, k in ROWS if 'G' in k}
PARKS = {nm for _n, nm, _a, _s, k in ROWS if 'P' in k}
NOT_GLADES, DISPLAY, DEFAULT_SYMBOL = set(), {}, {}
AS_PRINTED = False

JOIN = [("Station d’apprentissage", '- ondulations'), ('Forêt des', 'Cantons'), ('Fort', 'Lauderdale')]
RENAME = {'Coupe du monde': 'Coupe du Monde', "St-Paul l’Ermite": "St-Paul l'Ermite", 'Plattsburg': 'Plattsburgh',
          "Station d’apprentissage - ondulations": "Station d'apprentissage - ondulations"}
REPORT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'report.json')))['trails']
_KEYS = {*NAMES, *RENAME, 'Max Parrot', *(t for p in JOIN for t in p)}


def is_name(label):
    return label['text'] in _KEYS


if __name__ == '__main__':  # the key against the resort's trail report
    icon = {'facile': 'circle', 'intermed': 'square', 'difficile': 'diamond', 'tdifficile': 'double-diamond'}
    low = {(n, SAME.get((n, nm), nm).split(' (')[0].lower()): (s, 'G' in k) for n, nm, _a, s, k in ROWS}
    rep = {(int(n), nm.lower()): (icon[i.split('/')[0]], 'sousbois' in i) for nm, _a, i, n in REPORT}
    print(len(ROWS), 'runs in the key,', len(rep), 'in the report; in one only:', sorted(set(low) ^ set(rep)))
    print('rated otherwise (key, report):', [(k, low[k], rep[k]) for k in sorted(set(low) & set(rep)) if low[k] != rep[k]])
