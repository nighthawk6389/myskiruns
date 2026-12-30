import type { Trail, PeakData } from '../../../types';

// Heavenly's 2026-27 trail map, from its PDF (skimap.org map 51080;
// skiheavenly.com shows the map as an image and links no winter PDF): the main
// painting of the California and Nevada sides and the Top of Gondola inset, as
// two panels (tools/trailmap/resorts/heavenly/). Lines are outlined blue and
// green routes, solid or dashed, and three dark ones (Ellie's, Milky Way, Rim
// Trail); most runs have no line: their names are printed along the painted
// cuts, the symbol before the name, and the overlay is the stretch along the
// name from its symbol. Each line takes the name printed along it or at its
// end; the rest was settled on zoomed crops (decisions.py), with
// OpenStreetMap's runs: High Five's line forks above the Sky Deck to both
// lifts' feet; Lower California Trail's ends in two arrows into the Sky Deck;
// Comet's starts at the arrow from California Trail (Sand Dunes until last
// season); Big Dipper's runs on to Upper Dipper Return's square; Nova's leaves
// Big Dipper's; Nevada Trail runs from the Mott Canyon lift past the Galaxy
// lift to the Comet lift's foot and on down (its top was Upper Perimeter until
// last season), Perimeter leaving it above the Galaxy lift; Crossover's forks
// below its lower label to the North Bowl Express top and towards the Olympic
// Express; Lower Mombo's crosses to Mombo's second label. At the top of the
// gondola, Upper Von Schmidt is the line from the Olympic Express round the
// hairpin to Lower Von Schmidt's circle, which goes on past the Tamarack
// Express to Lower California Trail's square; Silver Spur the line from Easy
// Street's circle down across it, and Bonanza the line from Von Schmidt west.
// Runs this edition divides into an upper and a lower part are two trails, as
// in the trail report (California Trail, Comstock, Gunbarrel, Liz's, Mineshaft,
// Mombo, Olympic Downhill, Ridge Run, Stagecoach, Von Schmidt); the upper part
// keeps the id the whole run had. Lines the map doesn't name have no overlay:
// two arrows from the Dipper Express top west to Milky Way and Skyline Trail, a
// green arrow from the Sky Deck lodge into Maggie's, the inset's ways to
// California and Nevada. Names are as the resort's trail report spells them,
// Mott and Killebrew Canyons' chutes as printed. Difficulty: the symbol printed
// by the name (two diamonds, double black); the canyons' named chutes, printed
// with no symbol, take the canyons' double diamond (the report's Extreme); Rim
// Trail, a dark line, black. Every rating agrees with the report. Bowls, faces,
// woods (glades), the canyons' chutes, the parks and the learning areas are
// markers at their names; Boulder Carpet Run's is at its circle, beside the
// lift's box that names both. The report's Tubing Run (the tubing hill) is left
// out. Trails are grouped by the report's areas (California, Nevada, Top of
// Gondola); elevations: the summits printed above the Sky Express and Milky Way
// Bowl, and the top of the Tamarack Express. x/y/baseY/width are unused layout
// fields.
export const peaks: PeakData[] = [
  { id: 'california', name: 'California', elevation: 10040, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'nevada', name: 'Nevada', elevation: 10067, x: 0, y: 0, baseY: 0, width: 0 },
  { id: 'top-of-gondola', name: 'Top of Gondola', elevation: 9725, x: 0, y: 0, baseY: 0, width: 0 },
];

export const trails: Trail[] = [
  { id: 'california-trail-lower', name: 'California Trail Lower', difficulty: 'blue', peak: 'california' },
  { id: 'canyonland-left', name: 'Canyonland Left', difficulty: 'blue', peak: 'california' },
  { id: 'canyonland', name: 'Canyonland Right', difficulty: 'blue', peak: 'california' },
  { id: 'double-down', name: 'Double Down', difficulty: 'black', peak: 'california' },
  { id: 'east-bowl', name: 'East Bowl', difficulty: 'double-black', peak: 'california' },
  { id: 'east-bowl-woods', name: 'East Bowl Woods', difficulty: 'black', peak: 'california', isGlade: true },
  { id: 'ellies', name: "Ellie's", difficulty: 'black', peak: 'california' },
  { id: 'ellies-swing', name: "Ellie's Swing", difficulty: 'black', peak: 'california' },
  { id: 'enchanted-forest', name: 'Enchanted Forest', difficulty: 'green', peak: 'california' },
  { id: 'fall-line', name: 'Fall Line', difficulty: 'black', peak: 'california' },
  { id: 'groove-terrain-park', name: 'Groove Terrain Park', difficulty: 'blue', peak: 'california', isTerrainPark: true },
  { id: 'groove-trail', name: 'Groove Trail', difficulty: 'green', peak: 'california' },
  { id: 'gunbarrel-lower', name: 'Gunbarrel Lower', difficulty: 'black', peak: 'california' },
  { id: 'gunbarrel', name: 'Gunbarrel Upper', difficulty: 'double-black', peak: 'california' },
  { id: 'high-five', name: 'High Five', difficulty: 'blue', peak: 'california' },
  { id: 'hogsback', name: 'Hogsback', difficulty: 'double-black', peak: 'california' },
  { id: 'lakeview-terrain-park', name: 'Lakeview Terrain Park', difficulty: 'blue', peak: 'california', isTerrainPark: true },
  { id: 'lizs-lower', name: "Liz's Lower", difficulty: 'blue', peak: 'california' },
  { id: 'lizs', name: "Liz's Upper", difficulty: 'blue', peak: 'california' },
  { id: 'maggies', name: "Maggie's", difficulty: 'green', peak: 'california' },
  { id: 'maggies-canyon', name: "Maggie's Canyon", difficulty: 'black', peak: 'california' },
  { id: 'mombo', name: 'Mombo', difficulty: 'blue', peak: 'california' },
  { id: 'mombo-lower', name: 'Mombo Lower', difficulty: 'blue', peak: 'california' },
  { id: 'patsys', name: "Patsy's", difficulty: 'green', peak: 'california' },
  { id: 'pinnacle-glades', name: 'Pinnacle Glades', difficulty: 'black', peak: 'california', isGlade: true },
  { id: 'pinnacles', name: 'Pinnacles', difficulty: 'black', peak: 'california' },
  { id: 'pioneer-trail', name: 'Pioneer Trail', difficulty: 'green', peak: 'california' },
  { id: 'pistol', name: 'Pistol', difficulty: 'black', peak: 'california' },
  { id: 'poma-trail', name: 'Poma Trail', difficulty: 'green', peak: 'california' },
  { id: 'powder-line', name: 'Powder Line', difficulty: 'black', peak: 'california' },
  { id: 'powderbowl-run', name: 'Powderbowl Run', difficulty: 'blue', peak: 'california' },
  { id: 'powderbowl-woods', name: 'Powderbowl Woods', difficulty: 'black', peak: 'california', isGlade: true },
  { id: 'ridge-bowl', name: 'Ridge Bowl', difficulty: 'black', peak: 'california' },
  { id: 'ridge-run-lower', name: 'Ridge Run Lower', difficulty: 'blue', peak: 'california' },
  { id: 'ridge-run', name: 'Ridge Run Upper', difficulty: 'blue', peak: 'california' },
  { id: 'ridge-way', name: 'Ridge Way', difficulty: 'blue', peak: 'california' },
  { id: 'round-a-bout', name: 'Round-a-Bout', difficulty: 'blue', peak: 'california' },
  { id: 'ski-way-glades', name: 'Ski Way Glades', difficulty: 'black', peak: 'california', isGlade: true },
  { id: 'sky-canyon', name: 'Sky Canyon', difficulty: 'black', peak: 'california' },
  { id: 'sky-chute', name: 'Sky Chute', difficulty: 'blue', peak: 'california' },
  { id: 'sky-chute-2', name: 'Sky Chute 2', difficulty: 'green', peak: 'california' },
  { id: 'express-line', name: 'Sky Express Line', difficulty: 'black', peak: 'california' },
  { id: 'skyline-trail', name: 'Skyline Trail', difficulty: 'blue', peak: 'california' },
  { id: 'steins-way', name: "Stein's Way", difficulty: 'blue', peak: 'california' },
  { id: 'swing-trail', name: 'Swing Trail', difficulty: 'blue', peak: 'california' },
  { id: 'the-face', name: 'The Face', difficulty: 'double-black', peak: 'california' },
  { id: 'the-meadow', name: 'The Meadow', difficulty: 'green', peak: 'california' },
  { id: 'waterfall', name: 'Waterfall', difficulty: 'black', peak: 'california' },
  { id: 'west-bowl', name: 'West Bowl', difficulty: 'black', peak: 'california' },
  { id: 'world-cup', name: 'World Cup', difficulty: 'blue', peak: 'california' },
  { id: '100-saddle', name: '$100 Saddle', difficulty: 'blue', peak: 'nevada' },
  { id: 'aries', name: 'Aries', difficulty: 'blue', peak: 'nevada' },
  { id: 'aries-woods', name: 'Aries Woods', difficulty: 'black', peak: 'nevada', isGlade: true },
  { id: 'big-dipper', name: 'Big Dipper', difficulty: 'blue', peak: 'nevada' },
  { id: 'bills', name: "Bill's", difficulty: 'double-black', peak: 'nevada' },
  { id: 'bobs-boulevard', name: "Bob's Boulevard", difficulty: 'double-black', peak: 'nevada' },
  { id: 'bohemian-grove', name: 'Bohemian Grove', difficulty: 'black', peak: 'nevada' },
  { id: 'bonanza', name: 'Bonanza', difficulty: 'blue', peak: 'nevada' },
  { id: 'boulder-bowl', name: 'Boulder Bowl', difficulty: 'green', peak: 'nevada' },
  { id: 'boulder-carpet-run', name: 'Boulder Carpet Run', difficulty: 'green', peak: 'nevada' },
  { id: 'boulder-chute', name: 'Boulder Chute', difficulty: 'blue', peak: 'nevada' },
  { id: 'boundary-chutes', name: 'Boundary Chutes', difficulty: 'double-black', peak: 'nevada' },
  { id: 'cloud-nine', name: 'Cloud Nine', difficulty: 'blue', peak: 'nevada' },
  { id: 'comet', name: 'Comet', difficulty: 'blue', peak: 'nevada' },
  { id: 'comstock-lower', name: 'Comstock Lower', difficulty: 'blue', peak: 'nevada' },
  { id: 'comstock', name: 'Comstock Upper', difficulty: 'blue', peak: 'nevada' },
  { id: 'cosmic-wave', name: 'Cosmic Wave', difficulty: 'blue', peak: 'nevada' },
  { id: 'crossover', name: 'Crossover', difficulty: 'blue', peak: 'nevada' },
  { id: 'dipper-bowl', name: 'Dipper Bowl', difficulty: 'black', peak: 'nevada' },
  { id: 'dipper-line', name: 'Dipper Line', difficulty: 'black', peak: 'nevada' },
  { id: 'dipper-return-lower', name: 'Dipper Return Lower', difficulty: 'blue', peak: 'nevada' },
  { id: 'dipper-return-upper', name: 'Dipper Return Upper', difficulty: 'blue', peak: 'nevada' },
  { id: 'dipper-woods', name: 'Dipper Woods', difficulty: 'black', peak: 'nevada', isGlade: true },
  { id: 'emilys-run', name: "Emily's Run", difficulty: 'blue', peak: 'nevada' },
  { id: 'ernies', name: "Ernie's", difficulty: 'double-black', peak: 'nevada' },
  { id: 'galaxy', name: 'Galaxy', difficulty: 'blue', peak: 'nevada' },
  { id: 'galaxy-woods', name: 'Galaxy Woods', difficulty: 'blue', peak: 'nevada', isGlade: true },
  { id: 'hemlock', name: 'Hemlock', difficulty: 'double-black', peak: 'nevada' },
  { id: 'hully-gully', name: 'Hully Gully', difficulty: 'double-black', peak: 'nevada' },
  { id: 'jacks', name: "Jack's", difficulty: 'blue', peak: 'nevada' },
  { id: 'killebrew-canyon', name: 'Killebrew Canyon', difficulty: 'double-black', peak: 'nevada' },
  { id: 'little-dipper', name: 'Little Dipper', difficulty: 'black', peak: 'nevada' },
  { id: 'lone-wolf', name: 'Lone Wolf', difficulty: 'double-black', peak: 'nevada' },
  { id: 'meteor', name: 'Meteor', difficulty: 'blue', peak: 'nevada' },
  { id: 'milky-way', name: 'Milky Way', difficulty: 'black', peak: 'nevada' },
  { id: 'milky-way-bowl', name: 'Milky Way Bowl', difficulty: 'black', peak: 'nevada' },
  { id: 'mineshaft-lower', name: 'Mineshaft Lower', difficulty: 'blue', peak: 'nevada' },
  { id: 'mineshaft', name: 'Mineshaft Upper', difficulty: 'blue', peak: 'nevada' },
  { id: 'mott-canyon', name: 'Mott Canyon', difficulty: 'double-black', peak: 'nevada' },
  { id: 'nevada-trail', name: 'Nevada Trail', difficulty: 'blue', peak: 'nevada' },
  { id: 'nevada-woods', name: 'Nevada Woods', difficulty: 'black', peak: 'nevada', isGlade: true },
  { id: 'north-40', name: 'North 40', difficulty: 'double-black', peak: 'nevada' },
  { id: 'north-bowl', name: 'North Bowl', difficulty: 'black', peak: 'nevada' },
  { id: 'north-bowl-upper', name: 'North Bowl Upper', difficulty: 'blue', peak: 'nevada' },
  { id: 'nova', name: 'Nova', difficulty: 'blue', peak: 'nevada' },
  { id: 'olympic-downhill-lower', name: 'Olympic Downhill Lower', difficulty: 'blue', peak: 'nevada' },
  { id: 'olympic-downhill', name: 'Olympic Downhill Upper', difficulty: 'blue', peak: 'nevada' },
  { id: 'on-hold', name: 'On Hold', difficulty: 'double-black', peak: 'nevada' },
  { id: 'orion', name: 'Orion', difficulty: 'blue', peak: 'nevada' },
  { id: 'outer-limits', name: 'Outer Limits', difficulty: 'double-black', peak: 'nevada' },
  { id: 'outlaw', name: 'Outlaw', difficulty: 'blue', peak: 'nevada' },
  { id: 'pepis', name: "Pepi's", difficulty: 'blue', peak: 'nevada' },
  { id: 'perimeter', name: 'Perimeter', difficulty: 'blue', peak: 'nevada' },
  { id: 'pinenuts', name: 'Pinenuts', difficulty: 'double-black', peak: 'nevada' },
  { id: 'pipeline', name: 'Pipeline', difficulty: 'double-black', peak: 'nevada' },
  { id: 'ponderosa', name: 'Ponderosa', difficulty: 'blue', peak: 'nevada' },
  { id: 'promise-land', name: 'Promise Land', difficulty: 'double-black', peak: 'nevada' },
  { id: 'ramarrahs', name: "Ramarrah's", difficulty: 'double-black', peak: 'nevada' },
  { id: 'rim-trail', name: 'Rim Trail', difficulty: 'black', peak: 'nevada' },
  { id: 'rocky-point', name: 'Rocky Point', difficulty: 'double-black', peak: 'nevada' },
  { id: 'snake-eyes', name: 'Snake Eyes', difficulty: 'double-black', peak: 'nevada' },
  { id: 'southern-comfort', name: 'Southern Comfort', difficulty: 'double-black', peak: 'nevada' },
  { id: 'stagecoach-lower', name: 'Stagecoach Lower', difficulty: 'blue', peak: 'nevada' },
  { id: 'stagecoach-return', name: 'Stagecoach Return', difficulty: 'blue', peak: 'nevada' },
  { id: 'stagecoach', name: 'Stagecoach Upper', difficulty: 'blue', peak: 'nevada' },
  { id: 'stagecoach-woods', name: 'Stagecoach Woods', difficulty: 'black', peak: 'nevada', isGlade: true },
  { id: 'stateline-chute', name: 'Stateline Chute', difficulty: 'double-black', peak: 'nevada' },
  { id: 'sweetwater', name: 'Sweetwater', difficulty: 'double-black', peak: 'nevada' },
  { id: 'the-y', name: 'The "Y"', difficulty: 'double-black', peak: 'nevada' },
  { id: 'the-burn', name: 'The Burn', difficulty: 'black', peak: 'nevada' },
  { id: 'the-fingers', name: 'The Fingers', difficulty: 'double-black', peak: 'nevada' },
  { id: 'the-pines', name: 'The Pines', difficulty: 'blue', peak: 'nevada' },
  { id: '49er', name: '49er', difficulty: 'blue', peak: 'top-of-gondola' },
  { id: 'big-easy', name: 'Big Easy', difficulty: 'green', peak: 'top-of-gondola' },
  { id: 'black-bear-hollow', name: 'Black Bear Hollow', difficulty: 'green', peak: 'top-of-gondola' },
  { id: 'california-trail', name: 'California Trail Upper', difficulty: 'blue', peak: 'top-of-gondola' },
  { id: 'cascade', name: 'Cascade', difficulty: 'blue', peak: 'top-of-gondola' },
  { id: 'easy-street', name: 'Easy Street', difficulty: 'green', peak: 'top-of-gondola' },
  { id: 'red-fir', name: 'Red Fir', difficulty: 'green', peak: 'top-of-gondola' },
  { id: 'sams-dream', name: "Sam's Dream", difficulty: 'blue', peak: 'top-of-gondola' },
  { id: 'silver-spur', name: 'Silver Spur', difficulty: 'blue', peak: 'top-of-gondola' },
  { id: 'tamarack-return', name: 'Tamarack Return', difficulty: 'blue', peak: 'top-of-gondola' },
  { id: 'von-schmidt-lower', name: 'Von Schmidt Lower', difficulty: 'green', peak: 'top-of-gondola' },
  { id: 'von-schmidt', name: 'Von Schmidt Upper', difficulty: 'blue', peak: 'top-of-gondola' },
];
