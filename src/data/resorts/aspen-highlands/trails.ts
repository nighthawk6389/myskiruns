import type { Trail, PeakData } from '../../../types';

// Aspen Highlands' 2026-27 trail map (aspensnowmass.com: the resort's PDF,
// one page, drawn like Snowmass's and Aspen Mountain's), drawn as three
// panels: the whole mountain, and its two insets, Highland Bowl and Olympic
// Bowl (drawn larger, with the names of their runs). The lines are the PDF's
// own: blue and black strokes, the expert runs' yellow outlines with a thin
// black edge (by their centre line), and the blue dots of the "least
// difficult way down", which are the only line of Red Onion, Jerome and the
// middle of Park Avenue and the foot of Troyer's Trail; where another line
// carries the way down the dots are left out. Every name is white text on a
// pill in its run's colour, set along its own line: the rating is the pill's
// colour (blue, black; the map has no green runs), a black run double black
// where its own line is yellow, carries a pair of diamonds or an EX mark, or
// a pair is printed by its name. Boomerang Woods is double black here and
// black on the trail report. Names are spelled as the trail report spells
// them (report.json: the resort's grooming feed), the map's own words where
// they differ. Two lines have no name printed: Cakewalk (named there on the
// 2005-06 map, and still on the report) and Oly Bowl Catwalk (the report's
// name). On the whole mountain the Olympic Bowl's three yellow lines take the
// inset's names in their order; it draws no line for Aerobie, nor any for
// Highland Bowl's runs. A run drawn as two lines side by side (P-Chutes,
// Audacious, Lower Golden Horn) is one trail. Names with no line (North Fork,
// Canopy Cruiser, Jug's Hill, Moment Chutes, Jerome Bowl): markers at the
// label. The uphill route and Highland Bowl's hiking trail are left out, and
// so are the report's runs the map doesn't print. Areas: the parts of the
// mountain, each at the height of its lift or summit.
// x/y/baseY/width are unused layout fields.
export const peaks: PeakData[] = [
  { id: 'highland-bowl', name: 'Highland Bowl', elevation: 12392, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'temerity', name: 'Temerity', elevation: 11675, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'steeplechase', name: 'Steeplechase', elevation: 11675, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'olympic-bowl', name: 'Olympic Bowl', elevation: 11675, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'upper-mountain', name: 'Upper Mountain', elevation: 11675, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'mid-mountain', name: 'Mid Mountain', elevation: 10008, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'thunderbowl', name: 'Thunderbowl', elevation: 9540, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'lower-mountain', name: 'Lower Mountain', elevation: 9022, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'b-fore', name: 'B-fore', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'ballroom', name: 'Ballroom', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'be-one', name: 'Be One', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'bear-hollow-road', name: 'Bear Hollow Road', difficulty: 'black', peak: 'highland-bowl' },
  { id: 'boxcar', name: 'Boxcar', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'filips-leap', name: "Filip's Leap", difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'full-curl', name: 'Full Curl', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'g-2', name: 'G-2', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'g-3', name: 'G-3', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'g-4', name: 'G-4', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'g-6', name: 'G-6', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'g-8', name: 'G-8', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'grahamsters', name: "Grahamster's", difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'hines-sight', name: 'Hines-Sight', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'middle-fork', name: 'Middle Fork', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'mosh-pit', name: 'Mosh Pit', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'north-fork', name: 'North Fork', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'ozone', name: 'OZone', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'south-fork', name: 'South Fork', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'steep-n-deep', name: "Steep 'n Deep", difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'whips-veneration', name: "Whip's Veneration", difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'white-kitchen', name: 'White Kitchen', difficulty: 'double-black', peak: 'highland-bowl' },
  { id: 'canopy-cruiser', name: 'Canopy Cruiser', difficulty: 'double-black', peak: 'temerity' },
  { id: 'hyde-park', name: 'Hyde Park', difficulty: 'double-black', peak: 'temerity' },
  { id: 'lady-luck', name: 'Lady Luck', difficulty: 'double-black', peak: 'temerity' },
  { id: 'lucky-find', name: 'Lucky Find', difficulty: 'double-black', peak: 'temerity' },
  { id: 'mushroom', name: 'Mushroom', difficulty: 'double-black', peak: 'temerity' },
  { id: 'south-castle', name: 'South Castle', difficulty: 'double-black', peak: 'temerity' },
  { id: 'boomerang', name: 'Boomerang', difficulty: 'black', peak: 'steeplechase' },
  { id: 'boomerang-woods', name: 'Boomerang Woods', difficulty: 'double-black', peak: 'steeplechase' },
  { id: 'garmisch', name: 'Garmisch', difficulty: 'double-black', peak: 'steeplechase' },
  { id: 'grand-reverse', name: 'Grand Reverse', difficulty: 'black', peak: 'steeplechase' },
  { id: 'grand-traverse', name: 'Grand Traverse', difficulty: 'black', peak: 'steeplechase' },
  { id: 'kesslers', name: "Kessler's", difficulty: 'double-black', peak: 'steeplechase' },
  { id: 'log-jam-gully', name: 'Log Jam Gully', difficulty: 'double-black', peak: 'steeplechase' },
  { id: 'soddbuster', name: 'Soddbuster', difficulty: 'double-black', peak: 'steeplechase' },
  { id: 'st-moritz', name: 'St. Moritz', difficulty: 'double-black', peak: 'steeplechase' },
  { id: 'aces-eights', name: 'Aces & Eights', difficulty: 'double-black', peak: 'olympic-bowl' },
  { id: 'aerobie', name: 'Aerobie', difficulty: 'double-black', peak: 'olympic-bowl' },
  { id: 'deception', name: 'Deception', difficulty: 'double-black', peak: 'olympic-bowl' },
  { id: 'face-of-oly', name: 'Face of Oly', difficulty: 'black', peak: 'olympic-bowl' },
  { id: 'lower-olympic', name: 'Lower Olympic', difficulty: 'blue', peak: 'olympic-bowl' },
  { id: 'no-name', name: 'No Name', difficulty: 'double-black', peak: 'olympic-bowl' },
  { id: 'oly-bowl-catwalk', name: 'Oly Bowl Catwalk', difficulty: 'black', peak: 'olympic-bowl' },
  { id: 'spring-time', name: 'Spring Time', difficulty: 'black', peak: 'olympic-bowl' },
  { id: 'why', name: 'Why', difficulty: 'black', peak: 'olympic-bowl' },
  { id: 'why-knot', name: 'Why Knot', difficulty: 'black', peak: 'olympic-bowl' },
  { id: 'alps', name: 'Alps', difficulty: 'black', peak: 'upper-mountain' },
  { id: 'broadway', name: 'Broadway', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'deanes', name: "Deane's", difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'grand-prix', name: 'Grand Prix', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'gunbarrel', name: 'Gunbarrel', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'hayden', name: 'Hayden', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'heatherbedlam', name: 'Heatherbedlam', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'i-70', name: 'I-70', difficulty: 'black', peak: 'upper-mountain' },
  { id: 'jugs-hill', name: "Jug's Hill", difficulty: 'double-black', peak: 'upper-mountain' },
  { id: 'kandahar', name: 'Kandahar', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'le-chamonix', name: 'Le Chamonix', difficulty: 'black', peak: 'upper-mountain' },
  { id: 'meadows', name: 'Meadows', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'midway', name: 'Midway', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'pyramid-park', name: 'Pyramid Park', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'scarletts-run', name: "Scarlett's Run", difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'the-wall', name: 'The Wall', difficulty: 'double-black', peak: 'upper-mountain' },
  { id: 'upper-robinsons', name: "Upper Robinson's", difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'wine-ridge', name: 'Wine Ridge', difficulty: 'blue', peak: 'upper-mountain' },
  { id: 'apple-strudel', name: 'Apple Strudel', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'exhibition', name: 'Exhibition', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'memory-lane', name: 'Memory Lane', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'moment-chutes', name: 'Moment Chutes', difficulty: 'double-black', peak: 'mid-mountain' },
  { id: 'moment-of-truth', name: 'Moment of Truth', difficulty: 'double-black', peak: 'mid-mountain' },
  { id: 'nugget', name: 'Nugget', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'prospector', name: 'Prospector', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'prospector-gulch', name: 'Prospector Gulch', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'red-onion', name: 'Red Onion', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'riverside-drive', name: 'Riverside Drive', difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'robinsons-run', name: "Robinson's Run", difficulty: 'black', peak: 'mid-mountain' },
  { id: 'troyers-trail', name: "Troyer's Trail", difficulty: 'blue', peak: 'mid-mountain' },
  { id: 'willys', name: "Willy's", difficulty: 'double-black', peak: 'mid-mountain' },
  { id: 'bobs-glade', name: "Bob's Glade", difficulty: 'double-black', peak: 'thunderbowl', isGlade: true },
  { id: 'cakewalk', name: 'Cakewalk', difficulty: 'blue', peak: 'thunderbowl' },
  { id: 'epicure', name: 'Epicure', difficulty: 'double-black', peak: 'thunderbowl' },
  { id: 'golden-horn', name: 'Golden Horn', difficulty: 'blue', peak: 'thunderbowl' },
  { id: 'golden-horn-woods', name: 'Golden Horn Woods', difficulty: 'double-black', peak: 'thunderbowl' },
  { id: 'lower-golden-horn', name: 'Lower Golden Horn', difficulty: 'double-black', peak: 'thunderbowl' },
  { id: 'powder-bowl', name: 'Powder Bowl', difficulty: 'black', peak: 'thunderbowl' },
  { id: 'sepparator', name: 'Sepparator', difficulty: 'black', peak: 'thunderbowl' },
  { id: 'sherwood-forest', name: 'Sherwood Forest', difficulty: 'black', peak: 'thunderbowl' },
  { id: 'smuggler', name: 'Smuggler', difficulty: 'blue', peak: 'thunderbowl' },
  { id: 'suzi-q', name: 'Suzi Q', difficulty: 'black', peak: 'thunderbowl' },
  { id: 't-lazy-7-catwalk', name: 'T-Lazy-7 Catwalk', difficulty: 'blue', peak: 'thunderbowl' },
  { id: 'thunderbowl', name: 'Thunderbowl', difficulty: 'blue', peak: 'thunderbowl' },
  { id: 'upper-stein', name: 'Upper Stein', difficulty: 'double-black', peak: 'thunderbowl' },
  { id: 'audacious', name: 'Audacious', difficulty: 'double-black', peak: 'lower-mountain' },
  { id: 'golden-barrel', name: 'Golden Barrel', difficulty: 'blue', peak: 'lower-mountain' },
  { id: 'jerome', name: 'Jerome', difficulty: 'blue', peak: 'lower-mountain' },
  { id: 'jerome-bowl', name: 'Jerome Bowl', difficulty: 'black', peak: 'lower-mountain' },
  { id: 'limelight', name: 'Limelight', difficulty: 'black', peak: 'lower-mountain' },
  { id: 'lower-stein', name: 'Lower Stein', difficulty: 'double-black', peak: 'lower-mountain' },
  { id: 'p-chutes', name: 'P-Chutes', difficulty: 'double-black', peak: 'lower-mountain' },
  { id: 'p-chutes-road', name: 'P-Chutes Road', difficulty: 'black', peak: 'lower-mountain' },
  { id: 'park-avenue', name: 'Park Avenue', difficulty: 'blue', peak: 'lower-mountain' },
  { id: 'upper-jerome', name: 'Upper Jerome', difficulty: 'blue', peak: 'lower-mountain' },
];
